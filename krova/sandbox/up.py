"""``sandbox_up``: bring a sandbox Cube up from a spec, or find it again.

Environment variables from the spec are written to the Cube over SSH. Secrets are read by name
from this machine and sent over SSH on standard input to a file only the Cube's login user can
read (mode 0600). They never go in ``userData``, the create request, labels, logs, error text, a
``repr`` or a traceback.
"""

from __future__ import annotations

import time
import uuid
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any

from ..errors import (
    HostKeyMismatchError,
    KrovaError,
    PortWaitTimeout,
    PrivateKeyError,
)
from ..shell import CubeShell, load_private_key
from .errors import SandboxError, SandboxUpError
from .find import SANDBOX_LABEL, find_sandbox_cubes
from .hash import spec_hash
from .load import read_baked_file
from .remote import (
    KROVA_DIR,
    PREPARE_SCRIPT,
    command_script,
    expand_command,
    marker_exists,
    run_script,
    write_file_script,
    write_krova_file_script,
    write_marker,
)
from .secret import Secret, SecretsError, mask_secrets, render_env_file, shell_quote
from .types import Command, ReadyCheck, SandboxSpec, SpecError, SpecFile, SpecIssue

_QUICK = 60.0


@dataclass(frozen=True)
class UpEvent:
    """One step of ``sandbox_up``. ``detail`` is a short plain sentence and never holds a secret."""

    phase: str
    status: str  # "start", "done" or "skipped"
    detail: str | None = None


@dataclass(frozen=True)
class UpOutput:
    """A piece of command output, masked: a secret value in it is replaced with ``***``."""

    phase: str
    stream: str  # "stdout" or "stderr"
    text: str


@dataclass(frozen=True)
class SandboxUpResult:
    """What ``sandbox_up`` did. ``created`` is true when this call made the Cube. ``secrets``
    names the secrets written to the Cube (names only); ``skipped_secrets`` the optional ones with
    no value."""

    name: str
    cube_id: str
    created: bool
    state: str
    host: str
    port: int
    user: str
    image: str
    spec_hash: str | None = None
    secrets: list[str] = field(default_factory=list)
    skipped_secrets: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def public_key_of(private_key: str | bytes, passphrase: str | None = None) -> str:
    """``ssh-ed25519 AAAA...``: the line a Cube's ``authorized_keys`` takes, from a private key."""
    key = load_private_key(private_key, passphrase)
    return f"{key.get_name()} {key.get_base64()}"


def create_kwargs(spec: SandboxSpec, ssh_public_key: str) -> dict[str, Any]:
    """The arguments of ``cubes.create`` for a spec. There is no ``user_data``, and no secret."""
    kwargs: dict[str, Any] = {
        "name": spec.name,
        "vcpu": spec.resources.vcpu,
        "ram_gb": spec.resources.ram_gb,
        "ssh_public_key": ssh_public_key,
        "labels": {**spec.labels, SANDBOX_LABEL: spec.name},
    }
    if spec.template is not None:
        kwargs["snapshot_id"] = spec.template
    else:
        kwargs["image"] = spec.image
        kwargs["disk_gb"] = spec.resources.disk_gb
    if spec.region is not None:
        kwargs["region"] = spec.region
    if spec.ttl_minutes is not None:
        kwargs["sandbox"] = True
        kwargs["delete_after"] = spec.ttl_minutes
    if spec.idle is not None:
        kwargs["idle_timeout_minutes"] = spec.idle.after_minutes
        kwargs["idle_action"] = spec.idle.action
    return kwargs


def _describe(error: BaseException) -> str:
    return str(error) or type(error).__name__


def _wait_running(client: Any, cube: Any, *, poll_interval: float, timeout: float) -> Any:
    deadline = time.monotonic() + timeout
    while True:
        if cube.state == "running":
            return cube
        if cube.state in ("error", "deleted"):
            data = cube.data.last_error
            why = f" ({data.message})" if data is not None else ""
            raise SandboxError(f"The Cube is in the {cube.state} state{why}.")
        if time.monotonic() > deadline:
            raise SandboxError(
                f"The Cube was not running after {round(timeout)}s (last state: {cube.state})."
            )
        time.sleep(poll_interval)
        cube = client.cubes.get(cube.id)


def _connect_with_retry(
    client: Any,
    cube_id: str,
    *,
    private_key: str | bytes,
    passphrase: str | None,
    timeout: float,
    retry: float,
) -> CubeShell:
    deadline = time.monotonic() + timeout
    last: BaseException | None = None
    while True:
        try:
            return client.cubes.connect(
                cube_id, private_key=private_key, passphrase=passphrase, timeout=10.0
            )
        except (HostKeyMismatchError, PrivateKeyError):
            # A host key that is not the pinned one, or a key that cannot be read, is never retried.
            raise
        except KrovaError as error:
            if error.status is not None and error.status < 500 and error.status != 429:
                raise
            last = error
        except Exception as error:  # noqa: BLE001 - the Cube's sshd may not be up yet
            last = error
        if time.monotonic() + retry > deadline:
            raise SandboxError(
                f"Could not log in over SSH within {round(timeout)}s: "
                f"{_describe(last) if last else 'no answer'}. If the message says authentication "
                "failed, the private key is not the one this Cube was created with."
            )
        time.sleep(retry)


def check_ready(
    shell: CubeShell,
    spec: SandboxSpec,
    ready: ReadyCheck,
    mask: Callable[[str], str],
    attempt: float,
) -> tuple[bool, str]:
    """One look at a ready check. Returns ``(passed, detail)``; the detail is masked."""
    try:
        if ready.kind == "port":
            assert ready.port is not None
            shell.processes.wait_for_port(ready.port, timeout=max(attempt, 1.0))
            return True, f"port {ready.port} is listening"
        if ready.kind == "url":
            assert ready.url is not None
            script = (
                "code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 "
                f'{shell_quote(ready.url)}); echo "HTTP $code"; '
                f'[ "$code" = {shell_quote(str(ready.status))} ]'
            )
            run_script(
                shell, command_script(script, spec.workdir, True), timeout=attempt, mask=mask
            )
            return True, f"{ready.url} answered {ready.status}"
        assert ready.command is not None
        _run_items(
            shell,
            ready.command,
            spec.workdir,
            load_env=True,
            timeout=attempt,
            mask=mask,
            on_output=None,
        )
        return True, "the ready command passed"
    except PortWaitTimeout:
        return False, f"nothing listens on port {ready.port} yet"
    except Exception as error:  # noqa: BLE001 - any failure of one look is "not ready yet"
        return False, mask(_describe(error))


def _run_items(
    shell: CubeShell,
    command: Command,
    workdir: str,
    *,
    load_env: bool,
    timeout: float,
    mask: Callable[[str], str],
    on_output: Callable[[str, str], None] | None,
    env: Mapping[str, str] | None = None,
) -> None:
    """Run the commands of a command spec, each in its own channel. A map runs in parallel and
    every one is waited for; the first failure, in the order written, is raised."""
    items = expand_command(command)

    def one(item: tuple[str, str | list[str]]) -> None:
        name, text = item
        run_script(
            shell,
            command_script(text, workdir, load_env),
            timeout=timeout,
            mask=mask,
            env=env,
            on_output=on_output,
            command_name=name,
        )

    if len(items) == 1:
        one(items[0])
        return
    failures: list[BaseException] = []
    with ThreadPoolExecutor(max_workers=len(items)) as pool:
        futures = [pool.submit(one, item) for item in items]
    for future in futures:
        error = future.exception()
        if error is not None:
            failures.append(error)
    if failures:
        raise failures[0]


def _wait_ready(
    shell: CubeShell,
    spec: SandboxSpec,
    ready: ReadyCheck,
    mask: Callable[[str], str],
    poll_interval: float,
) -> None:
    total = spec.timeouts["ready"]
    deadline = time.monotonic() + total
    interval = min(poll_interval, 2.0)
    last = ""
    while True:
        left = deadline - time.monotonic()
        passed, detail = check_ready(shell, spec, ready, mask, max(1.0, min(left, 30.0)))
        if passed:
            return
        last = detail
        if time.monotonic() + interval >= deadline:
            break
        time.sleep(interval)
    raise SandboxError(f"The ready check did not pass within {round(total)}s. Last result: {last}")


def sandbox_up(
    client: Any,
    spec: SandboxSpec,
    *,
    private_key: str | bytes,
    passphrase: str | None = None,
    public_key: str | None = None,
    secret_values: Mapping[str, str | Secret] | None = None,
    keep_on_failure: bool = False,
    read_file: Callable[[SpecFile], bytes] | None = None,
    on_event: Callable[[UpEvent], None] | None = None,
    on_output: Callable[[UpOutput], None] | None = None,
    poll_interval: float = 2.0,
    boot_timeout: float = 300.0,
    ssh_timeout: float = 180.0,
    ssh_retry: float = 2.0,
    idempotency_key: str | None = None,
) -> SandboxUpResult:
    """Bring a sandbox up from a spec, or find it again.

    It looks for a Cube labeled ``sandbox=<name>``. With none it creates one (no ``user_data``,
    an Idempotency-Key, the secrets nowhere in the request), waits for it to run, logs in over SSH
    with the host keys the API gives and pins them, and then runs the phases:

    1. ``setup``, the first time only, with ``setup_env`` and no env or secrets (they are not on
       the Cube yet).
    2. env and secrets are written to ``~/.krova/env`` and ``~/.krova/secrets.env``, mode 0600,
       from standard input.
    3. ``create`` (files, commands, services), the first time only.
    4. ``start``, every time.
    5. ``ready``, retried until it passes or ``timeouts.ready`` ends.

    A second call finds the same Cube and makes no new one. A failure after this call made the Cube
    deletes it, unless ``keep_on_failure`` (Ctrl-C does the same). A required secret with no value,
    a key that cannot be read, a ``sync`` key, or a baked file that cannot be read stops it before
    any API call.

    ``client`` is a ``Krova`` client. ``secret_values`` maps each secret name the spec lists to its
    value (see ``resolve_secrets``). ``private_key`` logs in to the Cube; ``public_key`` goes into
    a new Cube's ``authorized_keys`` (default: derived from ``private_key``). Raises ``SpecError``
    for what is wrong before anything is made, ``SandboxUpError`` after, and the API's own
    ``KrovaError`` when the API refuses the create.
    """
    emit = on_event or (lambda event: None)
    values = dict(secret_values or {})

    # ---- Before any API call ----
    emit(UpEvent("validate", "start"))
    missing = [s.name for s in spec.secrets if s.required and s.name not in values]
    if missing:
        raise SecretsError(
            f"Required secrets have no value: {', '.join(missing)}. Nothing was created.", missing
        )
    if spec.sync is not None:
        raise SpecError(
            [
                SpecIssue(
                    "/sync",
                    "sync is in the spec format but this version of the tool cannot run it yet. "
                    "Remove it, or copy the folder with shell.files.sync. Nothing was created.",
                )
            ]
        )
    ssh_public_key = public_key or public_key_of(private_key, passphrase)
    reader = read_file or read_baked_file
    template_hash = spec_hash(spec, reader) if spec.image is not None else None
    secret_map = {
        s.name: (values[s.name] if isinstance(values[s.name], Secret) else Secret(values[s.name]))
        for s in spec.secrets
        if s.name in values
    }
    mask = mask_secrets(list(secret_map.values()))
    emit(UpEvent("validate", "done"))

    # ---- Find or create ----
    emit(UpEvent("find", "start"))
    found = find_sandbox_cubes(client, spec.name)
    if len(found) > 1:
        raise SpecError(
            [
                SpecIssue(
                    "/name",
                    f"{len(found)} Cubes carry the label sandbox={spec.name} "
                    f"({', '.join(c.id for c in found)}). Delete the extra ones with "
                    "sandbox_down, then run up again.",
                )
            ]
        )
    existing = found[0] if found else None
    emit(UpEvent("find", "done", f"found {existing.id}" if existing else "none found"))

    warnings: list[str] = []
    created = False
    if existing is not None:
        if existing.state == "error":
            last_error = existing.data.last_error
            why = f" ({last_error.message})" if last_error is not None else ""
            raise SandboxUpError(
                phase="find",
                message=f"The Cube {existing.id} is in the error state{why}. Delete it with "
                "sandbox_down, then run up again.",
                cube_id=existing.id,
                deleted=False,
            )
        cube = existing
        if spec.image is not None and cube.data.image != spec.image:
            warnings.append(
                f"The Cube uses the image {cube.data.image}, but the spec says {spec.image}. "
                "The Cube was not changed; run sandbox_down and up to apply it."
            )
        size = cube.data.resources
        if size.vcpu != spec.resources.vcpu or size.ram_gb != spec.resources.ram_gb:
            warnings.append(
                f"The Cube has {size.vcpu:g} vCPU and {size.ram_gb:g} GB RAM, but the spec says "
                f"{spec.resources.vcpu} and {spec.resources.ram_gb}. The Cube was not changed."
            )
    else:
        emit(UpEvent("create-cube", "start"))
        cube = client.cubes.create(
            **create_kwargs(spec, ssh_public_key),
            idempotency_key=idempotency_key or f"sandbox-{uuid.uuid4()}",
        )
        created = True
        emit(UpEvent("create-cube", "done", cube.id))

    phase = "boot"
    failure: BaseException | None = None
    try:
        # ---- Boot ----
        emit(UpEvent("boot", "start"))
        if cube.state == "stopped":
            client.cubes.wake(cube.id)
        cube = _wait_running(client, cube, poll_interval=poll_interval, timeout=boot_timeout)
        emit(UpEvent("boot", "done"))

        # ---- SSH ----
        phase = "ssh"
        emit(UpEvent("ssh", "start"))
        shell = _connect_with_retry(
            client,
            cube.id,
            private_key=private_key,
            passphrase=passphrase,
            timeout=ssh_timeout,
            retry=ssh_retry,
        )
        emit(UpEvent("ssh", "done", f"{shell.user}@{shell.host}:{shell.port}"))
        try:

            def forward(label: str) -> Callable[[str, str], None] | None:
                if on_output is None:
                    return None
                return lambda stream, text: on_output(UpOutput(label, stream, text))

            def run(
                label: str,
                script: str,
                timeout: float,
                stdin: bytes | None = None,
                env: Mapping[str, str] | None = None,
            ) -> str:
                return run_script(
                    shell,
                    script,
                    timeout=timeout,
                    mask=mask,
                    stdin=stdin,
                    env=env,
                    on_output=forward(label),
                )

            def run_command(
                label: str,
                command: Command,
                timeout: float,
                load_env: bool,
                env: Mapping[str, str] | None = None,
            ) -> None:
                _run_items(
                    shell,
                    command,
                    spec.workdir,
                    load_env=load_env,
                    timeout=timeout,
                    mask=mask,
                    on_output=forward(label),
                    env=env,
                )

            def write_files(label: str, files: list[SpecFile]) -> None:
                for f in files:
                    data = f.content.encode("utf-8") if f.content is not None else reader(f)
                    run(label, write_file_script(f.path, f.mode), _QUICK, stdin=data)

            run("env", PREPARE_SCRIPT, _QUICK)

            # 1. setup: only on a Cube that does not have it yet, and before env and secrets exist.
            phase = "setup"
            baked = [f for f in spec.files if f.phase == "setup"]
            if spec.template is not None:
                emit(
                    UpEvent(
                        "setup",
                        "skipped",
                        "the Cube comes from a template, which already has its setup",
                    )
                )
            elif spec.setup is None and not baked:
                emit(UpEvent("setup", "skipped", "the spec has no setup"))
            else:
                marker = shell.run(
                    ["/bin/sh", "-c", f'cat "$HOME/{KROVA_DIR}/setup.done" 2>/dev/null || true'],
                    timeout=_QUICK,
                )
                done = marker.stdout.strip()
                if done:
                    if template_hash is not None and done != template_hash:
                        warnings.append(
                            "The setup in the spec has changed since this Cube was set up. It was "
                            "not run again; run sandbox_down and up to rebuild."
                        )
                    emit(UpEvent("setup", "skipped", "already done on this Cube"))
                else:
                    emit(
                        UpEvent("setup", "start", "no template cache yet: setup runs on this Cube")
                    )
                    write_files("setup", baked)
                    if spec.setup is not None:
                        run_command(
                            "setup", spec.setup, spec.timeouts["setup"], False, spec.setup_env
                        )
                    run("setup", write_marker("setup.done", template_hash or "none"), _QUICK)
                    emit(UpEvent("setup", "done"))

            # 2. env and secrets, from stdin, every time.
            phase = "env"
            emit(UpEvent("env", "start"))
            run("env", write_krova_file_script("env"), _QUICK, stdin=render_env_file(spec.env))
            run(
                "env",
                write_krova_file_script("secrets.env"),
                _QUICK,
                stdin=render_env_file(secret_map),
            )
            emit(
                UpEvent(
                    "env",
                    "done",
                    f"{len(spec.env)} env, {len(secret_map)} secrets (names only)",
                )
            )

            # 3. create: files, commands and services, once per Cube.
            phase = "create"
            create_done = (
                shell.run(["/bin/sh", "-c", marker_exists("create.done")], timeout=_QUICK).exit_code
                == 0
            )
            if create_done:
                emit(UpEvent("create", "skipped", "already done on this Cube"))
            else:
                emit(UpEvent("create", "start"))
                write_files("create", [f for f in spec.files if f.phase == "create"])
                if spec.create is not None:
                    run_command("create", spec.create, spec.timeouts["create"], True)
                if spec.services is not None:
                    phase = "services"
                    emit(UpEvent("services", "start"))
                    compose = " ".join(f"-f {shell_quote(f)}" for f in spec.services.compose)
                    names = " ".join(shell_quote(n) for n in spec.services.run)
                    run_command(
                        "services",
                        f"docker compose {compose} up -d {names}".strip(),
                        spec.timeouts["create"],
                        True,
                    )
                    emit(UpEvent("services", "done"))
                    phase = "create"
                run("create", write_marker("create.done", "1"), _QUICK)
                emit(UpEvent("create", "done"))

            # 4. start, every time.
            phase = "start"
            if spec.start is None:
                emit(UpEvent("start", "skipped", "the spec has no start"))
            else:
                emit(UpEvent("start", "start"))
                run_command("start", spec.start, spec.timeouts["start"], True)
                emit(UpEvent("start", "done"))

            # 5. ready.
            phase = "ready"
            if spec.ready is None:
                emit(UpEvent("ready", "skipped", "the spec has no ready check"))
            else:
                emit(UpEvent("ready", "start"))
                _wait_ready(shell, spec, spec.ready, mask, poll_interval)
                emit(UpEvent("ready", "done"))

            return SandboxUpResult(
                name=spec.name,
                cube_id=cube.id,
                created=created,
                state="running",
                host=shell.host,
                port=shell.port,
                user=shell.user,
                image=cube.data.image,
                spec_hash=template_hash,
                secrets=list(secret_map),
                skipped_secrets=[s.name for s in spec.secrets if s.name not in secret_map],
                warnings=warnings,
            )
        finally:
            try:
                shell.close()
            except Exception:  # noqa: BLE001 - closing must not hide the real error
                pass
    except BaseException as error:  # noqa: BLE001 - cleanup must run for Ctrl-C too
        failure = error

    # ---- A failure: clean up, then raise outside the except block ----
    # (raising here keeps the original error from hanging on the new one as its context)
    message = mask(_describe(failure))
    deleted = False
    delete_message: str | None = None
    if created and not keep_on_failure:
        try:
            client.cubes.delete(cube.id)
            deleted = True
        except Exception as delete_error:  # noqa: BLE001
            delete_message = mask(_describe(delete_error))
    if not isinstance(failure, Exception):
        raise failure
    del failure
    if delete_message is not None:
        raise SandboxUpError(
            phase=phase,
            message=f"{message} The new Cube {cube.id} could not be deleted either "
            f"({delete_message}); it bills until you delete it or its deadline passes.",
            cube_id=cube.id,
            deleted=False,
            kept=True,
        )
    raise SandboxUpError(
        phase=phase,
        message=message,
        cube_id=cube.id,
        deleted=deleted,
        kept=created and not deleted,
    )
