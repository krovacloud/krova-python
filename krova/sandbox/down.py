"""``sandbox_down`` and ``sandbox_status``: end a sandbox, and look at it."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from ..errors import PortWaitTimeout
from ..shell import CubeShell
from .errors import SandboxDownError
from .find import (
    SANDBOX_ID_LABEL,
    SANDBOX_LABEL,
    check_name,
    find_sandbox_cubes,
    is_owned_cube,
    is_unbound_leftover,
    list_live_cubes,
)
from .secret import Secret, mask_secrets, parse_env_file
from .types import SandboxSpec
from .up import check_ready


@dataclass(frozen=True)
class DownAction:
    id: str
    action: str  # "delete", "stop" or "already-stopped"


@dataclass(frozen=True)
class DownSkip:
    id: str
    reason: str  # "protected" or "not-owned"


@dataclass(frozen=True)
class SandboxDownResult:
    """``found`` is how many live Cubes carried the label. 0 is not an error: ``sandbox_down``
    is safe to run twice."""

    name: str
    found: int
    cubes: list[DownAction] = field(default_factory=list)
    # Cubes with the label that were left alone. Only with ``allow_many``: otherwise ``down``
    # raises.
    skipped: list[DownSkip] = field(default_factory=list)


def sandbox_down(
    client: Any,
    name: str,
    *,
    stop: bool = False,
    allow_many: bool = False,
    private_key: str | bytes | None = None,
    label_only: bool = False,
) -> SandboxDownResult:
    """Delete the sandbox found by its label ``sandbox=<name>`` (or power it off with ``stop``).

    Nothing found is a success with ``found == 0``, so it can run twice. A Cube already being
    deleted is not touched. The delete is queued: the Cube may take a moment to go.

    The label is only a name, and anyone who may manage Cubes can put it on any Cube. So it acts
    only on a Cube that carries exactly the label ``sandbox=<name>``, and it refuses, with
    ``SandboxDownError`` and before it touches any Cube, when:

    - a matching Cube has termination protection (for delete and for ``stop`` alike);
    - more than one Cube matches, unless ``allow_many`` (which still never touches a protected
      one, and lists what it left alone in ``result.skipped``);
    - a matching Cube lacks the ``sandbox-id`` label that ``sandbox_up`` works out from
      ``private_key`` for that Cube (``Sandbox.down`` passes its key). With the key, a Cube that
      has a ``sandbox-run`` label and no ``sandbox-id`` and was made more than 15 minutes ago is
      also removed: it is what an ``up`` that failed before it bound the Cube leaves behind;
    - ``stop`` is asked for a Cube with ``delete_when_stopped`` set: powering it off would delete
      it (and its disk) instead of keeping it.

    With ``stop``, a Cube that is not running is reported as already stopped and nothing is sent
    for it.

    ``private_key`` is required. Without it ``down`` raises (reason ``no-key``) before any call,
    unless ``label_only=True``: then it acts on the label ``sandbox=<name>`` alone, which anyone
    who may manage Cubes can put on any Cube, so use it only after you have looked at which Cube
    it is, and never with a name taken from a model.
    """
    check_name(name)
    if private_key is None and not label_only:
        raise SandboxDownError(
            f"sandbox down needs the SSH key that sandbox up used, to prove that a Cube labeled "
            f"sandbox={name} is the one up made (the label can be set by hand on any Cube). "
            "Nothing was changed. Give the key as private_key, or, if you have checked which "
            "Cube it is, pass label_only=True to act on the label alone.",
            [],
            "no-key",
        )
    cubes = list_live_cubes(client, name)
    foreign = [c.id for c in cubes if c.labels.get(SANDBOX_LABEL) != name]
    if foreign:
        raise SandboxDownError(
            f"The API returned Cubes that do not carry the label sandbox={name} "
            f"({', '.join(foreign)}). Nothing was changed.",
            foreign,
        )
    skipped: list[DownSkip] = []
    todo = []
    for cube in cubes:
        if cube.data.termination_protection:
            skipped.append(DownSkip(cube.id, "protected"))
        elif (
            private_key is not None
            and not is_owned_cube(cube, client.space_id, name, private_key)
            and not is_unbound_leftover(cube)
        ):
            skipped.append(DownSkip(cube.id, "not-owned"))
        else:
            todo.append(cube)
    if len(cubes) > 1 and not allow_many:
        ids = [c.id for c in cubes]
        raise SandboxDownError(
            f"{len(cubes)} Cubes carry the label sandbox={name} ({', '.join(ids)}), and one "
            "sandbox is one Cube, so one of them was probably labeled by hand. Nothing was "
            "changed. Check them, delete the extra ones yourself, or pass allow_many=True to end "
            "all of them that are not protected and that this key made.",
            ids,
            "several",
        )
    if not allow_many and skipped:
        why = skipped[0].reason
        ids = [s.id for s in skipped if s.reason == why]
        if why == "protected":
            raise SandboxDownError(
                f"The Cube {', '.join(ids)} carries the label sandbox={name} but has termination "
                f"protection on, so sandbox down will not {'power it off' if stop else 'delete it'}"
                ". Nothing was changed. If it is yours, turn the protection off first.",
                ids,
                "protected",
            )
        raise SandboxDownError(
            f"The Cube {', '.join(ids)} carries the label sandbox={name} but not the "
            f"{SANDBOX_ID_LABEL} label that sandbox up gives the Cubes it makes with this SSH key, "
            "so it was left alone. Nothing was changed.",
            ids,
            "not-owned",
        )
    actions: list[DownAction] = []
    if stop:
        # A Cube with delete_when_stopped deletes itself, and its disk, when it is powered off:
        # stop would delete it instead of keeping it. Refuse before anything is changed.
        doomed = [cube for cube in todo if cube.data.delete_when_stopped]
        if doomed:
            ids = ", ".join(cube.id for cube in doomed)
            raise SandboxDownError(
                f"The Cube {ids} is set to delete itself when stopped, so sandbox down with "
                "stop=True would delete it and its disk instead of keeping it. Nothing was "
                "changed. Call sandbox down without stop to delete it on purpose, or turn "
                "delete_when_stopped off first.",
                [cube.id for cube in doomed],
                "delete-when-stopped",
            )
    for cube in todo:
        if stop:
            if cube.state == "running":
                client.cubes.power_off(cube.id)
                actions.append(DownAction(cube.id, "stop"))
            else:
                actions.append(DownAction(cube.id, "already-stopped"))
        else:
            client.cubes.delete(cube.id)
            actions.append(DownAction(cube.id, "delete"))
    return SandboxDownResult(name=name, found=len(cubes), cubes=actions, skipped=skipped)


@dataclass(frozen=True)
class SandboxStatusCube:
    id: str
    state: str
    operation: str | None
    image: str
    vcpu: float
    ram_gb: float
    disk_gb: int
    delete_at: str | None
    last_error: str | None
    created_at: str


@dataclass(frozen=True)
class PortStatus:
    port: int
    listening: bool


@dataclass(frozen=True)
class SandboxStatusResult:
    """The state of a sandbox. ``checks`` is ``skipped`` when there was no key, no running Cube or
    no spec, ``done`` when ready and ports were looked at, and ``failed`` when SSH did not work.
    ``ready`` is ``None`` when the spec has no ready check or the checks did not run."""

    name: str
    found: bool
    cubes: list[SandboxStatusCube]
    checks: str = "skipped"
    ready: bool | None = None
    ports: list[PortStatus] | None = None
    ssh: dict[str, Any] | None = None
    notes: list[str] = field(default_factory=list)


def _iso(value: Any) -> str | None:
    return None if value is None else value.isoformat()


def _summarize(cube: Any) -> SandboxStatusCube:
    operation = cube.data.operation
    error = cube.data.last_error
    return SandboxStatusCube(
        id=cube.id,
        state=cube.state,
        operation=None if operation is None else str(operation.value),
        image=cube.data.image,
        vcpu=cube.data.resources.vcpu,
        ram_gb=cube.data.resources.ram_gb,
        disk_gb=cube.data.resources.disk_gb,
        delete_at=_iso(cube.data.delete_at),
        last_error=None if error is None else f"{error.code.value}: {error.message}",
        created_at=_iso(cube.data.created_at) or "",
    )


def sandbox_status(
    client: Any,
    name: str,
    *,
    private_key: str | bytes | None = None,
    passphrase: str | None = None,
    spec: SandboxSpec | None = None,
    secret_values: Mapping[str, str | Secret] | None = None,
    run_ready: bool = False,
) -> SandboxStatusResult:
    """The state of a sandbox: what the API says about its Cube, and with a ``private_key`` and
    the ``spec``, whether each of its ``ports`` is listening and whether a ``ready`` check of kind
    port passes.

    A ``ready`` that is a command or a URL is run on the Cube only with ``run_ready=True``: it
    runs with the secrets loaded, and a spec you did not write could make it print them. Its
    output is masked with the values in ``secret_values`` and in the Cube's ``secrets.env``, which
    is best effort. ``secret_values`` is otherwise only used to mask command output in the notes.
    """
    cubes = find_sandbox_cubes(client, name)
    notes: list[str] = []
    result = SandboxStatusResult(
        name=name, found=bool(cubes), cubes=[_summarize(c) for c in cubes], notes=notes
    )
    if not cubes:
        return result
    if len(cubes) > 1:
        notes.append(
            f"{len(cubes)} Cubes carry the label sandbox={name}; the checks look only at one "
            "that this SSH key made."
        )
    if private_key is None or spec is None:
        notes.append("ready and ports were not checked: they need the SSH key and the spec.")
        return result
    # The checks log in and may run the spec's commands: only on a Cube that this key made (the
    # label alone can be set by hand on any Cube).
    cube = next((c for c in cubes if is_owned_cube(c, client.space_id, name, private_key)), None)
    if cube is None:
        notes.append(
            f"ready and ports were not checked: no Cube with the label sandbox={name} carries the "
            f"{SANDBOX_ID_LABEL} that this SSH key works out for it, so nothing was logged in to."
        )
        return result
    if cube.state != "running":
        notes.append(f"ready and ports were not checked: the Cube is {cube.state}.")
        return result
    given = list((secret_values or {}).values())
    mask = mask_secrets(given)
    shell: CubeShell | None = None
    ready: bool | None = None
    ports: list[PortStatus] | None = None
    ssh: dict[str, Any] | None = None
    checks = "failed"
    try:
        shell = client.cubes.connect(
            cube.id, private_key=private_key, passphrase=passphrase, timeout=10.0
        )
        ssh = {"host": shell.host, "port": shell.port, "user": shell.user}
        # The ready command sees the secrets (the Cube loads secrets.env for it), and a note may
        # carry what it prints: mask with the values the Cube holds, not only the ones given.
        if run_ready:
            try:
                held = shell.run(
                    ["/bin/sh", "-c", 'cat "$HOME/.krova/secrets.env" 2>/dev/null || true'],
                    timeout=10.0,
                )
                mask = mask_secrets([*given, *parse_env_file(held.stdout)])
            except Exception:  # noqa: BLE001 - without them the given values still mask
                pass
        if spec.ready is not None and not run_ready and spec.ready.kind != "port":
            notes.append(
                "ready was not checked: it is a command or a URL, which status runs only with "
                "run_ready=True (it runs with the secrets loaded)."
            )
        elif spec.ready is not None:
            passed, detail = check_ready(shell, spec, spec.ready, mask, 20.0)
            ready = passed
            if not passed:
                if spec.ready.kind == "command":
                    # A command can print a secret, and status may not have the values to mask
                    # it with (unlike up): the pass/fail is reported, never its output.
                    notes.append(
                        "ready: the ready command did not pass. Its output is not shown: it may "
                        "hold a secret that status cannot mask. Run sandbox up to see it masked."
                    )
                else:
                    notes.append(f"ready: {detail}")
        if spec.ports:
            ports = []
            for entry in spec.ports:
                try:
                    shell.processes.wait_for_port(entry.port, timeout=1.0)
                    listening = True
                except PortWaitTimeout:
                    listening = False
                ports.append(PortStatus(entry.port, listening))
        checks = "done"
    except Exception as error:  # noqa: BLE001 - a failed look is reported, not raised
        notes.append(f"The checks could not run: {mask(str(error) or type(error).__name__)}")
    finally:
        if shell is not None:
            try:
                shell.close()
            except Exception:  # noqa: BLE001
                pass
    return SandboxStatusResult(
        name=name,
        found=True,
        cubes=result.cubes,
        checks=checks,
        ready=ready,
        ports=ports,
        ssh=ssh,
        notes=notes,
    )
