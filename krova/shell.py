"""Run commands and move files on a Cube over its own SSH.

This module uses SSH (``krova.guest`` is the separate exec and files API). Commands and files go
straight from your process to the Cube's SSH server, with a private key you supply. The Cube's host
keys come from the API
(``cubes.ssh``) and are checked on every connection; there is no way to skip that check.
"""

from __future__ import annotations

import base64
import codecs
import errno
import io
import math
import os
import posixpath
import queue
import re
import shlex
import stat
import threading
import time
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from types import TracebackType
from typing import TYPE_CHECKING, Any, Literal, Protocol

import paramiko
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, rsa

from .errors import (
    HostKeyMismatchError,
    OutputLimitError,
    PrivateKeyError,
    RunTimeoutError,
    SshFileError,
    SshFileNotFoundError,
    SshPermissionError,
    safe_text,
)

if TYPE_CHECKING:
    from .sync import SyncResult

_ENV_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_SIGNAL_NAME = re.compile(r"[A-Z][A-Z0-9]{1,9}")
_READ_CHUNK = 32768
# After a spawned process exits, how long wait() lets the output readers finish before it closes
# the channel. A grandchild that kept stdout open would otherwise hold wait() forever.
_DRAIN_GRACE = 5.0

# Preferred first: paramiko offers the first pinned key's type to the server first.
_TYPE_ORDER = {"ssh-ed25519": 0}


class HostKeyLike(Protocol):
    type: str
    key: str


@dataclass(frozen=True)
class RunResult:
    """What a command printed and how it ended.

    ``exit_code`` is -1 when the server reported no exit status, for example when the command was
    killed by a signal.

    ``connection_lost`` is true when the command's channel closed with neither an exit status
    nor a signal: the connection dropped (the Cube froze, the network went away or its SSH server
    died) while the command ran. Then ``exit_code`` is -1, the output is only what arrived before
    the drop, and the command may still be running on the Cube. A connection that stops answering
    is noticed by the keepalive (``keepalive_interval`` on ``connect``).
    """

    stdout: str
    stderr: str
    exit_code: int
    connection_lost: bool = False


@dataclass(frozen=True)
class ExitStatus:
    """How a spawned process ended.

    ``exit_code`` is -1 when the server sent no exit status, which is what happens when a signal
    ended the process. ``signal`` then names it without the ``SIG`` prefix (``"TERM"``), if the
    server reported one; it is ``None`` for a normal exit.
    """

    exit_code: int
    signal: str | None


# The signal names RFC 4254 section 6.9 defines for the SSH ``signal`` request.
SSH_SIGNALS = frozenset(
    ["ABRT", "ALRM", "FPE", "HUP", "ILL", "INT", "KILL", "PIPE", "QUIT", "SEGV", "TERM"]
    + ["USR1", "USR2"]
)


def normalize_signal(name: str, allowed: frozenset[str] | None = None) -> str:
    """``"sigterm"`` and ``"TERM"`` both become ``"TERM"``. Only names are accepted, because signal
    numbers differ between systems and the Cube is not your machine. With ``allowed``, a name
    outside that set raises too."""
    if not isinstance(name, str):
        raise ValueError("a signal is a name such as 'TERM' or 'SIGKILL'")
    upper = name.upper()
    upper = upper[3:] if upper.startswith("SIG") else upper
    if not _SIGNAL_NAME.fullmatch(upper) or (allowed is not None and upper not in allowed):
        raise ValueError(f"invalid signal name: {name!r}")
    return upper


def build_command(
    command: str | Sequence[str],
    cwd: str | None = None,
    env: Mapping[str, str] | None = None,
) -> str:
    """Return the string sent to the remote shell.

    A ``str`` command is run as written. A list is joined with each argument quoted, so no
    argument can start a second command. ``cwd`` and ``env`` values are quoted here. Without
    ``cwd`` or ``env`` the command is sent as it is.

    ``env`` values end up in the command line, where the Cube's process list (``ps``) shows
    them to every user who can see your processes. Pass secrets as files or on stdin instead.
    """
    if isinstance(command, str):
        text = command
        is_list = False
    else:
        args = list(command)
        if not args or not all(isinstance(a, str) for a in args):
            raise ValueError("command must be a string or a non-empty list of strings")
        text = " ".join(shlex.quote(a) for a in args)
        is_list = True
    if not text.strip():
        raise ValueError("command is empty")
    if "\x00" in text:
        raise ValueError("command contains a NUL byte")

    steps: list[str] = []
    if cwd is not None:
        if not isinstance(cwd, str) or not cwd or "\x00" in cwd:
            raise ValueError("cwd must be a non-empty string")
        steps.append(f"cd -- {shlex.quote(cwd)}")
    if env:
        # The values go into the command line, where the Cube's `ps` shows them. SSH exec
        # carries one command string and nothing else: the protocol's env request (RFC 4254
        # section 6.4) is honored only for names sshd lists in AcceptEnv, which the SDK cannot
        # rely on, so there is no out-of-band channel to use. A sourced file over SFTP would
        # work around it, but it writes the values to the Cube's disk, where a killed client
        # leaves them behind. The exposure is documented instead (see the README), and
        # secrets belong in files or on stdin, which this SDK sends over the channel.
        assignments: list[str] = []
        for name, value in env.items():
            if not isinstance(name, str) or not _ENV_NAME.fullmatch(name):
                raise ValueError(f"invalid environment variable name: {name!r}")
            if not isinstance(value, str) or "\x00" in value:
                raise ValueError(f"the value of {name} must be a string without NUL bytes")
            assignments.append(f"{name}={shlex.quote(value)}")
        steps.append("export " + " ".join(assignments))
    if not steps:
        return text
    # eval keeps a string command's own `;`, `||` and `&&` from binding to the prefix.
    steps.append(text if is_list else f"eval {shlex.quote(text)}")
    return " && ".join(steps)


def load_private_key(private_key: str | bytes | paramiko.PKey, passphrase: str | None = None):
    """Return a paramiko key from an OpenSSH or PEM private key string, or pass a key through.

    Ed25519, ECDSA and RSA are supported. Errors never include key material.
    """
    if isinstance(private_key, paramiko.PKey):
        return private_key
    if isinstance(private_key, str):
        data = private_key.encode()
    elif isinstance(private_key, bytes | bytearray):
        data = bytes(private_key)
    else:
        raise TypeError("private_key must be a string, bytes or a paramiko.PKey")
    password = passphrase.encode() if passphrase else None
    try:
        try:
            loaded = serialization.load_ssh_private_key(data, password=password)
        except ValueError:
            loaded = serialization.load_pem_private_key(data, password=password)
    except TypeError:
        raise PrivateKeyError("The private key is encrypted: pass its passphrase") from None
    except Exception:
        raise PrivateKeyError(
            "Could not read the private key: wrong passphrase or not an OpenSSH or PEM key"
        ) from None
    if isinstance(loaded, rsa.RSAPrivateKey):
        key_class: Any = paramiko.RSAKey
    elif isinstance(loaded, ed25519.Ed25519PrivateKey):
        key_class = paramiko.Ed25519Key
    elif isinstance(loaded, ec.EllipticCurvePrivateKey):
        key_class = paramiko.ECDSAKey
    else:
        raise PrivateKeyError("Unsupported private key type: use Ed25519, ECDSA or RSA") from None
    try:
        return key_class.from_private_key(io.StringIO(data.decode()), password=passphrase)
    except Exception:
        raise PrivateKeyError("Could not read the private key") from None


def _parse_host_key(entry: HostKeyLike | str) -> tuple[str, paramiko.PKey]:
    if isinstance(entry, str):
        parts = entry.split()
        if len(parts) < 2:
            raise ValueError("host key line must be 'type base64'")
        key_type, blob = parts[0], parts[1]
    else:
        key_type, blob = entry.type, entry.key
    raw = base64.b64decode(blob, validate=True)
    return key_type, paramiko.PKey.from_type_string(key_type, raw)


def server_name(host: str, port: int) -> str:
    """The name paramiko looks host keys up under: ``host``, or ``[host]:port`` off port 22."""
    return host if port == 22 else f"[{host}]:{port}"


def load_host_keys(
    client: paramiko.SSHClient, host: str, port: int, host_keys: Sequence[HostKeyLike | str]
) -> int:
    """Pin the given host keys for ``host:port`` on ``client``; return how many were usable.

    Entries that do not parse are skipped. Raises ``HostKeyMismatchError`` when none are usable,
    so a client never connects with nothing to check against.
    """
    parsed: list[tuple[str, paramiko.PKey]] = []
    for entry in host_keys:
        try:
            parsed.append(_parse_host_key(entry))
        except Exception:
            continue
    if not parsed:
        raise HostKeyMismatchError(
            "No usable SSH host keys for this Cube, so the connection was not attempted. "
            "The API has none yet (the Cube may still be booting): retry shortly, "
            "or pass host_keys= yourself"
        )
    parsed.sort(key=lambda item: _TYPE_ORDER.get(item[0], 1))
    store = client.get_host_keys()
    name = server_name(host, port)
    for key_type, key in parsed:
        store.add(name, key_type, key)
    return len(parsed)


class _RejectUnknownHostKey(paramiko.RejectPolicy):
    """``RejectPolicy`` that reports the refusal as a ``HostKeyMismatchError``."""

    def missing_host_key(self, client: Any, hostname: str, key: paramiko.PKey) -> None:
        raise HostKeyMismatchError(
            f"The server at {hostname} presented a {key.get_name()} host key that is not one of "
            "this Cube's host keys. Refusing to connect"
        )


FileKind = Literal["file", "directory", "symlink", "other"]


@dataclass(frozen=True)
class FileInfo:
    """One file, directory or link on a Cube, as ``files.list`` and ``files.stat`` return it.

    ``kind`` is ``"file"``, ``"directory"``, ``"symlink"`` or ``"other"`` (a device, socket or
    pipe). ``modified_at`` is an ISO 8601 time in UTC with second precision, such as
    ``2023-11-14T22:13:20.000Z``. ``mode`` holds the permission bits as a number (``0o644`` is
    420) and ``permissions`` the same bits as four octal digits (``"0644"``).

    ``name`` is exactly what the Cube sent. A name can hold control characters, including terminal
    escape sequences: do not print it to a terminal as it is. ``krova.errors.safe_text(name)``
    writes them out. Error messages of this SDK already do.
    """

    name: str
    kind: FileKind
    size_bytes: int
    modified_at: str
    mode: int
    permissions: str


def _check_remote_path(path: str) -> None:
    if not isinstance(path, str) or path == "":
        raise ValueError("A remote path cannot be empty.")
    if "\x00" in path:
        raise ValueError("A remote path cannot contain a NUL byte.")


def _file_info(name: str, attr: paramiko.SFTPAttributes) -> FileInfo:
    mode = attr.st_mode or 0
    if stat.S_ISREG(mode):
        kind: FileKind = "file"
    elif stat.S_ISDIR(mode):
        kind = "directory"
    elif stat.S_ISLNK(mode):
        kind = "symlink"
    else:
        kind = "other"
    when = datetime.fromtimestamp(attr.st_mtime or 0, UTC)
    bits = mode & 0o7777
    return FileInfo(
        name=name,
        kind=kind,
        size_bytes=attr.st_size or 0,
        modified_at=when.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
        mode=bits,
        permissions=format(bits, "04o"),
    )


def _file_error(action: str, path: str, err: OSError) -> SshFileError:
    """An ``SshError`` that names the action and the path. Only the error number and, for an
    unknown failure, the server's own text go into it."""
    code = getattr(err, "errno", None)
    shown = safe_text(path)
    error: SshFileError
    if code == errno.ENOENT:
        error = SshFileNotFoundError(f"Cannot {action} {shown}: no such file or directory.")
        error.errno = errno.ENOENT
    elif code in (errno.EACCES, errno.EPERM):
        error = SshPermissionError(f"Cannot {action} {shown}: permission denied.")
        error.errno = code
    else:
        # The server's own text is Cube-derived: it must not carry terminal escapes.
        why = safe_text(getattr(err, "strerror", None) or str(err)).rstrip(".")
        error = SshFileError(f"Cannot {action} {shown}: {why}.")
        error.errno = code
    error.filename = path
    return error


class CubeFiles:
    """``shell.files``: read, write, list and remove files on the Cube over SFTP, and ``sync`` a
    local folder with one.

    Paths are sent to the SFTP server as written: no shell, no ``~`` expansion, and relative paths
    start in the login user's home directory. They are not a jail: the login user's permissions
    are the limit. A failed ``read``, ``list``, ``stat`` or ``remove`` raises an ``SshError``
    that names the path.
    """

    def __init__(self, shell: CubeShell) -> None:
        self._shell = shell

    def sync(
        self,
        local_dir: str | os.PathLike[str],
        remote_path: str,
        *,
        exclude: Sequence[str] | None = None,
        delete: bool = False,
        pull: Sequence[str] | None = None,
        max_delete: float = 200,
    ) -> SyncResult:
        """Copy a local folder to ``remote_path`` on the Cube, sending only what changed, or copy
        result files back.

        Push (the default) sends the files ``git ls-files`` lists (or a directory walk outside a
        git repository), minus ``.git``, ``node_modules`` and ``exclude``, and only those whose
        SHA-256 differs from the Cube's copy. ``remote_path`` is absolute or relative to the login
        directory, and is created if missing; ``~`` is not expanded.

        ``exclude`` takes glob patterns: a pattern without a slash matches a name at any depth
        (``*.log``), one with a slash is anchored to the folder (``build/out``), a trailing slash
        means directories only. At most 64 patterns, each at most 256 characters with at most 8
        ``**`` parts, and 4096 characters in all.

        ``delete=True`` also removes files on the Cube that are not in the local list (never under
        ``.git`` or ``node_modules``, never excluded or git-ignored ones). It refuses ``/``, the
        home directory and system folders as ``remote_path``, refuses when no local file would be
        sent, and refuses to remove more than ``max_delete`` files (200 by default; ``math.inf``
        turns the limit off), all before anything is sent. A delete cannot be undone.

        ``pull=[paths]`` switches to copying those files or folders (relative to ``remote_path``)
        from the Cube into ``local_dir``. It sends nothing, cannot be combined with ``delete``,
        never goes into ``.git``, ``node_modules``, ``.husky``, ``.vscode`` or ``.envrc`` (or a
        path segment with a colon, or their 8.3 short names), refuses any file the Cube lists that
        is not under a path you asked for, and never writes through a link in ``local_dir``. Each
        file lands through a temporary file and only replaces the local one when complete.

        Returns a ``SyncResult``. Raises ``SyncError`` for a refused target or path or a command on
        the Cube that failed.
        """
        from .sync import ShellSyncTransport, sync_directory

        return sync_directory(
            ShellSyncTransport(self._shell),
            local_dir,
            remote_path,
            exclude=exclude,
            delete=delete,
            pull=pull,
            max_delete=max_delete,
        )

    def write(self, path: str, data: str | bytes) -> None:
        """Create or replace a remote file. A ``str`` is written as UTF-8."""
        payload = data.encode() if isinstance(data, str) else bytes(data)
        self._shell._sftp().putfo(io.BytesIO(payload), path)

    def read(self, path: str, *, max_bytes: int | None = None) -> bytes:
        """Return the contents of a remote file, or with ``max_bytes`` the first ``max_bytes``
        bytes of it (fewer when the file is shorter). Use ``max_bytes`` for a file of unknown
        size. ``max_bytes`` must be a whole number of 1 or more."""
        _check_remote_path(path)
        if max_bytes is not None and (
            isinstance(max_bytes, bool) or not isinstance(max_bytes, int) or max_bytes < 1
        ):
            raise ValueError("max_bytes must be a positive whole number of bytes.")
        sftp = self._shell._sftp()
        try:
            if max_bytes is None:
                buffer = io.BytesIO()
                sftp.getfo(path, buffer)
                return buffer.getvalue()
            with sftp.open(path, "rb") as handle:
                return handle.read(max_bytes)
        except OSError as err:
            raise _file_error("read", path, err) from err

    def list(self, path: str, *, max_entries: int | None = None) -> list[FileInfo]:
        """The entries of the directory ``path``, sorted by name, without ``.`` and ``..``. A
        symlink is reported as a symlink, not as its target.

        With ``max_entries`` the directory is read a batch at a time and reading stops once that
        many entries are in hand, so a directory of millions of files costs a bounded amount of
        memory. The result is then the first ``max_entries`` entries the Cube returned (sorted
        among themselves), not the first by name: ask for one more than you show to learn whether
        there were more.
        """
        _check_remote_path(path)
        if max_entries is not None and (
            isinstance(max_entries, bool) or not isinstance(max_entries, int) or max_entries < 1
        ):
            raise ValueError("max_entries must be a positive whole number.")
        sftp = self._shell._sftp()
        try:
            if max_entries is None:
                entries = sftp.listdir_attr(path)
            else:
                entries = []
                batches = sftp.listdir_iter(path)
                try:
                    for entry in batches:
                        if entry.filename in (".", ".."):
                            continue
                        entries.append(entry)
                        if len(entries) >= max_entries:
                            break
                finally:
                    batches.close()
        except OSError as err:
            raise _file_error("list", path, err) from err
        found = [_file_info(e.filename, e) for e in entries if e.filename not in (".", "..")]
        return sorted(found, key=lambda info: info.name)

    def stat(self, path: str) -> FileInfo:
        """Size, kind, mode and modification time of ``path``. A symlink is followed: you get
        its target."""
        _check_remote_path(path)
        try:
            attr = self._shell._sftp().stat(path)
        except OSError as err:
            raise _file_error("stat", path, err) from err
        return _file_info(posixpath.basename(path.rstrip("/")) or path, attr)

    def remove(self, path: str) -> None:
        """Delete the file or symlink at ``path`` (for a symlink, the link and not its target).
        A directory is refused with an ``SshError`` and left alone: this never deletes a tree. To
        remove a directory, run a command."""
        _check_remote_path(path)
        sftp = self._shell._sftp()
        try:
            # lstat, so a symlink to a directory is a symlink here and only the link is removed.
            attr = sftp.lstat(path)
            if stat.S_ISDIR(attr.st_mode or 0):
                raise SshFileError(f"Cannot remove {path}: it is a directory.")
            sftp.remove(path)
        except SshFileError:
            raise
        except OSError as err:
            raise _file_error("remove", path, err) from err

    def upload(self, local_path: str | os.PathLike[str], remote_path: str) -> None:
        """Copy a local file to the Cube."""
        self._shell._sftp().put(os.fspath(local_path), remote_path)

    def download(self, remote_path: str, local_path: str | os.PathLike[str]) -> None:
        """Copy a file from the Cube to a local path."""
        self._shell._sftp().get(remote_path, os.fspath(local_path))


class CubeShell:
    """An open SSH connection to one Cube: ``run`` or ``spawn`` commands, start background
    ``processes`` and use ``files``.

    Get one from ``client.cubes.connect(...)`` or ``cube.connect(...)``. Use it as a context
    manager, or call ``close()``. It never stores your private key on disk or logs it.
    """

    def __init__(
        self,
        ssh: paramiko.SSHClient,
        *,
        host: str,
        port: int,
        user: str,
        keepalive: threading.Event | None = None,
    ) -> None:
        self._ssh = ssh
        self._keepalive_stop = keepalive
        self.host = host
        self.port = port
        self.user = user
        self.files = CubeFiles(self)
        # processes.py builds on this module, so it cannot be imported at the top of this one.
        from .processes import CubeProcesses

        self.processes = CubeProcesses(self)
        self._sftp_client: paramiko.SFTPClient | None = None
        self._sftp_lock = threading.Lock()

    def __repr__(self) -> str:
        return f"CubeShell(user={self.user!r}, host={self.host!r}, port={self.port})"

    def _sftp(self) -> paramiko.SFTPClient:
        with self._sftp_lock:
            if self._sftp_client is None:
                self._sftp_client = self._ssh.open_sftp()
            return self._sftp_client

    def run(
        self,
        command: str | Sequence[str],
        cwd: str | None = None,
        env: Mapping[str, str] | None = None,
        timeout: float | None = None,
        on_stdout: Callable[[str], None] | None = None,
        on_stderr: Callable[[str], None] | None = None,
        stdin: str | bytes | None = None,
        max_output_bytes: int | None = None,
    ) -> RunResult:
        """Run a command on the Cube and wait for it to finish.

        A ``str`` is run by the remote shell as written. A list is one command: each item is
        quoted as one argument. ``cwd`` and ``env`` are quoted for you; env names must match
        ``[A-Za-z_][A-Za-z0-9_]*``. A non-zero exit code is returned, not raised. After
        ``timeout`` seconds the command is cut off and ``RunTimeoutError`` is raised.

        ``stdin`` is sent to the command's standard input (a ``str`` as UTF-8), followed by
        end-of-file. A command that ends without reading it all is not an error. Without
        ``stdin`` the command sees end-of-file at once.

        ``on_stdout`` and ``on_stderr`` are called with each piece of output as it arrives, as
        ``str``; a character that arrives split across two pieces is held back until it is whole.
        They run on a reader thread, one per stream, so keep them short and thread-safe. The full
        output is still returned in the result. If a callback raises, the command is cut off and
        that exception is raised from ``run``.

        ``max_output_bytes`` caps stdout and stderr, each counted on its own: once one stream
        has carried more than that many bytes the command is stopped and ``OutputLimitError``
        is raised. Without it the output is kept in memory until the command ends, so a
        command that prints without end can exhaust this process's memory.

        ``env`` values travel in the remote command line, where the Cube's ``ps`` shows them:
        do not pass secrets as environment variables. Use a file or ``stdin`` for those.
        """
        if max_output_bytes is not None and (
            isinstance(max_output_bytes, bool)
            or not isinstance(max_output_bytes, int)
            or max_output_bytes < 1
        ):
            raise ValueError("max_output_bytes must be a positive whole number of bytes")
        remote = build_command(command, cwd=cwd, env=env)
        if stdin is not None and not isinstance(stdin, str | bytes | bytearray):
            raise TypeError("stdin must be a str or bytes")
        payload = None if stdin is None else (stdin.encode() if isinstance(stdin, str) else stdin)
        deadline = None if timeout is None else time.monotonic() + timeout
        chan = self._exec(remote, timeout)
        if payload is None:
            try:
                # Commands that read stdin see end-of-file instead of waiting for input.
                chan.shutdown_write()
            except (paramiko.SSHException, OSError):
                pass  # a fast command can finish, and close the channel, before this runs

        out: list[bytes] = []
        err: list[bytes] = []
        failures: list[BaseException] = []

        def fail(error: BaseException) -> None:
            failures.append(error)
            # Closing a channel the command still writes to can leave it running, so ask the
            # server to kill it first, as the Node SDK does. Best effort: not every server
            # honors the signal request.
            try:
                _send_signal(chan, "KILL")
            except Exception:
                pass
            chan.close()

        readers = [
            threading.Thread(
                target=_drain,
                args=(chan.recv, out, on_stdout, fail),
                kwargs={"limit": max_output_bytes, "stream": "stdout"},
                daemon=True,
            ),
            threading.Thread(
                target=_drain,
                args=(chan.recv_stderr, err, on_stderr, fail),
                kwargs={"limit": max_output_bytes, "stream": "stderr"},
                daemon=True,
            ),
        ]
        if payload is not None:
            # Sent from its own thread, after the readers started: a command that prints while it
            # reads would otherwise fill the channel window and stop reading its input.
            readers.append(threading.Thread(target=_feed, args=(chan, bytes(payload)), daemon=True))
        for reader in readers:
            reader.start()

        def remaining() -> float | None:
            return None if deadline is None else max(deadline - time.monotonic(), 0.0)

        finished = True
        for reader in readers:
            reader.join(remaining())
            if reader.is_alive():
                finished = False
                break
        if failures:
            chan.close()
            raise failures[0]
        if finished:
            finished = chan.status_event.wait(remaining())
        if not finished:
            chan.close()
            raise RunTimeoutError(
                f"The command did not finish within {timeout:g}s",
                timeout=float(timeout or 0),
                stdout=_decode(out),
                stderr=_decode(err),
            )
        exit_code = chan.recv_exit_status()
        # An exit status is never negative, so -1 with no exit-signal is a channel that was closed
        # under the command.
        lost = exit_code == -1 and getattr(chan, "krova_exit_signal", None) is None
        chan.close()
        return RunResult(
            stdout=_decode(out), stderr=_decode(err), exit_code=exit_code, connection_lost=lost
        )

    def _exec(self, remote: str, timeout: float | None = None) -> paramiko.Channel:
        """Open a session channel and start ``remote`` on it. Raises if the connection is closed."""
        transport = self._ssh.get_transport()
        if transport is None or not transport.is_active():
            raise ConnectionError("The SSH connection is closed")
        chan = transport.open_session(timeout=timeout)
        try:
            chan.exec_command(remote)
        except BaseException:
            chan.close()
            raise
        return chan

    def spawn(
        self,
        command: str | Sequence[str],
        cwd: str | None = None,
        env: Mapping[str, str] | None = None,
    ) -> SpawnedProcess:
        """Start a command and return at once with a handle to read its output as it arrives.

        ``command``, ``cwd`` and ``env`` are quoted exactly as in ``run``, and ``env`` values
        are likewise visible in the Cube's ``ps``. The handle has ``stdout`` and ``stderr``
        (iterators of ``str``), ``write(data)``, ``close_stdin()``, ``kill(signal)`` and
        ``wait()``. Unlike ``run``, stdin stays open until you call ``close_stdin()``, so a
        command that reads it waits for you.

        The process lives only as long as this SSH connection: close the connection and it is
        cut off. For something that must outlive the connection, use ``shell.processes``.
        """
        remote = build_command(command, cwd=cwd, env=env)
        return SpawnedProcess(self._exec(remote))

    def close(self) -> None:
        """Close the SFTP session and the SSH connection. Safe to call twice."""
        if self._keepalive_stop is not None:
            self._keepalive_stop.set()
        with self._sftp_lock:
            if self._sftp_client is not None:
                try:
                    self._sftp_client.close()
                finally:
                    self._sftp_client = None
        self._ssh.close()

    def __enter__(self) -> CubeShell:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()


def _feed(chan: paramiko.Channel, payload: bytes) -> None:
    """Send ``payload`` to the command's stdin, then end-of-file. A command that has already
    ended closed the channel, which is not an error here."""
    try:
        chan.sendall(payload)
        chan.shutdown_write()
    except Exception:
        pass


def _drain(
    read: Any,
    sink: list[bytes],
    on_text: Callable[[str], None] | None = None,
    on_error: Callable[[BaseException], None] | None = None,
    *,
    limit: int | None = None,
    stream: str = "stdout",
) -> None:
    """Read until end of stream into ``sink``; hand each piece to ``on_text`` as text if given.

    A callback that raises stops the reading and goes to ``on_error``. With ``limit``, reading
    stops once ``stream`` has carried more than that many bytes: the piece that passes the
    limit is dropped and an ``OutputLimitError`` goes to ``on_error``.
    """
    decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
    total = 0
    try:
        while True:
            try:
                data = read(_READ_CHUNK)
            except Exception:
                break
            if not data:
                break
            total += len(data)
            if limit is not None and total > limit:
                raise OutputLimitError(
                    f"The command wrote more than {limit} bytes to {stream}; it was stopped.",
                    limit=limit,
                    stream=stream,
                )
            sink.append(data)
            if on_text is not None:
                text = decoder.decode(data)
                if text:
                    on_text(text)
        if on_text is not None:
            tail = decoder.decode(b"", final=True)
            if tail:
                on_text(tail)
    except Exception as error:
        if on_error is None:
            raise
        on_error(error)


class OutputStream:
    """One output stream of a spawned process: iterate it for ``str`` pieces as they arrive.

    The iteration ends when the process closes the stream. Use either ``for piece in stream`` or
    ``stream.iter_bytes()``, not both: each piece is delivered once. Output you do not read waits
    in memory.
    """

    def __init__(self) -> None:
        self._queue: queue.Queue[bytes | None] = queue.Queue()
        self._decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        self._ended = False

    def _put(self, data: bytes | None) -> None:
        self._queue.put(data)

    def _next_bytes(self) -> bytes | None:
        if self._ended:
            return None
        data = self._queue.get()
        if data is None:
            self._ended = True
        return data

    def __iter__(self) -> OutputStream:
        return self

    def __next__(self) -> str:
        while True:
            data = self._next_bytes()
            if data is None:
                tail = self._decoder.decode(b"", final=True)
                if tail:
                    return tail
                raise StopIteration
            text = self._decoder.decode(data)
            if text:
                return text

    def iter_bytes(self) -> Iterator[bytes]:
        """The same output as raw ``bytes`` pieces, for output that is not UTF-8 text."""
        while True:
            data = self._next_bytes()
            if data is None:
                return
            yield data


def _pump(read: Any, stream: OutputStream) -> None:
    while True:
        try:
            data = read(_READ_CHUNK)
        except Exception:
            break
        if not data:
            break
        stream._put(data)
    stream._put(None)


def _capture_exit_signals(transport: paramiko.Transport) -> None:
    """Make channels on ``transport`` remember the signal that ended their command.

    Paramiko drops the SSH ``exit-signal`` request. This wraps the channel-request handler of
    this one transport so ``SpawnedProcess.wait`` can report the signal. If paramiko's internals
    differ from what is expected, nothing is wrapped and the signal stays ``None``.
    """
    table = getattr(transport, "_channel_handler_table", None)
    original = table.get(paramiko.common.MSG_CHANNEL_REQUEST) if isinstance(table, dict) else None
    if original is None:
        return

    def handler(chan: paramiko.Channel, message: paramiko.Message) -> None:
        try:
            # get_remainder does not move the read position, so ``original`` still sees it all.
            request = paramiko.Message(message.get_remainder())
            if request.get_text() == "exit-signal":
                request.get_boolean()
                chan.krova_exit_signal = request.get_text()  # type: ignore[attr-defined]
        except Exception:
            pass
        original(chan, message)

    transport._channel_handler_table = {  # type: ignore[attr-defined]
        **table,
        paramiko.common.MSG_CHANNEL_REQUEST: handler,
    }


def _send_signal(chan: paramiko.Channel, name: str) -> None:
    """Send the SSH ``signal`` request for ``name`` to the command on ``chan``.

    Best effort, as the server decides whether it supports it; nothing is sent to a channel
    that already ended. Raises if the channel has no transport to send through.
    """
    if chan.closed or chan.status_event.is_set():
        return
    message = paramiko.Message()
    message.add_byte(paramiko.common.cMSG_CHANNEL_REQUEST)
    message.add_int(chan.remote_chanid)
    message.add_string("signal")
    message.add_boolean(False)
    message.add_string(name)
    chan.transport._send_user_message(message)  # type: ignore[union-attr]


class SpawnedProcess:
    """A command started with ``shell.spawn``, still running on the Cube.

    ``stdout`` and ``stderr`` are ``OutputStream`` iterators. It lives as long as the SSH
    connection. Use it as a context manager, or call ``close()``, to release the channel.
    """

    def __init__(self, channel: paramiko.Channel) -> None:
        self._chan = channel
        self.stdout = OutputStream()
        self.stderr = OutputStream()
        self._readers = [
            threading.Thread(target=_pump, args=(channel.recv, self.stdout), daemon=True),
            threading.Thread(target=_pump, args=(channel.recv_stderr, self.stderr), daemon=True),
        ]
        for reader in self._readers:
            reader.start()
        self._result: ExitStatus | None = None

    def write(self, data: str | bytes) -> None:
        """Send data to the process's stdin. A ``str`` is sent as UTF-8."""
        self._chan.sendall(data.encode() if isinstance(data, str) else bytes(data))

    def close_stdin(self) -> None:
        """Send end-of-file on stdin, so a command that reads until EOF can finish."""
        try:
            self._chan.shutdown_write()
        except (paramiko.SSHException, OSError):
            pass  # the process may already have finished and closed the channel

    def kill(self, signal: str = "TERM") -> None:
        """Send a signal to the process, by name: ``"TERM"`` (the default), ``"KILL"``, ``"INT"``.

        Only the names the SSH protocol defines are accepted: ABRT, ALRM, FPE, HUP, ILL, INT, KILL,
        PIPE, QUIT, SEGV, TERM, USR1 and USR2, with or without the ``SIG`` prefix.

        This is the SSH ``signal`` request, which OpenSSH 7.9 and newer honors for a limited set
        of signals, and not for a session that runs a forced command. It reaches the
        shell that started the command, so a command the shell runs as a child may need
        ``"KILL"`` or ``shell.processes`` to stop for good. Nothing happens if the process has
        already ended.
        """
        _send_signal(self._chan, normalize_signal(signal, SSH_SIGNALS))

    def wait(self, timeout: float | None = None) -> ExitStatus:
        """Wait for the process to end and return its ``ExitStatus``.

        After ``timeout`` seconds raises ``RunTimeoutError``; the process keeps running and you
        can wait again. Output you have not read yet stays readable on ``stdout`` and ``stderr``.
        """
        if self._result is None:
            if not self._chan.status_event.wait(timeout):
                raise RunTimeoutError(
                    f"The process did not exit within {timeout:g}s", timeout=float(timeout or 0)
                )
            for reader in self._readers:
                reader.join(_DRAIN_GRACE)
            self._result = ExitStatus(
                exit_code=self._chan.recv_exit_status(),
                signal=getattr(self._chan, "krova_exit_signal", None),
            )
            self._chan.close()
        return self._result

    def close(self) -> None:
        """Close the channel. A process that is still running is cut off. Safe to call twice."""
        self._chan.close()

    def __enter__(self) -> SpawnedProcess:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()


def _decode(chunks: list[bytes]) -> str:
    return b"".join(chunks).decode("utf-8", errors="replace")


# As in the Node SDK (keepaliveIntervalMs): a keepalive every 10 seconds, and the connection is
# dropped after 3 in a row that got no answer.
DEFAULT_KEEPALIVE_INTERVAL = 10.0
_KEEPALIVE_MAX_MISSES = 3


def _keepalive_loop(
    transport: paramiko.Transport, interval: float, stop: threading.Event, max_misses: int
) -> None:
    """Ask the server every ``interval`` seconds whether it is still there, and close the
    transport after ``max_misses`` asks in a row went unanswered.

    Paramiko's own ``set_keepalive`` only sends and never listens, so a Cube that froze or a
    network that went away is not noticed until TCP gives up, which takes many minutes. Closing
    the transport ends every channel on it, which ends a ``run`` that has no timeout.
    """
    pending: threading.Thread | None = None
    misses = 0
    while not stop.wait(interval):
        if not transport.is_active():
            return
        if pending is not None and pending.is_alive():
            # The last ask has no answer yet: that is one more miss, and nothing new is sent, so
            # the one reply slot paramiko has per transport is never shared.
            misses += 1
            if misses >= max_misses:
                transport.close()
                return
            continue
        misses = 0
        pending = threading.Thread(
            target=_ask_server, args=(transport,), name="krova-ssh-keepalive-ask", daemon=True
        )
        pending.start()


def _ask_server(transport: paramiko.Transport) -> None:
    """Send a global request that wants a reply. Any reply, even a refusal, proves the server is
    there; paramiko returns when one comes or the transport closes."""
    try:
        transport.global_request("keepalive@openssh.com", wait=True)
    except Exception:
        pass


def _start_keepalive(transport: paramiko.Transport, interval: float) -> threading.Event:
    stop = threading.Event()
    threading.Thread(
        target=_keepalive_loop,
        args=(transport, interval, stop, _KEEPALIVE_MAX_MISSES),
        name="krova-ssh-keepalive",
        daemon=True,
    ).start()
    return stop


def open_shell(
    *,
    host: str,
    port: int,
    user: str,
    host_keys: Sequence[HostKeyLike | str],
    private_key: str | bytes | paramiko.PKey,
    passphrase: str | None = None,
    timeout: float = 30.0,
    keepalive_interval: float = DEFAULT_KEEPALIVE_INTERVAL,
) -> CubeShell:
    """Connect to ``host:port`` as ``user``, checking the server against ``host_keys``.

    Order matters: the keys are loaded and the private key is read before any socket opens, so
    a bad key or an empty host key list fails without touching the network.

    ``keepalive_interval`` is how often, in seconds, the connection asks the server whether it is
    still there (default 10; ``0`` turns it off). After 3 asks in a row with no answer the
    connection is dropped, so a Cube that froze or a network that went away ends a running
    command (``RunResult.connection_lost``) instead of hanging it.
    """
    if (
        isinstance(keepalive_interval, bool)
        or not isinstance(keepalive_interval, int | float)
        or not math.isfinite(keepalive_interval)
        or keepalive_interval < 0
    ):
        raise ValueError("keepalive_interval must be 0 or a positive number of seconds")
    client = paramiko.SSHClient()
    try:
        load_host_keys(client, host, port, host_keys)
        pkey = load_private_key(private_key, passphrase)
        client.set_missing_host_key_policy(_RejectUnknownHostKey())
        try:
            client.connect(
                host,
                port=port,
                username=user,
                pkey=pkey,
                allow_agent=False,
                look_for_keys=False,
                timeout=timeout,
                banner_timeout=timeout,
                auth_timeout=timeout,
            )
        except paramiko.BadHostKeyException:
            raise HostKeyMismatchError(
                f"The host key of {server_name(host, port)} does not match any of this Cube's "
                "host keys. Refusing to connect"
            ) from None
        transport = client.get_transport()
        keepalive = None
        if transport is not None:
            _capture_exit_signals(transport)
            if keepalive_interval > 0:
                keepalive = _start_keepalive(transport, float(keepalive_interval))
    except BaseException:
        client.close()
        raise
    return CubeShell(client, host=host, port=port, user=user, keepalive=keepalive)
