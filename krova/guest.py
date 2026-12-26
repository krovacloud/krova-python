"""The exec and files API of one Cube: ``client.guest(cube_id)``.

Krova Cloud issues a short-lived token for the Cube (with your API key), and the calls then go over
HTTPS to the Cube's host with that token. No SSH key is involved. It is a separate surface from
``client.cubes.connect(...)``: nothing switches between the two by itself. It works only where the
API is enabled for the Cube and the API key was created with permission to run commands and access
files; otherwise every call raises and SSH still works.
"""

from __future__ import annotations

import base64
import codecs
import json
import queue
import re
import secrets
import threading
import time
from collections.abc import Callable, Generator, Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Literal
from urllib.parse import quote

import httpx

from .errors import KrovaError, error_from_response
from .shell import FileInfo

# A token is replaced this long after it was issued; it lasts 300 seconds. The host cuts a file
# transfer when its token ends, so a transfer starts on a young one.
TOKEN_REUSE_SECONDS = 270.0
TRANSFER_REUSE_SECONDS = 60.0
# The host's limit for a command when none is given.
DEFAULT_TIMEOUT_SECONDS = 60.0
# Tries in a row that may bring nothing, with a longer wait before each, before a read gives up.
MAX_DEAD_STREAMS = 4
RETRY_WAIT_SECONDS = 0.5
# After a call that changes something, these do not say whether the Cube did it.
_MAY_HAVE_RUN = ("guest_unreachable", "outcome_unknown", "guest_exec_unavailable")
# The POST calls that change nothing on the Cube.
_READS = ("/files/stat", "/files/list", "/files/read")
# A stream carries a ping every 15 seconds.
READ_TIMEOUT_SECONDS = 60.0
MAX_LINE_BYTES = 1024 * 1024
MAX_WRITE_BYTES = 100 * 1024 * 1024
_PROCESS_ID = re.compile(r"p[0-9a-f]{12}")
_USE_SSH = "SSH still works: use client.cubes.connect(...)."

_now = time.monotonic


class GuestUnavailableError(KrovaError):
    """The exec and files API is not enabled for this Cube, or cannot be reached. SSH still
    works."""

    def __init__(self, status: int | None = None) -> None:
        super().__init__(
            f"The exec and files API is not enabled or not available for this Cube. {_USE_SSH}",
            status=status,
            code="exec_unavailable",
        )


class GuestUnknownOutcomeError(KrovaError):
    """A command was sent and its status could not be read. It may still be running, have
    succeeded or failed, or never have started: check it with ``processes.get(process_id)``.
    ``__cause__`` says why."""

    def __init__(self, process_id: str, stdout: str = "", stderr: str = "") -> None:
        super().__init__(
            f"The outcome of process {process_id} is unknown: it may have run. Check it before you "
            "run it again.",
            code="outcome_unknown",
        )
        self.process_id = process_id
        self.stdout = stdout
        self.stderr = stderr


class GuestRunTimeoutError(KrovaError):
    """The command ran past its ``timeout`` and the host stopped it."""

    def __init__(self, timeout: float, process_id: str, stdout: str, stderr: str) -> None:
        super().__init__(f"The command ran past {timeout} s and was stopped.", code="timeout")
        self.timeout = timeout
        self.process_id = process_id
        self.stdout = stdout
        self.stderr = stderr


@dataclass(frozen=True)
class GuestRunResult:
    """``exit_code`` is -1 when a signal ended the command, and ``signal`` then names it without
    the ``SIG`` prefix. ``truncated`` is true when ``keep_output_bytes`` cut a stream."""

    id: str
    stdout: str
    stderr: str
    exit_code: int
    signal: str | None = None
    truncated: bool = False


@dataclass(frozen=True)
class GuestProcess:
    id: str
    pid: int | None
    name: str
    state: Literal["starting", "running", "done", "gone"]
    exit_code: int | None
    started_at: str


@dataclass(frozen=True)
class GuestOutputChunk:
    data: bytes
    offset: int
    """Where this chunk starts in the stream."""


def _unreachable(cause: Exception) -> KrovaError:
    error = KrovaError(
        f"The connection to the Cube's host failed. {_USE_SSH}", code="guest_unreachable"
    )
    error.__cause__ = cause
    return error


def _passing(error: KrovaError) -> bool:
    """A failure after which the same process may still be read."""
    if error.code in ("guest_unreachable", "api_unreachable", "invalid_token"):
        return True
    return error.status is not None and (error.status == 429 or error.status >= 500)


def _answer(response: httpx.Response) -> Any:
    """The JSON of an answer. An answer cut short is a failed connection."""
    try:
        return response.json()
    except ValueError as err:
        raise _unreachable(err) from err


def _check_id(process_id: str) -> str:
    if not _PROCESS_ID.fullmatch(process_id):
        raise ValueError("A process id is p and 12 hex digits.")
    return process_id


def _command_body(
    command: str | Sequence[str],
    cwd: str | None,
    env: Mapping[str, str] | None,
    stdin: str | bytes | None,
    timeout: float | None,
    process_id: str | None,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "id": f"p{secrets.token_hex(6)}" if process_id is None else _check_id(process_id),
        "command": command if isinstance(command, str) else list(command),
    }
    if cwd is not None:
        body["cwd"] = cwd
    if env is not None:
        body["env"] = dict(env)
    if stdin is not None:
        data = stdin.encode() if isinstance(stdin, str) else stdin
        body["stdin"] = base64.b64encode(data).decode("ascii")
    if timeout is not None:
        body["timeoutMs"] = int(timeout * 1000)
    return body


def _frames(response: httpx.Response) -> Iterator[dict[str, Any]]:
    buffered = b""
    try:
        for chunk in response.iter_bytes():
            buffered += chunk
            *lines, buffered = buffered.split(b"\n")
            for line in lines:
                yield json.loads(line)
            if len(buffered) > MAX_LINE_BYTES:
                raise ValueError("A stream line is too long.")
    except (httpx.HTTPError, ValueError) as err:
        raise _unreachable(err) from err
    finally:
        response.close()


class _Capture:
    """Collects one stream of a command."""

    def __init__(self, callback: Callable[[str], None] | None, keep: int | None) -> None:
        self._callback = callback
        self._keep = keep
        self._kept = bytearray()
        self._decoder = codecs.getincrementaldecoder("utf-8")("replace")
        self.received = 0
        self.truncated = False

    def push(self, data: bytes) -> None:
        self.received += len(data)
        room = len(data) if self._keep is None else max(0, self._keep - len(self._kept))
        self._kept += data[:room]
        self.truncated = self.truncated or len(data) > room
        if self._callback is not None:
            text = self._decoder.decode(data)
            if text:
                self._callback(text)

    def text(self) -> str:
        return self._kept.decode("utf-8", errors="replace")


class GuestProcesses:
    """``guest.processes``: commands that keep running after the call, and after a disconnect."""

    def __init__(self, guest: CubeGuest) -> None:
        self._guest = guest

    def start(
        self,
        command: str | Sequence[str],
        *,
        cwd: str | None = None,
        env: Mapping[str, str] | None = None,
        stdin: str | bytes | None = None,
        timeout: float | None = None,
        name: str | None = None,
        id: str | None = None,
    ) -> GuestProcess:
        """Start a command and return its record. It has no time limit unless ``timeout``
        (seconds) is given."""
        body = _command_body(command, cwd, env, stdin, timeout, id)
        if name is not None:
            body["name"] = name
        try:
            started = _answer(self._guest._send("POST", "/processes", json=body))
        except KrovaError as err:
            # The process may have started: the id we sent tells.
            ours = id is None and err.code == "process_exists"
            if not ours and err.code not in _MAY_HAVE_RUN:
                raise
            try:
                return self.get(body["id"])
            except KrovaError as check:
                # The host answered that the daemon did not, and there is no such process: its own
                # refusal.
                if err.code == "guest_exec_unavailable" and check.code == "not_found":
                    raise err from None
                raise GuestUnknownOutcomeError(body["id"]) from err
        return GuestProcess(started["id"], started.get("pid"), name or "", "running", None, "")

    def list(self) -> list[GuestProcess]:
        found = _answer(self._guest._send("GET", "/processes"))["processes"]
        return [_process(item) for item in found]

    def get(self, process_id: str) -> GuestProcess:
        return _process(_answer(self._guest._send("GET", f"/processes/{_check_id(process_id)}")))

    def output(
        self,
        process_id: str,
        *,
        stream: Literal["stdout", "stderr"] = "stdout",
        offset: int = 0,
        follow: bool = False,
    ) -> Iterator[GuestOutputChunk]:
        """The output of a process from ``offset``, one stream at a time. With ``follow`` it
        keeps reading until the process ends."""
        return self._guest._follow(_check_id(process_id), stream, offset, follow)

    def signal(self, process_id: str, signal: str = "TERM") -> bool:
        """Send TERM, KILL, INT or HUP. False when the process had already ended."""
        path = f"/processes/{_check_id(process_id)}/signal"
        response = self._guest._send("POST", path, json={"signal": signal})
        return bool(_answer(response)["sent"])

    def remove(self, process_id: str) -> None:
        """Delete the record and output of a process that has ended."""
        self._guest._send("DELETE", f"/processes/{_check_id(process_id)}")


def _process(item: dict[str, Any]) -> GuestProcess:
    return GuestProcess(
        item["id"],
        item.get("pid"),
        item.get("name", ""),
        item.get("state", "gone"),
        item.get("exitCode"),
        item.get("startedAt", ""),
    )


def _info(item: dict[str, Any]) -> FileInfo:
    return FileInfo(
        name=item["name"],
        kind=item["kind"],
        size_bytes=item["sizeBytes"],
        modified_at=item["modifiedAt"],
        mode=item["mode"],
        permissions=item["permissions"],
    )


class GuestFiles:
    """``guest.files``. Paths are literal; relative ones start in the login user's home."""

    def __init__(self, guest: CubeGuest) -> None:
        self._guest = guest

    def stat(self, path: str) -> FileInfo:
        return _info(_answer(self._guest._send("POST", "/files/stat", json={"path": path})))

    def list(self, path: str, *, max_entries: int | None = None) -> list[FileInfo]:
        """The entries of a directory, sorted by name, at most 10000."""
        body: dict[str, Any] = {"path": path}
        if max_entries is not None:
            body["maxEntries"] = max_entries
        answer = _answer(self._guest._send("POST", "/files/list", json=body))
        if answer["truncated"] and max_entries is None:
            raise KrovaError(
                "The directory has too many entries to list whole. Pass max_entries to take the "
                "first ones.",
                code="too_large",
            )
        return [_info(item) for item in answer["entries"]]

    def read(self, path: str, *, offset: int = 0, max_bytes: int | None = None) -> bytes:
        """A file's bytes, or the part from ``offset`` of at most ``max_bytes``. One read
        carries at most 1 GiB."""
        body: dict[str, Any] = {"path": path}
        if offset:
            body["offset"] = offset
        if max_bytes is not None:
            body["length"] = max_bytes
        return self._guest._send("POST", "/files/read", json=body).content

    def write(
        self,
        path: str,
        data: str | bytes,
        *,
        mode: int | None = None,
        create_parents: bool = False,
    ) -> None:
        """Replace a file, at most 100 MiB. Use SFTP for a larger one."""
        payload = data.encode() if isinstance(data, str) else data
        if len(payload) > MAX_WRITE_BYTES:
            raise ValueError(f"A write is at most {MAX_WRITE_BYTES} bytes; use SFTP instead.")
        head: dict[str, Any] = {"path": path}
        if mode is not None:
            head["mode"] = mode
        if create_parents:
            head["createParents"] = True
        line = json.dumps(head).encode() + b"\n"
        self._guest._send("POST", "/files/write", content=line + payload)

    def mkdir(self, path: str, *, create_parents: bool = False) -> None:
        body: dict[str, Any] = {"path": path}
        if create_parents:
            body["createParents"] = True
        self._guest._send("POST", "/files/mkdir", json=body)

    def remove(self, path: str, *, recursive: bool = False) -> None:
        """Remove a file or a link; a directory only with ``recursive``."""
        body: dict[str, Any] = {"path": path}
        if recursive:
            body["recursive"] = True
        self._guest._send("POST", "/files/remove", json=body)

    def move(self, path: str, to: str) -> None:
        self._guest._send("POST", "/files/move", json={"path": path, "to": to})


class CubeGuest:
    """One Cube's exec and files API. Get one from ``client.guest(cube_id)``. Nothing is sent
    until the first call. Close it, or use it as a context manager, when you are done."""

    def __init__(
        self,
        mint: Callable[[], httpx.Response],
        check_url: Callable[[str], str],
        *,
        timeout: float = 30.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._mint = mint
        self._check_url = check_url
        self._timeout = timeout
        # Its own client: the API key never goes to the Cube's host, and no redirect is followed.
        self._http = httpx.Client(transport=transport, follow_redirects=False)
        # A transport the caller gave is shared with their client, so it is not ours to close.
        self._owns_transport = transport is None
        self._access: tuple[str, str, float] | None = None
        self._minting = threading.Lock()
        self.processes = GuestProcesses(self)
        self.files = GuestFiles(self)

    def close(self) -> None:
        if self._owns_transport:
            self._http.close()

    def __enter__(self) -> CubeGuest:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def _token(self, max_age: float) -> tuple[str, str]:
        with self._minting:
            return self._token_locked(max_age)

    def _token_locked(self, max_age: float) -> tuple[str, str]:
        # Read once: a reader thread clears it, without the lock, when the host refuses it.
        access = self._access
        if access is not None and time.monotonic() - access[2] < max_age:
            return access[0], access[1]
        issued = time.monotonic()
        try:
            response = self._mint()
        except httpx.HTTPError as err:
            # Nothing was sent to the Cube, so this is not ``guest_unreachable``.
            raise KrovaError(
                "The connection to the Krova API failed.", code="api_unreachable"
            ) from err
        if not response.is_success:
            error = error_from_response(response)
            # A panel without this route answers 404 with no API error in it.
            no_route = response.status_code == 404 and not _has_error(response)
            if no_route or error.code == "exec_unavailable":
                raise GuestUnavailableError(response.status_code)
            raise error
        try:
            answer = response.json()
            base_url, token = answer["baseUrl"], answer["token"]
        except (ValueError, KeyError, TypeError) as err:
            raise GuestUnavailableError(response.status_code) from err
        # The token travels to the URL the API names: the same rule as for the key.
        base_url = self._check_url(base_url).rstrip("/")
        self._access = (base_url, token, issued)
        return base_url, token

    def _send(
        self,
        method: str,
        path: str,
        *,
        stream: bool = False,
        json: Any = None,
        content: bytes | None = None,
        params: Mapping[str, Any] | None = None,
    ) -> httpx.Response:
        """One data-plane request. A refused token is replaced and the request sent once more."""
        transfer = path in ("/files/read", "/files/write")
        for attempt in (0, 1):
            base_url, token = self._token(
                TRANSFER_REUSE_SECONDS if transfer else TOKEN_REUSE_SECONDS
            )
            headers = {"Authorization": f"Bearer {token}"}
            if content is not None:
                headers["Content-Type"] = "application/octet-stream"
            request = self._http.build_request(
                method,
                base_url + path,
                headers=headers,
                json=json,
                content=content,
                params=params,
                timeout=httpx.Timeout(self._timeout, read=READ_TIMEOUT_SECONDS),
            )
            try:
                response = self._http.send(request, stream=stream)
                if response.is_success:
                    return response
                response.read()
            except httpx.HTTPError as err:
                raise _unreachable(err) from err
            if response.status_code == 401:
                self._access = None
                if attempt == 0:
                    continue
            # The token ended while the host waited for the Cube: the operation may have happened.
            if response.status_code == 504:
                self._access = None
                raise KrovaError(
                    "The outcome is unknown: the operation may have run.",
                    status=504,
                    code="outcome_unknown",
                )
            error = error_from_response(response)
            if not error.code:
                # A proxy's 5xx after a change proves nothing: the Cube may have done it.
                if response.status_code >= 500 and method != "GET" and path not in _READS:
                    raise KrovaError(
                        "The outcome is unknown: the operation may have run.",
                        status=response.status_code,
                        code="outcome_unknown",
                    )
                raise GuestUnavailableError(response.status_code)
            raise error
        raise AssertionError("unreachable")

    def _follow(
        self,
        process_id: str,
        stream: str,
        offset: int,
        follow: bool,
        stop: threading.Event | None = None,
    ) -> Generator[GuestOutputChunk, None, tuple[int | None, str | None] | None]:
        """One stream of a process. Returns ``(exit_code, signal)``, or ``None`` for a read
        without ``follow`` of a running process."""
        dead = 0
        while True:
            lost: KrovaError | str | None = None
            alive = False
            if stop is not None and stop.is_set():
                return None
            try:
                response = self._send(
                    "GET",
                    f"/processes/{process_id}/output",
                    stream=True,
                    params={"stream": stream, "offset": offset, "follow": int(follow)},
                )
                for frame in _frames(response):
                    # Checked on every frame, so that pings are enough to let a stream go.
                    if stop is not None and stop.is_set():
                        response.close()
                        return None
                    kind = frame.get("type")
                    if kind == "exit":
                        return frame.get("exitCode"), frame.get("signal")
                    if kind == "error":
                        lost = str(frame.get("code"))
                        if lost in ("token_expired", "invalid_token"):
                            self._access = None
                        break
                    alive = True
                    if kind == stream and "data" in frame:
                        data = base64.b64decode(frame["data"])
                        yield GuestOutputChunk(data, offset)
                        offset += len(data)
                if not follow and lost is None:
                    return None
            except KrovaError as err:
                if not _passing(err):
                    raise
                lost = err
            dead = 0 if alive else dead + 1
            if dead >= MAX_DEAD_STREAMS:
                if isinstance(lost, KrovaError):
                    raise lost
                raise GuestUnknownOutcomeError(process_id)
            if dead:
                time.sleep(dead * RETRY_WAIT_SECONDS)

    def _reattach(
        self,
        process_id: str,
        captures: dict[str, _Capture],
        failed: Callable[[Exception], Exception],
    ) -> tuple[int | None, str | None] | None:
        """Read both streams at once from where they stopped, until the process ends. The output is
        handed over here, so callbacks run on the caller's thread and none runs after a failure."""
        events: queue.Queue[tuple[str, str, Any]] = queue.Queue(maxsize=8)
        stop = threading.Event()

        def put(item: tuple[str, str, Any]) -> bool:
            while not stop.is_set():
                try:
                    events.put(item, timeout=0.1)
                    return True
                except queue.Full:
                    pass
            return False

        def read(name: str, offset: int) -> None:
            chunks = self._follow(process_id, name, offset, True, stop)
            try:
                while True:
                    try:
                        chunk = next(chunks)
                    except StopIteration as done:
                        put((name, "end", done.value))
                        return
                    if not put((name, "data", chunk.data)):
                        return
            except Exception as error:
                put((name, "error", error))
            finally:
                chunks.close()

        for name, capture in captures.items():
            threading.Thread(target=read, args=(name, capture.received), daemon=True).start()
        ended: tuple[int | None, str | None] | None = None
        running = len(captures)
        try:
            while running:
                name, kind, value = events.get()
                if kind == "data":
                    captures[name].push(value)
                elif kind == "error":
                    raise failed(value)
                else:
                    ended = value
                    running -= 1
        finally:
            stop.set()
        return ended

    def run(
        self,
        command: str | Sequence[str],
        cwd: str | None = None,
        env: Mapping[str, str] | None = None,
        timeout: float | None = None,
        on_stdout: Callable[[str], None] | None = None,
        on_stderr: Callable[[str], None] | None = None,
        stdin: str | bytes | None = None,
        keep_output_bytes: int | None = None,
        id: str | None = None,
    ) -> GuestRunResult:
        """Run a command and wait for it. A ``str`` runs through the user's shell; a list runs
        without a shell. ``timeout`` is in seconds, 60 when not given and at most 24 hours; past
        it ``GuestRunTimeoutError`` is raised. A command that outlasts a token or a dropped
        connection is read again from where it stopped. A non-zero exit code is returned, not
        raised."""
        body = _command_body(command, cwd, env, stdin, timeout, id)
        process_id: str = body["id"]
        out = _Capture(on_stdout, keep_output_bytes)
        err = _Capture(on_stderr, keep_output_bytes)

        def unknown() -> GuestUnknownOutcomeError:
            error = GuestUnknownOutcomeError(process_id, out.text(), err.text())
            error.__cause__ = attach
            return error

        started = _now()
        ended: tuple[int | None, str | None] | None = None
        attach: KrovaError | None = None
        try:
            for frame in _frames(self._send("POST", "/exec", stream=True, json=body)):
                kind = frame.get("type")
                if kind == "exit":
                    ended = frame.get("exitCode"), frame.get("signal")
                elif kind == "error" and frame.get("code") in ("token_expired", "invalid_token"):
                    self._access = None
                elif kind in ("stdout", "stderr") and "data" in frame:
                    (out if kind == "stdout" else err).push(base64.b64decode(frame["data"]))
            if ended is None:
                attach = KrovaError("The output stream ended without an exit status.")
        except KrovaError as error:
            # Our own id already exists only when a try that was refused for its token started it.
            ours = id is None and error.code == "process_exists"
            if not ours and error.code not in _MAY_HAVE_RUN:
                raise
            attach = error

        if ended is None:

            def failed(error: Exception) -> Exception:
                # The host answered that the daemon did not, and there is no such process: its own
                # refusal.
                if (
                    attach is not None
                    and attach.code == "guest_exec_unavailable"
                    and getattr(error, "code", None) == "not_found"
                ):
                    return attach
                lost = unknown()
                lost.__cause__ = error
                return lost

            ended = self._reattach(process_id, {"stdout": out, "stderr": err}, failed)
        if ended is None:
            raise unknown()

        code, signal = ended
        limit = DEFAULT_TIMEOUT_SECONDS if timeout is None else timeout
        if signal == "KILL" and _now() - started >= limit:
            raise GuestRunTimeoutError(limit, process_id, out.text(), err.text())
        return GuestRunResult(
            id=process_id,
            stdout=out.text(),
            stderr=err.text(),
            exit_code=-1 if signal or code is None else code,
            signal=signal,
            truncated=out.truncated or err.truncated,
        )


def _has_error(response: httpx.Response) -> bool:
    try:
        return "error" in response.json()
    except (ValueError, TypeError):
        return False


def guest_path(space_id: str, cube_id: str) -> str:
    return f"/spaces/{quote(space_id, safe='')}/cubes/{quote(cube_id, safe='')}/guest-access"
