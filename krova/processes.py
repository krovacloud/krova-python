"""Background processes on a Cube: they keep running when your SSH connection ends.

``shell.processes.start`` runs a command under ``setsid nohup`` on the Cube, in its own process
group, with its output in files under ``~/.krova/proc/<id>/`` (the directory is mode 0700):

- ``out`` and ``err``: what the command printed.
- ``pid``: the process id of the group leader.
- ``exit``: the exit code, written when the command ends.
- ``name``: the name you gave it, if any.

Everything goes over the connection you already have, with the same quoting as ``shell.run``:
every argument reaches the Cube's shell quoted, and an id must be ``p`` and 12 hex digits, as the
SDK makes them, before anything is sent. A saved pid is checked against ``/proc`` before it counts
as running, and ``~/.krova``, ``~/.krova/proc`` and the process directory are never followed if
they are symlinks. Reading the files by byte offset is what lets a client that dropped pick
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

# The ids the SDK makes: p and 12 hex digits. Nothing else is ever put in a path or a command.
_ID = re.compile(r"p[0-9a-f]{12}")
_CONTROL = re.compile(r"[\x00-\x1f\x7f]")
_NAME_MAX = 200
# The most a single read returns, so one call never holds a whole large log in memory.
_PAGE = 1024 * 1024
_POLL = 0.25
# How many 50 ms checks ``start`` makes for the pid file before it gives up (5 seconds).
_START_POLLS = 100

# Shell helpers shared by the scripts below. ``info ID`` sets d (the directory), p (the pid) and s
# (R running, K gone without an exit code, E<code> exited) and fails if there is no such process,
# or if ~/.krova, ~/.krova/proc or the process directory is a symlink.
#
# A saved pid is not trusted on its own: after a Cube restart the number can belong to some other
# process. It counts as running only if it is all digits, above 1, and /proc/<pid>/cmdline holds
# this process's own directory, which the wrapper below is started with as an argument.
#
# A directory with no pid file yet is a process that is still starting if it is under 60 seconds
# old: it reads as running with no pid, and it cannot be removed. Older than that it never
# started, and reads as ended.
_FUNCS = r"""
info() {
  d="$HOME/.krova/proc/$1"
  if [ -L "$HOME/.krova" ] || [ -L "$HOME/.krova/proc" ] || [ -L "$d" ]; then return 1; fi
  [ -d "$d" ] || return 1
  p=
  s=K
  if [ ! -s "$d/pid" ]; then
    t=$(stat -c %Y "$d")
    if [ $(( $(date +%s) - t )) -lt 60 ]; then s=R; fi
    return 0
  fi
  p=$(cat "$d/pid")
  if [ -f "$d/exit" ]; then
    s="E$(cat "$d/exit")"
  else
    case "$p" in
      "" | *[!0-9]*) ;;
      *)
        if [ "${#p}" -le 9 ] && [ "$p" -gt 1 ]; then
          c=$(tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null)
          case "$c" in *" $d "*) s=R ;; esac
        fi
        ;;
    esac
  fi
}
show() {
  name=
  [ -f "$d/name" ] && name=$(cat "$d/name")
  ts=$(stat -c %Y "$d/pid" 2>/dev/null || stat -c %Y "$d")
  printf '%s\t%s\t%s\t%s\t%s\n' "$1" "$p" "$s" "$ts" "$name"
}
"""

# The process itself: runs the command as a child, survives a signal sent to its group so it can
# record the exit code, and writes ``exit`` last, by rename, so a reader never sees half of it.
# The trap comes before the pid file, so a TERM sent the moment the pid is readable is survived.
# Under nohup and as a background job it ignores HUP, INT and QUIT, and so does its command.
_WRAPPER = r"""
trap : TERM INT
echo $$ > "$1/pid"
sh -c "$2" > "$1/out" 2> "$1/err" < /dev/null &
c=$!
while :; do
  wait "$c"
  s=$?
  kill -0 "$c" 2>/dev/null || break
done
echo "$s" > "$1/exit.tmp" && mv "$1/exit.tmp" "$1/exit"
"""

# Arguments: id, command, name, wrapper, polls. Prints the pid once the wrapper has written it.
# The umask is tightened only inside subshells, for the parent directories, so the command
# itself runs under the umask the login gave it. The process directory is made with mode 700,
# which is what keeps its files private. Exit codes: 5 a directory could not be made, 6 no pid
# appeared (the directory is removed), 7 a symlink is in the way.
_START = r"""
if [ -L "$HOME/.krova" ]; then exit 7; fi
(umask 077; mkdir -p "$HOME/.krova") || exit 5
if [ -L "$HOME/.krova/proc" ]; then exit 7; fi
(umask 077; mkdir -p "$HOME/.krova/proc") || exit 5
d="$HOME/.krova/proc/$1"
mkdir -m 700 "$d" || exit 5
: > "$d/out"
: > "$d/err"
[ -n "$3" ] && printf '%s\n' "$3" > "$d/name"
setsid nohup sh -c "$4" krova-proc "$d" "$2" >/dev/null 2>&1 </dev/null &
j=$!
i=0
while [ ! -s "$d/pid" ]; do
  if [ "$i" -ge "$5" ]; then
    kill "$j" 2>/dev/null
    rm -rf -- "$d"
    exit 6
  fi
  sleep 0.05
  i=$((i + 1))
done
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
[ -n "$p" ] || exit 8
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
    ``started_at`` is in UTC. ``pid`` is ``None`` while the process is still starting (its
    directory is under 60 seconds old and has no pid file yet): it then reads as running and
    cannot be removed. A directory that stays without a pid for longer reads as ended.
    """

    id: str
    name: str | None
    pid: int | None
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


def complete_utf8_length(data: bytes) -> int:
    """How many leading bytes of ``data`` end on a UTF-8 character boundary.

    Only a valid start of a character that the data cuts off is held back (the last one to three
    bytes); bytes that are not UTF-8 at all count as complete.
    """
    length = len(data)
    for back in range(1, min(4, length) + 1):
        byte = data[length - back]
        if byte & 0xC0 == 0x80:  # a continuation byte: its first byte is further back
            continue
        if 0xC2 <= byte <= 0xDF:
            needed = 2
        elif 0xE0 <= byte <= 0xEF:
            needed = 3
        elif 0xF0 <= byte <= 0xF4:
            needed = 4
        else:
            needed = 1
        return length - back if needed > back else length
    return length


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
        pid=int(pid) if pid.isascii() and pid.isdigit() else None,
        running=state == "R",
        exit_code=exit_code,
        started_at=datetime.fromtimestamp(int(epoch), UTC),
    )


class CubeProcesses:
    """``shell.processes``: start commands that outlive the connection, and manage them."""

    def __init__(self, shell: CubeShell) -> None:
        self._shell = shell

    def _sh(self, script: str, *args: str, timeout: float | None = None):
        return self._shell.run(["sh", "-c", script, "krova", *args], timeout=timeout)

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
        control characters). The command ignores ``HUP``, ``INT`` and ``QUIT`` (it runs under
        ``nohup`` as a background job); stop it with ``kill``. It runs under the umask the login
        gave it. Raises ``ProcessError`` if it did not start; the process directory is removed.
        """
        remote = build_command(command, cwd=cwd, env=env)
        label = _check_name(name)
        process_id = "p" + secrets.token_hex(6)
        result = self._sh(_START, process_id, remote, label, _WRAPPER, str(_START_POLLS))
        if result.exit_code != 0:
            detail = result.stderr.strip()
            reason = {
                5: "the ~/.krova/proc directory could not be created",
                6: "the process did not report its pid; setsid and nohup must be installed",
                7: "~/.krova or ~/.krova/proc is a symlink, which the SDK will not follow",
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
        return self._get(process_id)

    def _get(self, process_id: str, timeout: float | None = None) -> ProcessInfo:
        result = self._sh(_GET, process_id, timeout=timeout)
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

        def timed_out() -> RunTimeoutError:
            return RunTimeoutError(
                f"Process {process_id} did not exit within {timeout:g}s",
                timeout=float(timeout or 0),
            )

        while True:
            left = None if deadline is None else deadline - time.monotonic()
            if left is not None and left <= 0:
                raise timed_out()
            try:
                info = self._get(process_id, timeout=left)
            except RunTimeoutError:  # the poll itself ran out of the time left
                raise timed_out() from None
            if not info.running:
                return info
            pause = _POLL
            if deadline is not None:
                pause = min(_POLL, max(deadline - time.monotonic(), 0))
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

        While the process runs, a UTF-8 character that is cut off at the end of the output is held
        back: the chunk stops before it and ``offset`` points at its first byte, so ``text`` never
        splits a character and the next read starts with the whole one. Once the process has ended
        everything is returned, even a truncated last character.
        """
        check_id(process_id)
        if stream not in ("out", "err"):
            raise ValueError("stream must be 'out' or 'err'")
        _check_offset(offset)
        if follow:
            return self._follow(process_id, stream, offset)
        pieces: list[bytes] = []
        while True:
            state, data = self._read(process_id, stream, offset)
            pieces.append(data)
            offset += len(data)
            if len(data) < _PAGE:
                break
        whole = b"".join(pieces)
        if state == "R":
            keep = complete_utf8_length(whole)
            offset -= len(whole) - keep
            whole = whole[:keep]
        return LogChunk(data=whole, offset=offset)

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
        held = b""  # the start of a character whose end has not been written yet
        while True:
            state, data = self._read(process_id, stream, offset)
            if data:
                offset += len(data)
                buffered = held + data
                keep = complete_utf8_length(buffered) if state == "R" else len(buffered)
                held = buffered[keep:]
                if keep:
                    yield LogChunk(data=buffered[:keep], offset=offset - len(held))
                continue
            if state != "R":
                if held:
                    yield LogChunk(data=held, offset=offset)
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
        if result.exit_code == 8:
            raise ProcessError(
                f"Process {process_id} has no pid yet (it is still starting): try again shortly",
                process_id=process_id,
            )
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
