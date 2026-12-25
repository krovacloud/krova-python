"""``sandbox_up``: bring a sandbox Cube up from a spec, or find it again.

Environment variables from the spec are written to the Cube over SSH. Secrets are read by name
from this machine and sent over SSH on standard input to a file only the Cube's login user can
read (mode 0600). They never go in ``userData``, the create request, labels, logs, error text, a
``repr`` or a traceback.
"""

from __future__ import annotations

import hashlib
import os
import signal
import threading
import time
import uuid
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, replace
from types import FrameType
from typing import Any

from .._resume import resume_paused
from ..errors import (
    BillingRefusedError,
    HostKeyMismatchError,
    KrovaError,
    PortWaitTimeout,
    PrivateKeyError,
)
from ..shell import CubeShell, load_private_key, open_shell
from .dockerfile import apply_dockerfile
from .errors import SandboxError, SandboxUpError, cube_tail
from .find import (
    SANDBOX_ID_LABEL,
    SANDBOX_LABEL,
    SANDBOX_RUN_LABEL,
    bound_labels,
    find_sandbox_cubes,
    is_gone,
    is_owned_cube,
    protected_cube_ids,
    sandbox_owner_id,
)
from .hash import canonical_json, spec_hash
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
from .secret import (
    Secret,
    SecretMasker,
    SecretsError,
    check_secret_length,
    mask_secrets,
    render_env_file,
    shell_quote,
)
from .template import (
    BuildFatal,
    TemplateOutcome,
    assert_no_secrets_in_setup,
    prepare_template,
)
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
    template: TemplateOutcome | None = None
    secrets: list[str] = field(default_factory=list)
    skipped_secrets: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def public_key_of(private_key: str | bytes, passphrase: str | None = None) -> str:
    """``ssh-ed25519 AAAA...``: the line a Cube's ``authorized_keys`` takes, from a private key."""
    key = load_private_key(private_key, passphrase)
    return f"{key.get_name()} {key.get_base64()}"


def create_kwargs(
    spec: SandboxSpec, ssh_public_key: str, run_id: str | None = None
) -> dict[str, Any]:
    """The arguments of ``cubes.create`` for a spec. There is no ``user_data``, and no secret.
    With ``run_id`` the Cube also gets the label ``sandbox-run`` until ``sandbox_up`` binds it:
    it proves the Cube the API answers with is the one this run asked for, and ``sandbox_up``
    replaces it with the ``sandbox-id`` label (which needs the Cube's id) right after."""
    kwargs: dict[str, Any] = {
        "name": spec.name,
        "vcpu": spec.resources.vcpu,
        "ram_gb": spec.resources.ram_gb,
        "ssh_public_key": ssh_public_key,
        "labels": {
            **spec.labels,
            SANDBOX_LABEL: spec.name,
            **({SANDBOX_RUN_LABEL: run_id} if run_id is not None else {}),
        },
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


def create_body(spec: SandboxSpec, ssh_public_key: str) -> dict[str, Any]:
    """The create request as the JSON body the API sees it (camelCase), without the ``sandbox-run``
    label. Node's ``createBody`` makes the same value, and the Idempotency-Key hashes it."""
    resources: dict[str, Any] = {"vcpu": spec.resources.vcpu, "ramGb": spec.resources.ram_gb}
    if spec.template is None:
        resources["diskGb"] = spec.resources.disk_gb
    body: dict[str, Any] = {
        "name": spec.name,
        "resources": resources,
        "sshPublicKey": ssh_public_key,
        "labels": {**spec.labels, SANDBOX_LABEL: spec.name},
    }
    if spec.template is not None:
        body["snapshotId"] = spec.template
    elif spec.image is not None:
        body["image"] = spec.image
    if spec.region is not None:
        body["region"] = spec.region
    if spec.ttl_minutes is not None:
        body["sandbox"] = True
        body["deleteAfter"] = spec.ttl_minutes
    if spec.idle is not None:
        body["idleTimeoutMinutes"] = spec.idle.after_minutes
        body["idleAction"] = spec.idle.action
    return body


_IDEMPOTENCY_WINDOW_MS = 10 * 60 * 1000


def idempotency_key_for(
    space_id: str, spec: SandboxSpec, ssh_public_key: str, now_ms: int | None = None
) -> str:
    """The Idempotency-Key of a create, the same text as Node's: ``sandbox-`` and the first 32 hex
    digits of SHA-256 of the Space, the name and the canonical JSON of the create body (without
    ``sandbox-run``), NUL-separated, then ``-`` and the number of the 10-minute window.

    Two runs started together for one sandbox send the same key. The API keeps a key for 24 hours
    and answers it with the first response, which is why ``sandbox_up`` reads the Cube back and
    asks again under ``<key>-<uuid>`` when that Cube is gone. It holds no secret.
    """
    text = f"{space_id}\0{spec.name}\0{canonical_json(create_body(spec, ssh_public_key))}"
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:32]
    window = (int(time.time() * 1000) if now_ms is None else now_ms) // _IDEMPOTENCY_WINDOW_MS
    return f"sandbox-{digest}-{window}"


def _describe(error: BaseException) -> str:
    return str(error) or type(error).__name__


def _wait_running(client: Any, cube: Any, *, poll_interval: float, timeout: float) -> Any:
    """Wait for the Cube to be running: a paused one is resumed (never cold started) and a stopped
    one is woken."""
    deadline = time.monotonic() + timeout
    resumed = woken = False
    while True:
        if cube.state == "running":
            return cube
        if cube.state in ("error", "deleted"):
            data = cube.data.last_error
            why = f" ({data.message})" if data is not None else ""
            raise SandboxError(f"The Cube is in the {cube.state} state{why}.")
        # The API claims the Cube (booting) before it answers a resume, so these two are final.
        if resumed and cube.state == "paused":
            raise SandboxError(
                f"The resume did not happen: the Cube {cube.id} is paused again (its memory is "
                "kept). Try again."
            )
        if resumed and cube.state == "stopped":
            raise SandboxError(
                f"The Cube {cube.id} ended stopped instead of resuming: its memory could not be "
                "loaded, or it was powered off. Its disk is kept. Run sandbox up again to boot it "
                "fresh."
            )
        if time.monotonic() > deadline:
            raise SandboxError(
                f"The Cube was not running after {round(timeout)}s (last state: {cube.state})."
            )
        # A Cube that is pausing or powering off reads ``stopping``: it is started once settled.
        if cube.state == "paused":
            resume_paused(client.cubes, cube.id)
            resumed = True
        elif cube.state == "stopped" and not woken:
            client.cubes.wake(cube.id)
            woken = True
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
    """Log in, retrying with a growing pause until ``timeout`` ends. Host keys the API has not
    captured yet are waited for, never treated as a failure of the Cube; a host key that does not
    match, or a private key that cannot be read, is never retried."""
    deadline = time.monotonic() + timeout
    last = "no answer"
    no_keys = False
    attempt = 0
    while True:
        try:
            info = client.cubes.ssh(cube_id)
            if info.host and info.host_keys:
                return open_shell(
                    host=info.host,
                    port=info.port,
                    user=info.user,
                    host_keys=info.host_keys,
                    private_key=private_key,
                    passphrase=passphrase,
                    timeout=10.0,
                )
            no_keys = True
            last = "the API has no SSH host keys for the Cube yet"
        except (HostKeyMismatchError, PrivateKeyError):
            raise
        except KrovaError as error:
            if error.status is not None and error.status < 500 and error.status != 429:
                raise
            no_keys = False
            last = _describe(error)
        except Exception as error:  # noqa: BLE001 - the Cube's sshd may not be up yet
            no_keys = False
            last = _describe(error)
        left = deadline - time.monotonic()
        if left <= 0:
            if no_keys:
                raise SandboxError(
                    f"The API still had no SSH host keys for the Cube after {round(timeout)}s, so "
                    "it cannot check who it is talking to. Nothing was sent to the Cube."
                )
            raise SandboxError(
                f"Could not log in over SSH within {round(timeout)}s: {last}. If the message says "
                "authentication failed, the private key is not the one this Cube was created with."
            )
        time.sleep(min(retry * 2 ** min(attempt, 3), 10.0, left))
        attempt += 1


def check_ready(
    shell: CubeShell,
    spec: SandboxSpec,
    ready: ReadyCheck,
    mask: SecretMasker,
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
    mask: SecretMasker,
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
    mask: SecretMasker,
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


class _CreateRefused(SandboxError):
    """The Cube this call made is not one ``sandbox_up`` will use (it is protected, or it does not
    carry the label that was asked for). ``cube`` is that Cube; it is this call's, so it is
    deleted like on any other failure."""

    def __init__(self, message: str, cube: Any) -> None:
        super().__init__(message)
        self.cube = cube


def _live_cube(client: Any, cube_id: str) -> Any | None:
    """The Cube as it is now, or ``None`` when it is gone or being deleted."""
    try:
        cube = client.cubes.get(cube_id)
    except KrovaError as error:
        if error.status == 404:
            return None
        raise
    return None if is_gone(cube) else cube


def _check_made(cube: Any, name: str) -> None:
    """The Cube this run made must carry exactly the label ``sandbox=<name>`` and have no
    termination protection, as on a Cube that ``find`` returns. Checked again here because the
    answer of the API is not yet known to be the Cube that was asked for."""
    problem = None
    if cube.labels.get(SANDBOX_LABEL) != name:
        problem = f"does not carry the label sandbox={name}"
    elif protected_cube_ids([cube]):
        problem = "has termination protection, so it is not a sandbox this tool will use"
    if problem is not None:
        raise _CreateRefused(
            f"The API answered the create with the Cube {cube.id}, which {problem}. Nothing was "
            "sent to it.",
            cube,
        )


def _create_cube(
    client: Any,
    kwargs: dict[str, Any],
    run_id: str,
    key: str,
    key_was_given: bool,
    name: str,
) -> tuple[Any, bool]:
    """Make the Cube, then read it back. Returns ``(cube, mine)``: ``mine`` is True exactly when
    the Cube carries this run's ``sandbox-run`` label, so this call made it.

    The API keeps an Idempotency-Key for 24 hours and answers it with the first response, even
    after that Cube was deleted: when the Cube cannot be read, the request is made once more under
    ``<key>-<uuid>``, but only when the key was derived here and not given by the caller. A Cube
    that carries another run's label (the same key, started at the same time) is not mine and is
    never deleted by this call.

    The API also ties a key to the body of its first request, and the body of every run holds its
    own ``sandbox-run`` label, so a second run under the same derived key is answered 422
    ``idempotency_key_reused``. For a key derived here (never one the caller gave, whose 422 is
    raised) this then lists the live Cubes with the label: more than one is refused, one is
    returned as another run's (``mine`` False; the caller adopts it only if it proves to be this
    key's), and with none the request is made once more under ``<key>-<uuid>``. A 409 (the first
    request with the key is still being processed) is raised.

    A Cube this call made that cannot be read back is deleted, since nothing else would claim it.
    """
    made: Any = None
    seen: Any = None
    try:
        made = client.cubes.create(**kwargs, idempotency_key=key)
    except KrovaError as error:
        if key_was_given or not _is_key_reused(error):
            raise
        others = find_sandbox_cubes(client, name)
        if len(others) > 1:
            raise SpecError(
                [
                    SpecIssue(
                        "/name",
                        f"{len(others)} Cubes carry the label sandbox={name} "
                        f"({', '.join(c.id for c in others)}). Check that they are all yours, "
                        "end the extra ones with sandbox_down, then run up again.",
                    )
                ]
            ) from None
        seen = others[0] if others else None
        if seen is None:
            made = client.cubes.create(**kwargs, idempotency_key=f"{key}-{uuid.uuid4()}")

    def read_back(answer: Any) -> Any | None:
        try:
            return _live_cube(client, answer.id)
        except Exception as error:  # noqa: BLE001 - whatever the read says, the Cube must go
            ours = answer.labels.get(SANDBOX_RUN_LABEL) == run_id
            deleted = False
            if ours:
                try:
                    client.cubes.delete(answer.id)
                    deleted = True
                except Exception:  # noqa: BLE001 - said below
                    pass
            raise SandboxUpError(
                phase="create-cube",
                message=f"The Cube {answer.id} was made but could not be read back "
                f"({_describe(error)})."
                + (
                    ""
                    if deleted
                    else " It could not be deleted either; sandbox_down removes it (with the same "
                    "SSH key) once it is 15 minutes old, or delete it by hand."
                ),
                cube_id=answer.id,
                deleted=deleted,
                kept=not deleted,
            ) from None

    if seen is None and made is not None:
        seen = read_back(made)
        if seen is None and not key_was_given:
            # The API answers one key with one Cube for 24 hours. After a down that Cube is gone.
            made = client.cubes.create(**kwargs, idempotency_key=f"{key}-{uuid.uuid4()}")
            seen = read_back(made)
        if seen is None:
            raise SandboxError(
                f"The Cube {made.id} that the API answered the create with cannot be read or is "
                "being deleted"
                + (
                    ": the Idempotency-Key you gave was used before, and the API answers a key it "
                    "has seen with its first response for 24 hours. Give a new key."
                    if key_was_given
                    else "."
                )
            )
    if seen is None:
        raise SandboxError("The create was answered without a Cube.")
    return seen, seen.labels.get(SANDBOX_RUN_LABEL) == run_id


def _is_key_reused(error: KrovaError) -> bool:
    """The 422 the API answers a create with when its Idempotency-Key was first used for another
    body (krova-cloud ``lib/api/idempotency.ts``): status 422 and the code
    ``idempotency_key_reused`` (in the error or the body), or the word idempotency in the text."""
    if error.status != 422:
        return False
    body_code = error.body.get("code") if isinstance(error.body, dict) else None
    return (
        error.code == "idempotency_key_reused"
        or body_code == "idempotency_key_reused"
        or "idempotency" in error.message.lower()
    )


def _confirm_owned(
    client: Any,
    start: Any,
    name: str,
    private_key: str | bytes,
    *,
    ownership_wait: float,
    poll: float,
) -> Any:
    """Return the Cube once it carries the ``sandbox-id`` that this key works out for it, or
    refuse. A Cube that has the run label and no id is another run's, between its create and its
    bind: wait for it (up to ``ownership_wait`` seconds). Anything else, a label put on by hand or
    copied from another Cube, is refused before any login or secret."""
    deadline = time.monotonic() + ownership_wait
    current = start
    while True:
        if is_owned_cube(current, client.space_id, name, private_key):
            return current
        in_creation = (
            current.labels.get(SANDBOX_ID_LABEL) is None
            and current.labels.get(SANDBOX_RUN_LABEL) is not None
        )
        if not in_creation or time.monotonic() >= deadline:
            raise SandboxUpError(
                phase="find",
                message=f"The Cube {current.id} carries the label sandbox={name} but not the "
                f"{SANDBOX_ID_LABEL} that sandbox up works out from this SSH key for this Cube, "
                "so it was not made by this tool with this key (a label can be set by hand or "
                "copied from another Cube). No secret was sent to it and nothing was changed. "
                "Choose another name, or use the key that made it. (If it is what an earlier "
                "sandbox up left unfinished, it has a sandbox-run label and no sandbox-id, and "
                "sandbox down removes it once it is 15 minutes old.)",
                cube_id=current.id,
                deleted=False,
            )
        time.sleep(poll)
        later = _live_cube(client, current.id)
        if later is None:
            raise SandboxUpError(
                phase="find",
                message=f"The Cube {current.id} went away while waiting for it to be bound to "
                "its owner. Run up again.",
                cube_id=current.id,
                deleted=False,
            )
        current = later


def _adopt(
    client: Any,
    candidate: Any,
    name: str,
    private_key: str | bytes,
    *,
    ownership_wait: float,
    poll: float,
) -> Any:
    """Take over a Cube this call did not make, after proving that it is this key's own."""
    if candidate.state == "error":
        last_error = candidate.data.last_error
        why = f" ({last_error.message})" if last_error is not None else ""
        raise SandboxUpError(
            phase="find",
            message=f"The Cube {candidate.id} is in the error state{why}. Delete it with "
            "sandbox_down, then run up again.",
            cube_id=candidate.id,
            deleted=False,
        )
    # A hand-set label proves nothing, and a label can be copied: only an id that this key works
    # out for this Cube counts.
    if protected_cube_ids([candidate]):
        raise SandboxUpError(
            phase="find",
            message=f"The Cube {candidate.id} carries the label sandbox={name} but has "
            "termination protection on, so it is not a sandbox this tool will use. Nothing was "
            "changed. Choose another name, or remove the label.",
            cube_id=candidate.id,
            deleted=False,
        )
    return _confirm_owned(
        client, candidate, name, private_key, ownership_wait=ownership_wait, poll=poll
    )


def _noop() -> None:
    return None


def _signals_as_interrupt() -> Callable[[], None]:
    """Make SIGTERM and SIGHUP (a closed terminal) raise ``KeyboardInterrupt`` on the main thread,
    as Ctrl-C does, so the cleanup of a half-made Cube runs when a process is stopped. Returns the
    function that puts the old handlers back. Off the main thread signals cannot be set, and
    nothing is changed."""
    if threading.current_thread() is not threading.main_thread():
        return _noop

    def make_handler(label: str) -> Callable[[int, FrameType | None], None]:
        def handler(signum: int, frame: FrameType | None) -> None:
            raise KeyboardInterrupt(f"terminated ({label})")

        return handler

    previous: dict[int, Any] = {}
    for label in ("SIGTERM", "SIGHUP"):
        number = getattr(signal, label, None)  # SIGHUP does not exist on Windows
        if number is None:
            continue
        try:
            previous[number] = signal.signal(number, make_handler(label))
        except (ValueError, OSError):
            continue

    def restore() -> None:
        for number, handler in previous.items():
            if handler is not None:
                try:
                    signal.signal(number, handler)
                except (ValueError, OSError):
                    pass

    return restore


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
    ownership_wait: float = 20.0,
    template_cache: bool = True,
    fresh: bool = False,
    max_template_age: float | None = None,
    build_timeout: float | None = None,
    delete_retry: float = 5.0,
    delete_timeout: float = 600.0,
    dockerfile: str | os.PathLike[str] | None = None,
) -> SandboxUpResult:
    """Bring a sandbox up from a spec, or find it again.

    It looks for a Cube labeled ``sandbox=<name>``; it takes one over only when it carries the
    ``sandbox-id`` that this key works out for it (see ``sandbox_owner_id``), is not protected and
    is not in the error state, else it raises ``SandboxUpError`` in the ``find`` step before any
    login. A Cube that another run has made and not yet bound is waited for, up to
    ``ownership_wait`` seconds. With none it creates one (no ``user_data``, an
    Idempotency-Key derived from the Space, the name and the request, the secrets nowhere in the
    request), binds it to its owner with one label update, waits
    for it to run, logs in over SSH with the host keys the API gives (waiting, up to
    ``ssh_timeout``, for keys the API has not captured yet) and pins them, and then runs the
    phases:

    1. ``setup``, the first time only, with ``setup_env`` and no env or secrets (they are not on
       the Cube yet).
    2. env and secrets are written to ``~/.krova/env`` and ``~/.krova/secrets.env``, mode 0600,
       from standard input.
    3. ``create`` (files, commands, services), the first time only.
    4. ``start``, every time.
    5. ``ready``, retried until it passes or ``timeouts.ready`` ends.

    A spec with an image and a setup (a ``setup`` command or a baked setup file) is built once
    on a builder Cube whose disk is kept as a template, and the next run with the same setup
    forks it instead of running setup again. ``template_cache=False`` turns that off,
    ``fresh=True`` builds a new template even when one exists, and ``max_template_age``
    (seconds, default 14 days) is how old a template may be. A cache that cannot be used never
    stops ``up``: setup runs on the sandbox Cube and a warning says why. ``dockerfile`` is a
    path to a Dockerfile of the supported subset; its image, baked files and setup replace the
    spec's (see ``apply_dockerfile``).

    A second call finds the same Cube and makes no new one: a stopped Cube is started and a paused
    one is resumed with its memory. A failure after this call made the Cube
    deletes it, unless ``keep_on_failure``; Ctrl-C and SIGTERM do the same and then raise
    ``KeyboardInterrupt`` saying what became of the Cube. A required secret with no value,
    a secret shorter than 4 characters,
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

    if dockerfile is not None:
        path = os.fspath(dockerfile)
        try:
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
        except OSError as error:
            raise SpecError(
                [SpecIssue("/dockerfile", f"cannot read {path}: {error.strerror or error}")]
            ) from None
        spec = apply_dockerfile(spec, text, context_dir=os.path.dirname(os.path.abspath(path)))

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
    for secret_name, secret_value in secret_map.items():
        check_secret_length(secret_name, secret_value.reveal())
    mask = mask_secrets(list(secret_map.values()))
    # A spec with an image and a setup gets a template. Its setup is baked into a disk that
    # anyone who can fork it can read, so a secret may not be part of it.
    cache_applies = (
        template_cache
        and template_hash is not None
        and (spec.setup is not None or any(f.phase == "setup" for f in spec.files))
    )
    if cache_applies:
        assert_no_secrets_in_setup(
            spec, {name: secret.reveal() for name, secret in secret_map.items()}, reader
        )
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
                    f"({', '.join(c.id for c in found)}). Check that they are all yours, end the "
                    "extra ones, or all of them with sandbox_down(..., allow_many=True), then run "
                    "up again.",
                )
            ]
        )
    existing = found[0] if found else None
    emit(UpEvent("find", "done", f"found {existing.id}" if existing else "none found"))

    warnings: list[str] = []
    created = False
    cube: Any = None
    template: TemplateOutcome | None = None
    wait_poll = min(poll_interval, 1.0)

    def adopt(candidate: Any) -> Any:
        owned = _adopt(
            client,
            candidate,
            spec.name,
            private_key,
            ownership_wait=ownership_wait,
            poll=wait_poll,
        )
        if spec.image is not None and owned.data.image != spec.image:
            warnings.append(
                f"The Cube uses the image {owned.data.image}, but the spec says {spec.image}. "
                "The Cube was not changed; run sandbox_down and up to apply it."
            )
        size = owned.data.resources
        if size.vcpu != spec.resources.vcpu or size.ram_gb != spec.resources.ram_gb:
            warnings.append(
                f"The Cube has {size.vcpu:g} vCPU and {size.ram_gb:g} GB RAM, but the spec says "
                f"{spec.resources.vcpu} and {spec.resources.ram_gb}. The Cube was not changed."
            )
        return owned

    if existing is not None:
        cube = adopt(existing)

    # From here an interrupt must not leave a Cube behind: SIGTERM and SIGHUP are turned into
    # Ctrl-C before the create call, and stay that way until the cleanup has finished.
    phase = "create-cube"
    failure: BaseException | None = None
    result: SandboxUpResult | None = None
    restore_signals = _signals_as_interrupt() if existing is None else _noop
    try:
        if existing is None:
            if cache_applies and template_hash is not None:
                # Find a template for this setup, or build one. It never makes the sandbox Cube:
                # it only says what to make it from.
                phase = "template"
                try:
                    template = prepare_template(
                        client,
                        spec,
                        template_hash,
                        ssh_public_key=ssh_public_key,
                        private_key=private_key,
                        passphrase=passphrase,
                        read_file=reader,
                        mask=mask,
                        warnings=warnings,
                        fresh=fresh,
                        max_template_age=max_template_age,
                        build_timeout=build_timeout,
                        delete_retry=delete_retry,
                        delete_timeout=delete_timeout,
                        poll_interval=poll_interval,
                        boot_timeout=boot_timeout,
                        ssh_timeout=ssh_timeout,
                        ssh_retry=ssh_retry,
                        on_event=lambda phase, status, detail: emit(
                            UpEvent(phase, status, detail)
                        ),
                        on_output=(
                            lambda text, stream: on_output(UpOutput("setup", stream, text))
                        )
                        if on_output is not None
                        else None,
                    )
                except BuildFatal as error:
                    raise SandboxUpError(
                        phase="template", message=mask(str(error)), deleted=False
                    ) from None
            phase = "create-cube"
            emit(UpEvent("create-cube", "start"))

            def make(for_spec: SandboxSpec, tail: str) -> tuple[Any, bool]:
                # A value of this run only. The Cube that comes back is this call's own exactly
                # when it carries it.
                run_id = str(uuid.uuid4())
                key = (
                    f"{idempotency_key}{tail}"
                    if idempotency_key is not None
                    else idempotency_key_for(client.space_id, for_spec, ssh_public_key)
                )
                return _create_cube(
                    client,
                    create_kwargs(for_spec, ssh_public_key, run_id),
                    run_id,
                    key,
                    idempotency_key is not None,
                    spec.name,
                )

            if template is not None and template.outcome != "uncached":
                try:
                    cube, mine = make(replace(spec, template=template.snapshot_id), "")
                except BillingRefusedError:
                    # The Space's billing refused the create (no pool room, no plan). The same
                    # request from the image is refused the same way, so say so at once.
                    raise
                except KrovaError as error:
                    # The template could not be used (deleted since the lookup, a plan or
                    # permission refusal). Nothing was made, so make the Cube from the image.
                    warnings.append(
                        f"The template {template.snapshot_id} could not be used "
                        f"({_describe(error)}). The Cube was made from the image and setup "
                        "runs on it."
                    )
                    template = TemplateOutcome(
                        hash=template.hash, outcome="uncached", reason=_describe(error)
                    )
                    cube, mine = make(spec, "-uncached")
            else:
                cube, mine = make(spec, "")
            if mine:
                created = True
                _check_made(cube, spec.name)
                detail = cube.id
            else:
                # Another run's Cube (the same key, started at the same time): never ours to
                # delete, and it must prove it is this key's.
                phase = "find"
                cube = adopt(cube)
                detail = f"{cube.id} (made by another run started at the same time)"
            emit(UpEvent("create-cube", "done", detail))
            if created:
                # Bind the Cube to its owner: the id names this Cube, so a copy of it on another
                # Cube does not match. One update replaces every label, which drops sandbox-run.
                phase = "create-cube"
                owner = sandbox_owner_id(client.space_id, spec.name, private_key, cube.id)
                # The API has no compare-and-set on labels and a label update replaces them all, so
                # read the labels as they are now and keep any that another tool added since the
                # create: the window is narrowed, not closed.
                current = client.cubes.get(cube.id)
                client.cubes.set_labels(
                    cube.id, bound_labels(dict(current.labels), spec.name, owner)
                )

        # ---- Boot ----
        phase = "boot"
        emit(UpEvent("boot", "start"))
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
                    forked = template is not None and template.outcome != "uncached"
                    emit(
                        UpEvent(
                            "setup",
                            "skipped",
                            "the Cube was forked from the template cache, which has the setup"
                            if forked
                            else "already done on this Cube",
                        )
                    )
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

            result = SandboxUpResult(
                name=spec.name,
                cube_id=cube.id,
                created=created,
                state="running",
                host=shell.host,
                port=shell.port,
                user=shell.user,
                image=cube.data.image,
                spec_hash=template_hash,
                template=template,
                secrets=list(secret_map),
                skipped_secrets=[s.name for s in spec.secrets if s.name not in secret_map],
                warnings=warnings,
            )
        finally:
            try:
                shell.close()
            except Exception:  # noqa: BLE001 - closing must not hide the real error
                pass
    except BaseException as error:  # noqa: BLE001 - cleanup must run for Ctrl-C and SIGTERM too
        failure = error
        if isinstance(error, _CreateRefused):
            cube, created = error.cube, True

    if failure is None:
        restore_signals()
        assert result is not None
        return result

    # ---- A failure: clean up, then raise outside the except block ----
    # (raising here keeps the original error from hanging on the new one as its context). The
    # SIGTERM handler stays until the cleanup is over, and a second interrupt during the delete
    # is caught, so the message about the Cube is still the one that comes out.
    try:
        if isinstance(failure, SandboxUpError) and not created:
            # The Cube of another run did not prove to be this key's (see _adopt): the error
            # already says what became of it, and this call has no Cube of its own to clean up.
            raise failure
        message = mask(_describe(failure))
        if cube is None:
            # The create call itself failed or was interrupted: there is no Cube id to clean up.
            if isinstance(failure, KeyboardInterrupt):
                raise KeyboardInterrupt(
                    "sandbox up was interrupted while the Cube was being made. A Cube may exist: "
                    f"look for the label sandbox={spec.name} with sandbox_status, and end it "
                    "with sandbox_down."
                ) from None
            raise failure
        deleted = False
        delete_message: str | None = None
        delete_interrupted = False
        if created and not keep_on_failure:
            try:
                client.cubes.delete(cube.id)
                deleted = True
            except KeyboardInterrupt:
                delete_interrupted = True
            except Exception as delete_error:  # noqa: BLE001
                delete_message = mask(_describe(delete_error))
        bills_until = (
            "until you delete it or its deadline passes"
            if spec.ttl_minutes is not None
            else "until you delete it"
        )
        if isinstance(failure, KeyboardInterrupt) or delete_interrupted:
            # Ctrl-C and SIGTERM: stay an interrupt, but say what happened to the Cube.
            if delete_interrupted:
                tail = (
                    f" The new Cube {cube.id} was being deleted when the run was interrupted "
                    "again, so it may still exist and bill: check it with sandbox_status and end "
                    "it with sandbox_down."
                )
            else:
                tail = cube_tail(cube.id, deleted=deleted, kept=created and not deleted)
            if delete_message is not None:
                tail += f" It could not be deleted ({delete_message}); it bills {bills_until}."
            raise KeyboardInterrupt(
                f"sandbox up was interrupted in the {phase} step.{tail}"
            ) from None
        if not isinstance(failure, Exception):
            raise failure
        if delete_message is not None:
            raise SandboxUpError(
                phase=phase,
                message=f"{message} The new Cube {cube.id} could not be deleted either "
                f"({delete_message}); it bills {bills_until}.",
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
    finally:
        restore_signals()
