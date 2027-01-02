"""Background processes on a Cube: they keep running when your SSH connection ends.

``shell.processes.start`` runs a command under ``setsid nohup`` on the Cube, in its own process
group, with its output in files under ``~/.krova/proc/<id>/`` (the directory is mode 0700):

- ``out`` and ``err``: what the command printed.
- ``pid``: the process id of the group leader.
- ``exit``: the exit code, written when the command ends.
- ``name``: the name you gave it, if any.
- ``signal``: the last signal ``kill`` was asked to send, the one requested and not proof that it
  ended the process. It is written before the signal is sent and removed if the send fails.
- ``hook``, ``hook.url`` and ``hook.log``: the exit webhook's secret, URL and attempt log, when
  ``start`` was given ``on_exit`` (mode 600). The sender also makes ``hook.body`` and ``hook.msg``
  while it sends. When it is done, delivered or not, it deletes ``hook``, ``hook.url`` and those
  two; ``hook.log`` stays.

Everything goes over the connection you already have, with the same quoting as ``shell.run``:
every argument reaches the Cube's shell quoted, and an id must be ``p`` and 12 hex digits, as the
SDK makes them, before anything is sent. A saved pid is checked against ``/proc`` before it counts
as running, and ``~/.krova``, ``~/.krova/proc`` and the process directory are never followed if
they are symlinks. Reading the files by byte offset is what lets a client that dropped pick
up where it stopped. The Cubes' own SSH is the only channel: no agent runs in the Cube.
"""

from __future__ import annotations

import base64
import math
import re
import secrets
import time
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, Literal, overload
from urllib.parse import quote

from ._hook_script import COMMAND_PRELUDE, HOOK_SENDER
from .errors import PortWaitTimeout, ProcessError, RunTimeoutError
from .shell import RunResult, build_command, normalize_signal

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
# Seconds the exit webhook waits after a failed attempt (3 attempts in all, so the third number
# is never used; it is kept so every SDK shares the one list).
_HOOK_BACKOFF = "1 5 25"
# A webhook with no 2xx and no give-up in hook.log counts as still being delivered for this long
# after the exit (3 attempts of 10 s plus 6 s of waiting is about 40 s); after it, assume the
# sender died, so a lost delivery cannot make ``remove`` refuse for ever.
_HOOK_PENDING_SECONDS = 120
_URL_MAX = 2048
_SECRET_MAX = 4096
_STDERR_TAIL = 4096
# The one signal that ends the wrapper itself (it traps every other one ``kill`` takes), with the
# exit code a shell reports for it: 128 plus the Linux signal number. ``kill`` writes that exit
# code, and sends the exit webhook, for the wrapper that can no longer do so.
_LETHAL_EXIT = {"KILL": 137}
# The signals ``kill`` records for the exit webhook, which the wrapper keeps only if the command
# really ended with that signal's exit code.
_RECORDED = frozenset(
    {"TERM", "KILL", "ABRT", "ALRM", "FPE", "ILL", "PIPE", "SEGV", "USR1", "USR2"}
)
_LOOPBACK_HOSTS = ("localhost", "127.0.0.1")
_WILDCARD_ADDRESSES = ("00000000", "00000000000000000000000000000000")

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
  hook=-
  if [ -f "$d/hook.log" ]; then
    tries=$(grep '^attempt=' "$d/hook.log")
    attempts=0
    last=
    if [ -n "$tries" ]; then
      attempts=$(printf '%s\n' "$tries" | grep -c '^attempt=')
      last=$(printf '%s\n' "$tries" | tail -n 1)
    fi
    status=-
    if [ -n "$last" ]; then status=${last#*status=}; status=${status%% *}; fi
    delivered=0
    case "$status" in 2??) delivered=1 ;; esac
    hook="$attempts:$status:$delivered"
  fi
  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$1" "$p" "$s" "$ts" "$hook" "$name"
}
"""

# ``hook`` is "-" for a process with no exit webhook, else "<attempts>:<status or ->:<0 or 1>",
# read from hook.log, where the sender writes one ``attempt=<n> tool=<tool> status=<code or ->
# at=<epoch>`` line per try and ``gave_up at=<epoch>`` after the last failed one. The attempt
# lines are read once and the count and the last status both come from that read: the sender keeps
# appending while this runs, and two reads of the log can pair the count of one moment with the
# status of the next.

# The process itself: runs the command as a child, survives a signal sent to its group so it can
# record the exit code, and writes ``exit`` last, by rename, so a reader never sees half of it.
# The trap comes before the pid file, so a TERM sent the moment the pid is readable is survived.
# It covers every signal ``kill`` accepts that would otherwise end the wrapper, so only KILL can:
# the command alone decides what to do with the others (a handled USR1 leaves it running). Under
# nohup and as a background job it ignores HUP, INT and QUIT, and so does its command.
# A ``signal`` file that ``kill`` wrote is kept only if the exit code is the one that signal
# gives (128 plus its number); a command that handled the signal and ended another way loses it.
#
# The command runs as ``sh -c "<prelude>\n<command>"``: the prelude (COMMAND_PRELUDE, shared with
# the Node SDK) keeps that shell alive when the group is sent a signal the program may handle, so
# the program is what decides whether the process ends, and the exit code is the program's.
_WRAPPER = (
    r"""
trap : TERM INT USR1 USR2 ALRM PIPE ABRT FPE ILL SEGV
echo $$ > "$1/pid"
pre='"""
    + COMMAND_PRELUDE
    + r"""'
sh -c "$pre
$2" > "$1/out" 2> "$1/err" < /dev/null &
c=$!
while :; do
  wait "$c"
  s=$?
  kill -0 "$c" 2>/dev/null || break
done
echo "$s" > "$1/exit.tmp" && mv "$1/exit.tmp" "$1/exit"
if [ -f "$1/signal" ]; then
  case "$(cat "$1/signal")" in
    TERM) n=143 ;; KILL) n=137 ;; ABRT) n=134 ;; ALRM) n=142 ;; FPE) n=136 ;;
    ILL) n=132 ;; PIPE) n=141 ;; SEGV) n=139 ;; USR1) n=138 ;; USR2) n=140 ;;
    *) n= ;;
  esac
  [ "$n" = "$s" ] || rm -f "$1/signal"
fi
[ -f "$1/hook.log" ] && sh -c "$3" krova-hook "$1" "$4"
"""
)

# Arguments: id, command, name, wrapper, polls, hook mode, hook sender, hook backoff. Prints the
# pid once the wrapper has written it. Hook mode 0 is no webhook, 1 a URL, 2 a URL and a secret;
# the URL (one line) and then the secret (the rest, raw) come in on stdin, so neither is ever in
# a command line, and are written to hook.url and hook (mode 600), with an empty hook.log.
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
if [ "$6" != 0 ]; then
  IFS= read -r hookurl
  (
    umask 077
    printf '%s\n' "$hookurl" > "$d/hook.url"
    : > "$d/hook.log"
    if [ "$6" = 2 ]; then cat > "$d/hook"; fi
  )
fi
setsid nohup sh -c "$4" krova-proc "$d" "$2" "$7" "$8" >/dev/null 2>&1 </dev/null &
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

# Arguments: id, signal, exit code, record, hook sender, hook backoff. ``record`` 1 puts the
# signal's name in the ``signal`` file for the exit webhook. It goes in just before the signal is
# sent, so the wrapper cannot finish and send the webhook without it, and comes out again if the
# signal could not be sent (so only a signal that was delivered is ever recorded). KILL ends the
# wrapper too and leaves nobody to write ``exit`` or send the webhook, so when the exit code is
# given (KILL only) this script writes ``exit`` and starts the sender. If ``exit`` shows up some
# other way but the wrapper is gone and hook.log is still empty, nobody sent the webhook, so it
# starts the sender then.
_KILL = (
    _FUNCS
    + r"""
info "$1" || exit 3
[ "$s" = R ] || exit 0
[ -n "$p" ] || exit 8
alive() {
  c=$(tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null)
  case "$c" in *" $d "*) return 0 ;; esac
  return 1
}
send() {
  if [ -f "$d/hook.log" ]; then
    setsid nohup sh -c "$1" krova-hook "$d" "$2" >/dev/null 2>&1 </dev/null &
  fi
}
if [ "$4" = 1 ]; then ( umask 077; printf '%s\n' "$2" > "$d/signal" ); fi
# The group, in the form each shell accepts: busybox ash takes -pid and chokes on --, dash is the
# reverse (and sends nothing when it refuses), then the wrapper alone. If none is sent the process
# is gone, so there is nothing to record.
if ! {
  kill -s "$2" "-$p" 2>/dev/null ||
    kill -s "$2" -- "-$p" 2>/dev/null ||
    kill -s "$2" "$p" 2>/dev/null
}; then
  [ "$4" = 1 ] && rm -f "$d/signal"
  exit 0
fi
[ -n "$3" ] || exit 0
i=0
while [ "$i" -lt 40 ]; do
  if [ -f "$d/exit" ]; then
    if [ ! -s "$d/hook.log" ] && ! alive; then send "$5" "$6"; fi
    exit 0
  fi
  if ! alive; then
    echo "$3" > "$d/exit.tmp" && mv "$d/exit.tmp" "$d/exit"
    send "$5" "$6"
    exit 0
  fi
  sleep 0.05 2>/dev/null || sleep 1
  i=$((i + 1))
done
"""
)

# Arguments: port, polls (of 250 ms), id or "", the address words that count as listening. One
# script polls /proc/net/tcp and tcp6 for a LISTEN entry (state 0A) on the port, so a wait is a
# single round trip. With an id it also stops as soon as that process is no longer running.
# Exit 0 listening, 1 timed out, 3 the process ended (prints its state), 4 no such process.
_PORTWAIT = (
    _FUNCS
    + r"""
hexport=$(printf '%04X' "$1")
i=0
while :; do
  for f in /proc/net/tcp /proc/net/tcp6; do
    [ -r "$f" ] || continue
    while read -r sl local rem st rest; do
      [ "$st" = 0A ] || continue
      [ "${local##*:}" = "$hexport" ] || continue
      addr=${local%:*}
      for a in $4; do [ "$addr" = "$a" ] && exit 0; done
    done < "$f"
  done
  if [ -n "$3" ]; then
    info "$3" || exit 4
    if [ "$s" != R ]; then printf '%s\n' "$s"; exit 3; fi
  fi
  [ "$i" -ge "$2" ] && exit 1
  sleep 0.25 || sleep 1
  i=$((i + 1))
done
"""
)

_ERR_TAIL = (
    _FUNCS
    + r"""
info "$1" || exit 3
tail -c "$2" "$d/err" | base64
"""
)

_REMOVE = (
    _FUNCS
    + r"""
info "$1" || exit 3
[ "$s" = R ] && exit 4
if [ -f "$d/hook.log" ] && ! grep -q -e '^gave_up' -e 'status=2[0-9][0-9]' "$d/hook.log"; then
  t=$(stat -c %Y "$d/exit" 2>/dev/null)
  if [ -n "$t" ] && [ $(( $(date +%s) - t )) -lt "$2" ]; then exit 9; fi
fi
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
    hook: HookState | None = None


@dataclass(frozen=True)
class HookState:
    """Where a process's exit webhook stands, read from its ``hook.log``.

    ``delivered`` is true once an attempt got a 2xx answer. ``status`` is the HTTP status of the
    last attempt, or ``None`` if there was none or it got no answer. ``attempts`` counts the
    tries so far, at most 3. ``ProcessInfo.hook`` is ``None`` for a process started without
    ``on_exit``.
    """

    delivered: bool
    status: int | None
    attempts: int


@dataclass(frozen=True)
class ExitHook:
    """``start(on_exit=...)``: where to send the webhook when the process exits, and how to sign it.

    ``url`` must be ``https://``; ``http://`` is accepted only for ``localhost`` and
    ``127.0.0.1``. With a ``secret`` the request carries Krova's own signature scheme over the
    timestamp and raw body, so ``@krova/webhook`` verifies it. The ``X-Krova-Event`` and
    ``X-Krova-Delivery`` headers are informational and not covered by the signature: verify the
    raw body and read ``type`` and ``processId`` from the signed JSON body. The secret is kept out
    of ``repr``.
    """

    url: str
    secret: str | None = field(default=None, repr=False)


@dataclass(frozen=True)
class PortWait:
    """``start(wait_for_port=...)``: wait until something listens on ``port`` inside the Cube.

    ``host`` is ``"127.0.0.1"`` (also ``"localhost"``) or another IPv4 address; a listener on all
    addresses always counts. ``timeout`` is in seconds.
    """

    port: int
    host: str = "127.0.0.1"
    timeout: float = 60.0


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


def _ipv4_number(part: str) -> int | None:
    """One part of a URL's IPv4 host (decimal, 0x hex or leading-zero octal), or None."""
    if part == "":
        return None
    base = 10
    if part[:2] in ("0x", "0X"):
        part, base = part[2:], 16
        if part == "":
            return 0
    elif len(part) > 1 and part[0] == "0":
        part, base = part[1:], 8
    digits = {10: "0123456789", 8: "01234567", 16: "0123456789abcdefABCDEF"}[base]
    if not all(c in digits for c in part):
        return None
    return int(part, base)


def _canonical_host(host: str) -> str:
    """A URL host the way ``new URL`` writes it: lowercase, and an IPv4 address spelled in any of
    the short, hex, octal or single-number forms becomes four decimal parts. Raises ``ValueError``
    for a host that ends in a number but is not an IPv4 address, as a URL parser does."""
    host = host.lower()
    labels = host.split(".")
    if len(labels) > 1 and labels[-1] == "":
        labels = labels[:-1]
    last = labels[-1]
    if not (last.isascii() and last.isdigit()) and not re.fullmatch(r"0x[0-9a-f]*", last):
        return host
    numbers = [_ipv4_number(p) for p in labels]
    if len(labels) > 4 or any(n is None for n in numbers):
        raise ValueError("invalid on_exit url: the host is not a valid IPv4 address")
    values = [n for n in numbers if n is not None]
    if any(n > 255 for n in values[:-1]) or values[-1] >= 256 ** (5 - len(values)):
        raise ValueError("invalid on_exit url: the host is not a valid IPv4 address")
    total = values[-1] + sum(n * 256 ** (3 - i) for i, n in enumerate(values[:-1]))
    return ".".join(str(total >> shift & 255) for shift in (24, 16, 8, 0))


def _normalize_hook_url(url: str) -> tuple[str, str, str]:
    """Check a hook URL and write it the way Node's ``new URL(url).href`` does.

    Returns ``(scheme, host, url)``. Any ``@`` in the authority is refused (credentials would show
    in ``ps`` through curl, and ``example.com@evil.example`` reads as one host and goes to another).
    The authority ends at the first ``/``, ``?``, ``#`` or backslash. Stricter than Node: a host
    with a percent escape or non-ASCII characters is refused rather than decoded.
    """
    match = re.match(r"([A-Za-z][A-Za-z0-9+.-]*)://", url)
    if match is None:
        raise ValueError("invalid on_exit url: it must start with https://")
    scheme = match.group(1).lower()
    if scheme not in ("http", "https"):
        raise ValueError("invalid on_exit url: it must be https (http only for localhost)")
    rest = url[match.end() :]
    end = re.search(r"[/?#\\]", rest)
    authority = rest[: end.start()] if end else rest
    tail = rest[end.start() :] if end else ""
    if "@" in authority:
        # curl would put user:pass in its command line, where ps shows it to every user.
        raise ValueError("invalid on_exit url: it must not contain credentials (user:pass@)")
    host, _, port = authority.partition(":")
    if host.startswith("[") or not host:
        # Node's parser rewrites an IPv6 literal in its own short form; not worth copying here.
        raise ValueError("invalid on_exit url: it needs a host name or IPv4 address")
    if re.search(r"[^\x21-\x7e]|[%<>\[\]^|]", host) or not host.isascii():
        raise ValueError("invalid on_exit url: the host has characters a host cannot have")
    if port and not (port.isascii() and port.isdigit() and int(port) <= 65535):
        raise ValueError("invalid on_exit url: the port must be 0 to 65535")
    host = _canonical_host(host)
    default = "80" if scheme == "http" else "443"
    port_text = "" if port == "" or str(int(port)) == default else f":{int(port)}"
    cut = re.search(r"[?#]", tail)
    path = tail[: cut.start()] if cut else tail
    after = tail[cut.start() :] if cut else ""
    path = path.replace("\\", "/") or "/"
    escaped = quote(path + after, safe="".join(chr(c) for c in range(0x21, 0x7F)))
    return scheme, host, f"{scheme}://{host}{port_text}{escaped}"


def _check_hook(value: ExitHook | Mapping[str, Any]) -> ExitHook:
    """An ``ExitHook`` from itself or from a ``{"url": ..., "secret": ...}`` mapping."""
    if isinstance(value, Mapping):
        unknown = set(value) - {"url", "secret"}
        if unknown or "url" not in value:
            raise ValueError("on_exit takes a url and an optional secret")
        value = ExitHook(url=value["url"], secret=value.get("secret"))
    if not isinstance(value, ExitHook):
        raise TypeError("on_exit must be an ExitHook or a mapping with url and secret")
    url = value.url
    if not isinstance(url, str) or not url or len(url) > _URL_MAX:
        raise ValueError(f"invalid on_exit url: use 1 to {_URL_MAX} characters")
    if re.search(r"[\x00-\x20\x7f]", url):
        raise ValueError("invalid on_exit url: it must not contain spaces or control characters")
    scheme, host, url = _normalize_hook_url(url)
    if scheme != "https" and not (scheme == "http" and host in _LOOPBACK_HOSTS):
        raise ValueError("invalid on_exit url: it must be https (http only for localhost)")
    value = ExitHook(url=url, secret=value.secret)
    secret = value.secret
    if secret is not None and (
        not isinstance(secret, str)
        or not secret
        or "\x00" in secret
        or len(secret.encode()) > _SECRET_MAX
    ):
        raise ValueError(
            f"invalid on_exit secret: use 1 to {_SECRET_MAX} bytes of text without NUL bytes"
        )
    return value


def _check_port(port: int) -> int:
    if not isinstance(port, int) or isinstance(port, bool) or not 1 <= port <= 65535:
        raise ValueError("port must be a whole number from 1 to 65535")
    return port


def _check_timeout(timeout: float) -> float:
    if (
        not isinstance(timeout, int | float)
        or isinstance(timeout, bool)
        or not math.isfinite(timeout)
        or timeout <= 0
    ):
        raise ValueError("timeout must be a number of seconds above 0")
    return float(timeout)


def _address_words(host: str) -> str:
    """The addresses /proc/net/tcp may show for a listener that answers on ``host``."""
    if host == "localhost":
        host = "127.0.0.1"
    octets = host.split(".") if isinstance(host, str) else []
    # Each octet is 0, or 1 to 255 with no leading zero: the same pattern Node uses.
    if len(octets) != 4 or not all(re.fullmatch(r"0|[1-9][0-9]{0,2}", o) for o in octets):
        raise ValueError("host must be an IPv4 address such as 127.0.0.1, or localhost")
    if any(int(o) > 255 for o in octets):
        raise ValueError("host must be an IPv4 address such as 127.0.0.1, or localhost")
    little_endian = "".join(f"{int(o):02X}" for o in reversed(octets))
    words = [*_WILDCARD_ADDRESSES, little_endian, "0000000000000000FFFF0000" + little_endian]
    if host == "127.0.0.1":
        words.append("00000000000000000000000001000000")  # ::1
    return " ".join(words)


def _check_port_wait(value: PortWait | Mapping[str, Any] | int) -> PortWait:
    """A ``PortWait`` from itself, a ``{"port": ..., "host": ..., "timeout": ...}`` mapping or a
    bare port number."""
    if isinstance(value, Mapping):
        unknown = set(value) - {"port", "host", "timeout"}
        if unknown or "port" not in value:
            raise ValueError("wait_for_port takes a port, and optionally a host and a timeout")
        value = PortWait(**value)
    elif not isinstance(value, PortWait):
        value = PortWait(port=value)  # type: ignore[arg-type]
    _check_port(value.port)
    _address_words(value.host)
    _check_timeout(value.timeout)
    return value


def _parse_hook(text: str) -> HookState | None:
    if text == "-":
        return None
    attempts, status, delivered = text.split(":")
    return HookState(
        delivered=delivered == "1",
        status=int(status) if status.isdigit() else None,
        attempts=int(attempts),
    )


def _parse_info(line: str) -> ProcessInfo:
    process_id, pid, state, epoch, hook, name = line.split("\t", 5)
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
        hook=_parse_hook(hook),
    )


class CubeProcesses:
    """``shell.processes``: start commands that outlive the connection, and manage them."""

    def __init__(self, shell: CubeShell) -> None:
        self._shell = shell

    def _sh(self, script: str, *args: str, timeout: float | None = None):
        return self._shell.run(["sh", "-c", script, "krova", *args], timeout=timeout)

    def _sh_stdin(self, script: str, *args: str, stdin: bytes, timeout: float = 60.0) -> RunResult:
        """Run a script with ``stdin`` as its input. Used for what must not be in a command line."""
        with self._shell.spawn(["sh", "-c", script, "krova", *args]) as proc:
            proc.write(stdin)
            proc.close_stdin()
            out = "".join(proc.stdout)
            err = "".join(proc.stderr)
            status = proc.wait(timeout=timeout)
        return RunResult(stdout=out, stderr=err, exit_code=status.exit_code)

    def _no_such(self, process_id: str) -> ProcessError:
        return ProcessError(f"There is no process {process_id} on this Cube", process_id=process_id)

    def start(
        self,
        command: str | Sequence[str],
        *,
        name: str | None = None,
        cwd: str | None = None,
        env: Mapping[str, str] | None = None,
        on_exit: ExitHook | Mapping[str, Any] | None = None,
        wait_for_port: PortWait | Mapping[str, Any] | int | None = None,
    ) -> StartedProcess:
        """Start a command in the background and return its id and pid.

        ``command``, ``cwd`` and ``env`` are quoted exactly as in ``shell.run``, and ``env``
        values are visible in the Cube's ``ps``; pass secrets as files, not environment
        variables. ``cwd`` is relative to the login directory. The command gets no stdin, and
        its output goes to the ``out`` and ``err`` files, read with ``logs``. It runs in its own
        session and keeps going when the SSH connection ends. ``name`` is a label for ``list``
        (1 to 200 characters, no control characters). The command ignores ``HUP``, ``INT`` and
        ``QUIT`` (it runs under ``nohup`` as a background job); stop it with ``kill``. It runs
        under the umask the login gave it. Raises ``ProcessError`` if it did not start; the
        process directory is removed.

        ``on_exit=ExitHook(url, secret=None)`` (or a ``{"url": ..., "secret": ...}`` mapping) makes
        the Cube send one HTTPS POST to ``url`` when the process exits, with the JSON body
        ``{"type": "process.exited", "processId", "name", "exitCode", "signal", "startedAt",
        "exitedAt", "cubeHostname"}``, after ``exit`` is written. A ``kill`` still sends it, with
        the signal. With a ``secret`` the request is signed the way Krova's own webhooks are
        (``X-Krova-Signature: t=<unix seconds>,v1=<hex HMAC-SHA256 of "<t>." + body>``), so the
        ``@krova/webhook`` verifier accepts it. It also sends ``X-Krova-Event: process.exited``
        and ``X-Krova-Delivery: <process id>`` headers, which are informational: the signature
        covers only the timestamp and raw body, so verify the body with ``verify_webhook`` and
        read ``type`` and ``processId`` from the signed JSON. The secret goes over stdin into a
        mode 600 file and is never in a command line. The Cube sends with ``curl``, else ``wget``,
        else ``python3``, never follows a redirect, tries 3 times (1 s, then 5 s apart, 10 s each)
        and logs every try to ``hook.log``; read the outcome from ``get(id).hook``. ``https://``
        only, or ``http://`` for ``localhost`` and ``127.0.0.1``.

        ``wait_for_port=PortWait(port, host="127.0.0.1", timeout=60.0)`` (or a mapping, or just
        the port number) returns only once something listens on that port inside the Cube. If the
        timeout passes, or the process ends first, it raises ``PortWaitTimeout`` carrying the
        process id; a process that merely took too long is left running for you to ``kill``, and
        one that ended also reports its exit code and the last 4 KB of its stderr.
        """
        remote = build_command(command, cwd=cwd, env=env)
        label = _check_name(name)
        hook = None if on_exit is None else _check_hook(on_exit)
        port_wait = None if wait_for_port is None else _check_port_wait(wait_for_port)
        process_id = "p" + secrets.token_hex(6)
        args = (process_id, remote, label, _WRAPPER, str(_START_POLLS))
        if hook is None:
            result = self._sh(_START, *args, "0", HOOK_SENDER, _HOOK_BACKOFF)
        else:
            mode = "1" if hook.secret is None else "2"
            stdin = hook.url.encode() + b"\n" + (hook.secret or "").encode()
            result = self._sh_stdin(_START, *args, mode, HOOK_SENDER, _HOOK_BACKOFF, stdin=stdin)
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
            started = StartedProcess(id=process_id, pid=int(result.stdout.strip()))
        except ValueError:
            raise ProcessError(
                "Could not start the process: no pid came back", process_id=process_id
            ) from None
        if port_wait is not None:
            self._wait_port(port_wait.port, port_wait.host, port_wait.timeout, process_id)
        return started

    def wait_for_port(
        self, port: int, *, host: str = "127.0.0.1", timeout: float = 60.0
    ) -> None:
        """Wait until something listens on ``port`` inside the Cube, for a process started
        elsewhere (``start(wait_for_port=...)`` does this for one it starts).

        It reads ``/proc/net/tcp`` and ``tcp6`` for a LISTEN entry every 250 ms in one script on
        the Cube, so the wait is a single round trip. ``host`` is ``"127.0.0.1"`` (also
        ``"localhost"``) or another IPv4 address; a listener bound to all addresses always counts,
        and one bound to a different address does not. Raises ``PortWaitTimeout`` after
        ``timeout`` seconds; ``ValueError`` for a bad port, host or timeout, before anything is
        sent.
        """
        _check_port(port)
        _address_words(host)
        _check_timeout(timeout)
        self._wait_port(port, host, float(timeout), None)

    def _wait_port(self, port: int, host: str, timeout: float, process_id: str | None) -> None:
        polls = max(1, math.ceil(timeout / 0.25))
        try:
            result = self._sh(
                _PORTWAIT,
                str(port),
                str(polls),
                process_id or "",
                _address_words(host),
                timeout=timeout + 30,
            )
        except RunTimeoutError:  # the SSH command itself ran out of time: the wait did, too
            raise PortWaitTimeout(
                f"Nothing listened on port {port} within {timeout:g}s",
                port=port,
                timeout=timeout,
                process_id=process_id,
            ) from None
        if result.exit_code == 0:
            return
        if result.exit_code == 3:
            state = result.stdout.strip()
            exit_code = int(state[1:]) if state.startswith("E") and state[1:].isdigit() else None
            stderr = self._stderr_tail(process_id) if process_id else ""
            raise PortWaitTimeout(
                f"Process {process_id} ended before anything listened on port {port}"
                + (f" (exit code {exit_code})" if exit_code is not None else ""),
                port=port,
                timeout=timeout,
                process_id=process_id,
                exited=True,
                exit_code=exit_code,
                stderr=stderr,
            )
        if result.exit_code == 1:
            raise PortWaitTimeout(
                f"Nothing listened on port {port} within {timeout:g}s",
                port=port,
                timeout=timeout,
                process_id=process_id,
            )
        if result.exit_code == 4 and process_id:
            raise self._no_such(process_id)
        raise ProcessError(
            f"Could not wait for port {port}: {result.stderr.strip()}", process_id=process_id
        )

    def _stderr_tail(self, process_id: str) -> str:
        """The last 4 KB of the process's stderr, never cut inside a character."""
        result = self._sh(_ERR_TAIL, process_id, str(_STDERR_TAIL))
        if result.exit_code != 0:
            return ""
        data = base64.b64decode(result.stdout)
        start = 0
        while start < min(3, len(data)) and data[start] & 0xC0 == 0x80:
            start += 1  # the cut fell inside a character: drop its tail bytes
        return data[start:].decode("utf-8", errors="replace")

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

        The wrapper that records the exit ignores ``TERM``, ``INT``, ``USR1``, ``USR2``,
        ``ALRM``, ``PIPE``, ``ABRT``, ``FPE``, ``ILL`` and ``SEGV`` itself, so only the process
        ends: its exit code is 128 plus the signal number (143 after ``TERM``), the wrapper writes
        it and sends the exit webhook, and the webhook names the signal. A process that handles
        the signal keeps running and nothing is claimed. Only ``KILL`` ends the wrapper too, so
        this call writes 137 and sends the webhook itself. The signal the webhook names is the one
        requested, not proof that it ended the process (a command may handle ``USR1`` and exit
        later by itself, in which case the wrapper drops the name because the exit code differs).
        """
        check_id(process_id)
        name = normalize_signal(signal)
        result = self._sh(
            _KILL,
            process_id,
            name,
            str(_LETHAL_EXIT.get(name, "")),
            "1" if name in _RECORDED else "0",
            HOOK_SENDER,
            _HOOK_BACKOFF,
        )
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
        """Delete the process's directory and logs.

        Refused with ``ProcessError`` while the process is running, and also while its exit
        webhook is still being delivered: it has exited, a webhook was asked for, and ``hook.log``
        shows neither a 2xx nor a give-up yet. A webhook whose sender died (the exit is older than
        two minutes) no longer blocks it.
        """
        check_id(process_id)
        result = self._sh(_REMOVE, process_id, str(_HOOK_PENDING_SECONDS))
        if result.exit_code == 3:
            raise self._no_such(process_id)
        if result.exit_code == 4:
            raise ProcessError(
                f"Process {process_id} is still running: kill it or wait for it first",
                process_id=process_id,
            )
        if result.exit_code == 9:
            raise ProcessError(
                f"Process {process_id} is still delivering its exit webhook: "
                "try again once hook.delivered is true or the attempts are used up",
                process_id=process_id,
            )
        if result.exit_code != 0:
            raise ProcessError(
                f"Could not remove process {process_id}: {result.stderr.strip()}",
                process_id=process_id,
            )
