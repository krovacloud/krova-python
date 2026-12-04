"""Background processes on a Cube: they keep running when your SSH connection ends.

``shell.processes.start`` runs a command under ``setsid nohup`` on the Cube, in its own process
group, with its output in files under ``~/.krova/proc/<id>/`` (the directory is mode 0700):

- ``out`` and ``err``: what the command printed.
- ``pid``: the process id of the group leader.
- ``exit``: the exit code, written when the command ends.
- ``name``: the name you gave it, if any.

Everything goes over the connection you already have, with the same quoting as ``shell.run``:
every argument reaches the Cube's shell quoted, and an id must match ``[a-z0-9][a-z0-9-]{0,62}``
before anything is sent. Reading the files by byte offset is what lets a client that dropped pick
up where it stopped. The Cubes' own SSH is the only channel: no agent runs in the Cube.
"""

from __future__ import annotations

import base64
import re
import secrets
import time
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Literal, overload

from .errors import ProcessError, RunTimeoutError
from .shell import build_command, normalize_signal

if TYPE_CHECKING:
    from .shell import CubeShell

_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,62}")
_CONTROL = re.compile(r"[\x00-\x1f\x7f]")
_NAME_MAX = 200
# The most a single read returns, so one call never holds a whole large log in memory.
_PAGE = 1024 * 1024
_POLL = 0.25

# Shell helpers shared by the scripts below. ``info ID`` sets d (the directory), p (the pid) and s
# (R running, K gone without an exit code, E<code> exited) and fails if there is no such process.
_FUNCS = r"""
info() {
  d="$HOME/.krova/proc/$1"
  [ -s "$d/pid" ] || return 1
  p=$(cat "$d/pid")
  if [ -f "$d/exit" ]; then
    s="E$(cat "$d/exit")"
  elif [ -z "$p" ] || kill -0 "$p" 2>/dev/null; then
    s=R
  else
    s=K
  fi
}
show() {
  name=
  [ -f "$d/name" ] && name=$(cat "$d/name")
  printf '%s\t%s\t%s\t%s\t%s\n' "$1" "$p" "$s" "$(stat -c %Y "$d/pid")" "$name"
}
"""

# The process itself: runs the command as a child, survives a signal sent to its group so it can
# record the exit code, and writes ``exit`` last, by rename, so a reader never sees half of it.
_WRAPPER = r"""
echo $$ > "$1/pid"
sh -c "$2" > "$1/out" 2> "$1/err" < /dev/null &
c=$!
trap : TERM INT
while :; do
  wait "$c"
  s=$?
  kill -0 "$c" 2>/dev/null || break
done
echo "$s" > "$1/exit.tmp" && mv "$1/exit.tmp" "$1/exit"
"""

# Arguments: id, command, name, wrapper. Prints the pid once the wrapper has written it.
_START = r"""
umask 077
d="$HOME/.krova/proc/$1"
mkdir -p "$d" || exit 5
: > "$d/out"
: > "$d/err"
[ -n "$3" ] && printf '%s\n' "$3" > "$d/name"
setsid nohup sh -c "$4" krova-proc "$d" "$2" >/dev/null 2>&1 </dev/null &
i=0
while [ ! -s "$d/pid" ] && [ "$i" -lt 100 ]; do
  sleep 0.05
  i=$((i + 1))
done
[ -s "$d/pid" ] || exit 6
cat "$d/pid"
"""

_LIST = (
    _FUNCS
    + r"""
for d in "$HOME/.krova/proc"/*/; do
  id=${d%/}
  id=${id##*/}
  info "$id" && show "$id"
done
exit 0
"""
)

_GET = _FUNCS + r'info "$1" || exit 3; show "$1"'

# Arguments: id, stream, offset, page size. First line is the state, read before the data so a
# state other than R means the data that follows is complete; then the data as base64.
_LOGS = (
    _FUNCS
    + r"""
info "$1" || exit 3
printf '%s\n' "$s"
tail -c +"$(( $3 + 1 ))" "$d/$2" | head -c "$4" | base64
"""
)

_KILL = (
    _FUNCS
    + r"""
info "$1" || exit 3
[ "$s" = R ] || exit 0
kill -s "$2" -- "-$p"
"""
)

_REMOVE = (
    _FUNCS
    + r"""
info "$1" || exit 3
[ "$s" = R ] && exit 4
rm -rf -- "$d"
"""
)


@dataclass(frozen=True)
class StartedProcess:
    """What ``processes.start`` returns: the id to use in every other call, and the pid of the
    process group leader on the Cube."""

    id: str
    pid: int


@dataclass(frozen=True)
class ProcessInfo:
    """A background process.

    ``running`` is false once it has ended. ``exit_code`` is its exit code then; it is ``None``
    while it runs, and also when it was killed with ``KILL`` (or lost) before it could write one.
    ``started_at`` is in UTC.
    """

    id: str
    name: str | None
    pid: int
    running: bool
    exit_code: int | None
    started_at: datetime


@dataclass(frozen=True)
class LogChunk:
    """Log output and where it ends. ``offset`` is the byte offset after ``data``: pass it as
    ``offset=`` to carry on from here."""

    data: bytes
    offset: int

    @property
    def text(self) -> str:
        """``data`` as UTF-8 text; bytes that are not valid UTF-8 become U+FFFD."""
        return self.data.decode("utf-8", errors="replace")


def check_id(process_id: str) -> str:
    """Return ``process_id`` if it is one the SDK could have generated; raise ``ValueError``."""
    if not isinstance(process_id, str) or not _ID.fullmatch(process_id):
        raise ValueError(f"invalid process id: {process_id!r}")
    return process_id


def _check_name(name: str | None) -> str:
    if name is None:
        return ""
    if not isinstance(name, str) or not name or len(name) > _NAME_MAX or _CONTROL.search(name):
        raise ValueError(
            f"invalid process name: use 1 to {_NAME_MAX} characters and no control characters"
        )
    return name


def _check_offset(offset: int) -> int:
    if not isinstance(offset, int) or isinstance(offset, bool) or offset < 0:
        raise ValueError("offset must be a whole number of bytes, 0 or more")
    return offset


def _parse_info(line: str) -> ProcessInfo:
    process_id, pid, state, epoch, name = line.split("\t", 4)
    exit_code = None
    if state.startswith("E"):
        try:
            exit_code = int(state[1:])
        except ValueError:
            exit_code = None
    return ProcessInfo(
        id=process_id,
        name=name or None,
        pid=int(pid),
        running=state == "R",
        exit_code=exit_code,
        started_at=datetime.fromtimestamp(int(epoch), UTC),
    )


class CubeProcesses:
    """``shell.processes``: start commands that outlive the connection, and manage them."""

    def __init__(self, shell: CubeShell) -> None:
        self._shell = shell

    def _sh(self, script: str, *args: str):
        return self._shell.run(["sh", "-c", script, "krova", *args])

    def _no_such(self, process_id: str) -> ProcessError:
        return ProcessError(f"There is no process {process_id} on this Cube", process_id=process_id)

    def start(
        self,
        command: str | Sequence[str],
        *,
        name: str | None = None,
        cwd: str | None = None,
        env: Mapping[str, str] | None = None,
    ) -> StartedProcess:
        """Start a command in the background and return its id and pid.

        ``command``, ``cwd`` and ``env`` are quoted exactly as in ``shell.run``; ``cwd`` is
        relative to the login directory. The command gets no stdin, and its output goes to the
        ``out`` and ``err`` files, read with ``logs``. It runs in its own session and keeps going
        when the SSH connection ends. ``name`` is a label for ``list`` (1 to 200 characters, no
        control characters). A background process ignores ``INT``; stop it with ``kill``.
        """
        remote = build_command(command, cwd=cwd, env=env)
        label = _check_name(name)
        process_id = "p" + secrets.token_hex(6)
        result = self._sh(_START, process_id, remote, label, _WRAPPER)
        if result.exit_code != 0:
            detail = result.stderr.strip()
            reason = {
                5: "the ~/.krova/proc directory could not be created",
                6: "the process did not report its pid; setsid and nohup must be installed",
            }.get(result.exit_code, f"the start script exited with {result.exit_code}")
            raise ProcessError(
                f"Could not start the process: {reason}" + (f" ({detail})" if detail else ""),
                process_id=process_id,
            )
        try:
            return StartedProcess(id=process_id, pid=int(result.stdout.strip()))
        except ValueError:
            raise ProcessError(
                "Could not start the process: no pid came back", process_id=process_id
            ) from None

    def list(self) -> list[ProcessInfo]:
        """Every background process on the Cube that is still in ``~/.krova/proc``, oldest
        first, running or not."""
        result = self._sh(_LIST)
        if result.exit_code != 0:
            raise ProcessError(f"Could not list processes: {result.stderr.strip()}")
        found = [_parse_info(line) for line in result.stdout.splitlines() if "\t" in line]
        return sorted(found, key=lambda info: (info.started_at, info.id))

    def get(self, process_id: str) -> ProcessInfo:
        """One background process: whether it is running and its exit code."""
        check_id(process_id)
        result = self._sh(_GET, process_id)
        if result.exit_code == 3:
            raise self._no_such(process_id)
        if result.exit_code != 0:
            raise ProcessError(
                f"Could not read process {process_id}: {result.stderr.strip()}",
                process_id=process_id,
            )
        return _parse_info(result.stdout.strip("\n"))

    def wait(self, process_id: str, timeout: float | None = None) -> ProcessInfo:
        """Wait until the process ends and return it, with its ``exit_code``.

        After ``timeout`` seconds raises ``RunTimeoutError``; the process keeps running.
        """
        check_id(process_id)
        deadline = None if timeout is None else time.monotonic() + timeout
        while True:
            info = self.get(process_id)
            if not info.running:
                return info
            pause = _POLL
            if deadline is not None:
                left = deadline - time.monotonic()
                if left <= 0:
                    raise RunTimeoutError(
                        f"Process {process_id} did not exit within {timeout:g}s",
                        timeout=float(timeout or 0),
                    )
                pause = min(_POLL, left)
            time.sleep(pause)

    @overload
    def logs(
        self,
        process_id: str,
        *,
        stream: Literal["out", "err"] = "out",
        offset: int = 0,
        follow: Literal[False] = False,
    ) -> LogChunk: ...

    @overload
    def logs(
        self,
        process_id: str,
        *,
        stream: Literal["out", "err"] = "out",
        offset: int = 0,
        follow: Literal[True],
    ) -> Iterator[LogChunk]: ...

    def logs(
        self,
        process_id: str,
        *,
        stream: Literal["out", "err"] = "out",
        offset: int = 0,
        follow: bool = False,
    ) -> LogChunk | Iterator[LogChunk]:
        """Read ``stream`` (``"out"`` or ``"err"``) from a byte ``offset``.

        Without ``follow`` it returns everything from ``offset`` to the end as one ``LogChunk``.
        Keep its ``offset`` and pass it next time to read only what is new, even from a new
        connection. With ``follow=True`` it returns an iterator of ``LogChunk`` that yields as
        output appears and stops once the process has ended and the output is read; stop iterating
        and you can resume from the last chunk's ``offset``. Following polls the Cube about four
        times a second.
        """
        check_id(process_id)
        if stream not in ("out", "err"):
            raise ValueError("stream must be 'out' or 'err'")
        _check_offset(offset)
        if follow:
            return self._follow(process_id, stream, offset)
        pieces: list[bytes] = []
        while True:
            _, data = self._read(process_id, stream, offset)
            pieces.append(data)
            offset += len(data)
            if len(data) < _PAGE:
                return LogChunk(data=b"".join(pieces), offset=offset)

    def _read(self, process_id: str, stream: str, offset: int) -> tuple[str, bytes]:
        result = self._sh(_LOGS, process_id, stream, str(offset), str(_PAGE))
        if result.exit_code == 3:
            raise self._no_such(process_id)
        if result.exit_code != 0:
            raise ProcessError(
                f"Could not read the logs of process {process_id}: {result.stderr.strip()}",
                process_id=process_id,
            )
        state, _, encoded = result.stdout.partition("\n")
        return state, base64.b64decode(encoded)

    def _follow(self, process_id: str, stream: str, offset: int) -> Iterator[LogChunk]:
        while True:
            state, data = self._read(process_id, stream, offset)
            if data:
                offset += len(data)
                yield LogChunk(data=data, offset=offset)
                continue
            if state != "R":
                return
            time.sleep(_POLL)

    def kill(self, process_id: str, signal: str = "TERM") -> None:
        """Send a signal, by name (``"TERM"`` by default, ``"KILL"``, ``"HUP"``), to the process
        and everything it started: the whole process group. Does nothing if it has ended.

        After ``TERM`` the exit code is 143. ``KILL`` leaves no exit code (``exit_code`` is
        ``None``).
        """
        check_id(process_id)
        name = normalize_signal(signal)
        result = self._sh(_KILL, process_id, name)
        if result.exit_code == 3:
            raise self._no_such(process_id)
        if result.exit_code != 0:
            raise ProcessError(
                f"Could not signal process {process_id}: {result.stderr.strip()}",
                process_id=process_id,
            )

    def remove(self, process_id: str) -> None:
        """Delete the process's directory and logs. Refused while it is running."""
        check_id(process_id)
        result = self._sh(_REMOVE, process_id)
        if result.exit_code == 3:
            raise self._no_such(process_id)
        if result.exit_code == 4:
            raise ProcessError(
                f"Process {process_id} is still running: kill it or wait for it first",
                process_id=process_id,
            )
        if result.exit_code != 0:
            raise ProcessError(
                f"Could not remove process {process_id}: {result.stderr.strip()}",
                process_id=process_id,
            )
