"""``run_job``: run one command, such as a test suite, on a throwaway Cube and get the result.

It creates a sandbox Cube (it deletes itself after ``delete_after_minutes``, 2 hours by default,
even if this process dies), waits for it to run, copies the local folder over with
``shell.files.sync``, runs the command in that folder with its output streamed, copies the
``pull`` paths back, and deletes the Cube, also on a failure and on Ctrl-C. The command's own exit
code is the result. Over the Cube's own SSH, like the rest of the SSH layer.

With no key given, a fresh Ed25519 key pair is made for the job, its public half goes into the Cube
and the private half never leaves this process: it is not stored, logged or returned. With
``cube_id``, the job runs on a Cube that already exists (you must give the ``private_key`` that
logs in to it) and the Cube is never deleted.
"""

from __future__ import annotations

import os
import secrets
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

from ._resume import resume_failure, resume_paused
from .errors import (
    CubeFailedError,
    HostKeyMismatchError,
    PrivateKeyError,
    RunJobError,
    WaitTimeoutError,
)
from .shell import CubeShell, load_private_key
from .sync import SyncResult, assert_pull_path, assert_remote_root, compile_excludes

DEFAULT_WAIT_TIMEOUT = 300.0
DEFAULT_DELETE_AFTER_MINUTES = 120
DEFAULT_REMOTE_PATH = "krova-job"


class _CubesLike(Protocol):
    def create(self, **kwargs: Any) -> Any: ...
    def get(self, cube_id: str) -> Any: ...
    def ssh(self, cube_id: str) -> Any: ...
    def connect(self, cube_id: str, **kwargs: Any) -> CubeShell: ...
    def delete(self, cube_id: str) -> None: ...
    def resume(self, cube_id: str) -> Any: ...


class _ClientLike(Protocol):
    cubes: _CubesLike


@dataclass
class RunJobSpec:
    """Where and how a job runs. Give ``image`` or ``snapshot_id`` for the Cube to create, or
    ``cube_id`` to use one that exists.

    - ``cube_id``: run on this existing Cube instead of creating one. It is never deleted. Needs
      ``private_key``.
    - ``name``: name of the Cube to create. Default ``job-`` and six random characters.
    - ``image`` or ``snapshot_id``: what to create the Cube from (not both).
    - ``vcpu`` (default 1), ``ram_gb`` (default 1), ``disk_gb`` (default 10; the snapshot's own
      disk when ``snapshot_id`` is given), ``region``.
    - ``delete_after_minutes``: Krova deletes the new Cube this many minutes from now (5 to
      43200), even if this process dies. Default 120.
    - ``local_dir``: local folder to copy to the Cube. Default ``"."``.
    - ``remote_path``: folder on the Cube, relative to the login directory or absolute. The command
      runs in it. Default ``"krova-job"``.
    - ``exclude``: glob patterns to leave out of the copy; see ``shell.files.sync``.
    - ``private_key``, ``passphrase``: the key that logs in to the Cube. Without a key a one-job
      key is generated (not allowed with ``cube_id``).
    - ``ssh_public_key``: public key for the new Cube. Default: derived from ``private_key``, or
      the generated one.
    - ``poll_interval``: seconds between looks at the Cube while waiting. Default 2.
    """

    cube_id: str | None = None
    name: str | None = None
    image: str | None = None
    snapshot_id: str | None = None
    vcpu: int = 1
    ram_gb: int = 1
    disk_gb: int | None = None
    region: str | None = None
    delete_after_minutes: int = DEFAULT_DELETE_AFTER_MINUTES
    local_dir: str | os.PathLike[str] = "."
    remote_path: str = DEFAULT_REMOTE_PATH
    exclude: Sequence[str] = field(default_factory=tuple)
    private_key: str | bytes | None = None
    passphrase: str | None = None
    ssh_public_key: str | None = None
    poll_interval: float = 2.0


@dataclass(frozen=True)
class RunJobResult:
    """What a job did.

    ``exit_code`` is the command's exit status, -1 when a signal ended it. ``created`` is true when
    this call created the Cube, ``deleted`` when it deleted it and ``kept`` when a created Cube was
    left running because of ``keep`` (``delete_at`` is then when Krova deletes it by itself).
    ``delete_error`` is set when deleting failed: the Cube still exists and still bills until its
    deadline. ``sync`` is what the copy to the Cube did; ``pulled`` what the copy back did, when
    ``pull`` was given and worked; ``pull_error`` says why it did not. A failed pull never changes
    ``exit_code``.
    """

    cube_id: str
    created: bool
    deleted: bool
    kept: bool
    exit_code: int
    stdout: str
    stderr: str
    sync: SyncResult
    delete_at: Any = None
    delete_error: str | None = None
    pulled: SyncResult | None = None
    pull_error: str | None = None
    connection_lost: bool = False


def _positive_int(name: str, value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} must be a whole number, 1 or more.")
    return value


def _generate_key() -> tuple[str, str]:
    """A new Ed25519 pair: the private key as OpenSSH text and the public key as one line."""
    private = ed25519.Ed25519PrivateKey.generate()
    private_text = private.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.OpenSSH,
        serialization.NoEncryption(),
    ).decode()
    public_text = (
        private.public_key()
        .public_bytes(serialization.Encoding.OpenSSH, serialization.PublicFormat.OpenSSH)
        .decode()
    )
    return private_text, public_text


def _public_key_of(private_key: str | bytes, passphrase: str | None) -> str:
    key = load_private_key(private_key, passphrase)
    return f"{key.get_name()} {key.get_base64()}"


def run_job(
    client: _ClientLike,
    spec: RunJobSpec,
    command: str | Sequence[str],
    *,
    pull: Sequence[str] | None = None,
    keep: bool = False,
    env: Mapping[str, str] | None = None,
    timeout: float | None = None,
    wait_timeout: float = DEFAULT_WAIT_TIMEOUT,
    on_stdout: Callable[[str], None] | None = None,
    on_stderr: Callable[[str], None] | None = None,
    on_status: Callable[[str], None] | None = None,
) -> RunJobResult:
    """Run ``command`` on a Cube. See the module header for the whole flow.

    ``client`` is a ``Krova`` client. ``command`` is a string run by the Cube's shell, or a list
    run as one command with each item quoted. ``pull`` lists files or folders on the Cube
    (relative to ``spec.remote_path``) to copy back into ``spec.local_dir`` after the command,
    pass or fail. ``keep=True`` leaves a Cube that this call created alone (its delete deadline
    still applies). ``env`` and ``timeout`` are for the command. ``wait_timeout`` is how long to
    wait for the Cube to run and take an SSH connection. ``on_stdout`` and ``on_stderr`` get the
    command's output as it arrives; ``on_status`` gets one short line per step.

    The Cube is deleted whatever happens: a failure, a timeout, Ctrl-C. A failure after the Cube
    was made raises ``RunJobError`` (its ``__cause__`` is the real error); Ctrl-C deletes the Cube
    and then raises ``KeyboardInterrupt`` as usual. A failure before anything was created raises
    the plain error. Everything that can be checked is checked before the Cube is created,
    because a Cube bills.
    """
    # Check everything that can be checked before a Cube exists.
    empty = command.strip() == "" if isinstance(command, str) else len(command) == 0
    if empty:
        raise ValueError("The command is empty.")
    if spec.cube_id is None and spec.image is None and spec.snapshot_id is None:
        raise ValueError("Give image or snapshot_id for the new Cube, or cube_id to use one.")
    if spec.image is not None and spec.snapshot_id is not None:
        raise ValueError("Give image or snapshot_id, not both.")
    if spec.cube_id is not None and spec.private_key is None:
        raise ValueError("Running on an existing Cube needs private_key, the key that logs in.")
    if spec.ssh_public_key is not None and spec.private_key is None:
        raise ValueError("ssh_public_key needs the matching private_key: the job cannot log in.")
    vcpu = _positive_int("vcpu", spec.vcpu)
    ram_gb = _positive_int("ram_gb", spec.ram_gb)
    disk_gb = (
        None
        if spec.disk_gb is None and spec.snapshot_id is not None
        else _positive_int("disk_gb", 10 if spec.disk_gb is None else spec.disk_gb)
    )
    delete_after = spec.delete_after_minutes
    if (
        isinstance(delete_after, bool)
        or not isinstance(delete_after, int)
        or not 5 <= delete_after <= 43200
    ):
        raise ValueError("delete_after_minutes must be a whole number from 5 to 43200.")
    local_dir = os.fspath(spec.local_dir)
    remote_path = assert_remote_root(spec.remote_path)
    pull_paths = [assert_pull_path(p) for p in (pull or [])]
    exclude = list(spec.exclude)
    compile_excludes(exclude)
    if not os.path.isdir(local_dir):
        raise ValueError(f"The local folder {local_dir!r} does not exist.")

    if spec.private_key is None:
        private_key, public_key = _generate_key()
    else:
        private_key = spec.private_key
        public_key = spec.ssh_public_key or _public_key_of(private_key, spec.passphrase)

    def status(message: str) -> None:
        if on_status is not None:
            on_status(message)

    cube_id = spec.cube_id
    created = False
    delete_at: Any = None
    shell: CubeShell | None = None
    result: dict[str, Any] | None = None
    failure: BaseException | None = None

    try:
        if cube_id is None:
            status("creating Cube")
            cube = client.cubes.create(
                name=spec.name or f"job-{secrets.token_hex(3)}",
                vcpu=vcpu,
                ram_gb=ram_gb,
                disk_gb=disk_gb,
                image=spec.image,
                snapshot_id=spec.snapshot_id,
                region=spec.region,
                ssh_public_key=public_key,
                sandbox=True,
                delete_after=delete_after,
            )
            cube_id = cube.id
            delete_at = getattr(cube, "delete_at", None)
            created = True
        else:
            cube = client.cubes.get(cube_id)

        # One deadline for "running" and then for sshd to take a connection.
        deadline = time.monotonic() + wait_timeout
        # Only a Cube that was given can be pausing or paused; a new one never is. A pause that is
        # under way reads ``stopping``: it is resumed once it has settled.
        resumed = False
        if not created:
            while cube.state == "stopping":
                if time.monotonic() >= deadline:
                    raise WaitTimeoutError(
                        f"Timed out after {wait_timeout:g}s waiting for Cube {cube_id} to be "
                        "running (last state stopping).",
                        cube_id=cube_id,
                        state="stopping",
                    )
                time.sleep(spec.poll_interval)
                cube = client.cubes.get(cube_id)
            if cube.state == "paused":
                status(f"resuming Cube {cube_id}")
                resume_paused(client.cubes, cube_id)
                resumed = True
        status(f"waiting for Cube {cube_id}")
        try:
            cube.wait_until_running(
                timeout=max(deadline - time.monotonic(), 0),
                poll_interval=spec.poll_interval,
                max_interval=max(spec.poll_interval, 10.0),
            )
        except CubeFailedError as error:
            failed = resume_failure(cube_id, error.state) if resumed else None
            if failed is None:
                raise
            raise CubeFailedError(failed, cube_id=cube_id, state=error.state) from None
        last = "not tried yet"
        while True:
            try:
                info = client.cubes.ssh(cube_id)
                if info.host and info.host_keys:
                    shell = client.cubes.connect(
                        cube_id, private_key=private_key, passphrase=spec.passphrase, timeout=10.0
                    )
                    break
                last = "the Cube has no SSH address or host key yet"
            except (HostKeyMismatchError, PrivateKeyError):
                # A host that presents another key is a security failure, not "not ready yet".
                raise
            except Exception as error:
                last = str(error) or type(error).__name__
            if time.monotonic() >= deadline:
                raise WaitTimeoutError(
                    f"Timed out after {wait_timeout:g}s waiting for SSH on Cube {cube_id} "
                    f"({last}).",
                    cube_id=cube_id,
                    state="running",
                )
            time.sleep(spec.poll_interval)
        status(f"connected to Cube {cube_id}")

        status(f"syncing {local_dir} to {remote_path}")
        synced = shell.files.sync(local_dir, remote_path, exclude=exclude)

        status(f"running: {command if isinstance(command, str) else ' '.join(command)}")
        ran = shell.run(
            command,
            cwd=remote_path,
            env=env,
            timeout=timeout,
            on_stdout=on_stdout,
            on_stderr=on_stderr,
        )
        result = {
            "exit_code": ran.exit_code,
            "stdout": ran.stdout,
            "stderr": ran.stderr,
            "sync": synced,
            "connection_lost": ran.connection_lost,
        }
        if ran.connection_lost:
            status(f"lost the connection to Cube {cube_id} while the command was running")

        if pull_paths and not ran.connection_lost:
            status(f"pulling {', '.join(pull_paths)}")
            try:
                result["pulled"] = shell.files.sync(local_dir, remote_path, pull=pull_paths)
            except Exception as error:
                result["pull_error"] = str(error)
    except BaseException as error:  # noqa: BLE001 - cleanup must run for Ctrl-C too
        failure = error

    # Clean up, whatever happened.
    if shell is not None:
        try:
            shell.close()
        except Exception:
            pass
    deleted = False
    delete_error: str | None = None
    kept = created and keep
    if created and not kept and cube_id is not None:
        status("deleting Cube")
        try:
            client.cubes.delete(cube_id)
            deleted = True
        except Exception as error:
            delete_error = str(error) or type(error).__name__

    if failure is not None or result is None:
        if failure is None or not isinstance(failure, Exception):
            raise failure if failure is not None else RuntimeError("the job produced no result")
        if cube_id is None:
            raise failure  # nothing was created: the plain error, an API error from create
        raise RunJobError(
            str(failure) or type(failure).__name__,
            cube_id=cube_id,
            deleted=deleted,
            delete_error=delete_error,
        ) from failure

    return RunJobResult(
        cube_id=cube_id,  # type: ignore[arg-type]
        created=created,
        deleted=deleted,
        kept=kept,
        delete_at=delete_at if created else None,
        delete_error=delete_error,
        **result,
    )
