"""The exec and files API client against a local stand-in for the documented contract: the route
that issues a token, then the data routes of a Cube's host. Nothing leaves the process."""

from __future__ import annotations

import base64
import json
import threading
from collections.abc import Callable, Iterator
from pathlib import Path

import httpx
import pytest

from krova import (
    GuestRunTimeoutError,
    GuestUnavailableError,
    GuestUnknownOutcomeError,
    Krova,
    KrovaError,
)


class StandIn:
    def __init__(self) -> None:
        self.mints = 0
        self.calls: list[httpx.Request] = []
        self.mint_answer: httpx.Response | None = None
        self.handler: Callable[[str, httpx.Request], httpx.Response] | None = None

    def __call__(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path.endswith("/guest-access"):
            assert request.headers["x-api-key"] == "kro_test"
            if self.mint_answer is not None:
                return self.mint_answer
            self.mints += 1
            return httpx.Response(
                200,
                json={
                    "baseUrl": "https://host.invalid/_krova/guest/v1/cubes/cube_1",
                    "token": f"v1.t{self.mints}",
                    "expiresAt": "2030-01-01T00:00:00Z",
                },
            )
        assert request.url.host == "host.invalid"
        assert "x-api-key" not in request.headers
        self.calls.append(request)
        assert self.handler is not None
        return self.handler(path.removeprefix("/_krova/guest/v1/cubes/cube_1"), request)


def client(stand: StandIn) -> Krova:
    return Krova(
        api_key="kro_test",
        space_id="spc_1",
        transport=httpx.MockTransport(stand),
        max_retries=0,
    )


def body(request: httpx.Request) -> dict:
    return json.loads(request.content)


def stream(*frames: dict) -> httpx.Response:
    return httpx.Response(200, content="".join(json.dumps(f) + "\n" for f in frames).encode())


def out(text: bytes, offset: int = 0, name: str = "stdout") -> dict:
    return {"type": name, "data": base64.b64encode(text).decode(), "offset": offset}


def exit_frame(code: int | None, signal: str | None = None) -> dict:
    return {"type": "exit", "exitCode": code, "signal": signal}


def start() -> dict:
    return {"type": "start", "id": "p000000000001", "pid": 1}


def refusal(status: int, code: str) -> httpx.Response:
    return httpx.Response(status, json={"error": "no", "code": code})


@pytest.fixture
def stand() -> StandIn:
    return StandIn()


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("krova.guest.time.sleep", lambda _seconds: None)


def test_run_sends_the_command_with_an_id_and_the_token(stand: StandIn) -> None:
    stand.handler = lambda _p, _r: stream(
        start(), out(b"hi\n"), {"type": "ping"}, out(b"w", name="stderr"), exit_frame(3)
    )
    seen: list[str] = []
    result = client(stand).guest("cube_1").run(
        ["echo", "hi"], cwd="/srv", env={"A": "1"}, stdin="in", timeout=5, on_stdout=seen.append
    )
    assert (result.stdout, result.stderr, result.exit_code, result.signal) == ("hi\n", "w", 3, None)
    assert seen == ["hi\n"]
    sent = stand.calls[0]
    assert sent.headers["authorization"] == "Bearer v1.t1"
    assert body(sent) == {
        "id": result.id,
        "command": ["echo", "hi"],
        "cwd": "/srv",
        "env": {"A": "1"},
        "stdin": base64.b64encode(b"in").decode(),
        "timeoutMs": 5000,
    }


def test_the_token_is_reused(stand: StandIn) -> None:
    stand.handler = lambda _p, _r: stream(start(), exit_frame(0))
    guest = client(stand).guest("cube_1")
    guest.run("true")
    guest.run("true")
    assert stand.mints == 1


def test_an_expired_token_reattaches_by_offset(stand: StandIn) -> None:
    def handler(path: str, request: httpx.Request) -> httpx.Response:
        if path == "/exec":
            return stream(start(), out(b"ab"), {"type": "error", "code": "token_expired"})
        if request.url.params["stream"] == "stdout":
            assert request.url.params["offset"] == "2"
            return stream(out(b"cd", 2), exit_frame(0))
        return stream(exit_frame(0))

    stand.handler = handler
    result = client(stand).guest("cube_1").run("sleep 600", timeout=700)
    assert (result.stdout, result.exit_code) == ("abcd", 0)
    assert stand.mints == 2


def test_a_stream_that_keeps_ending_without_exit_is_never_success(stand: StandIn) -> None:
    stand.handler = lambda p, _r: stream(start(), out(b"half")) if p == "/exec" else stream()
    with pytest.raises(GuestUnknownOutcomeError) as caught:
        client(stand).guest("cube_1").run("make")
    assert caught.value.stdout == "half"


def test_504_is_read_by_id_and_not_sent_twice(stand: StandIn) -> None:
    stand.handler = lambda p, _r: (
        refusal(504, "outcome_unknown") if p == "/exec" else stream(exit_frame(0))
    )
    assert client(stand).guest("cube_1").run("make").exit_code == 0
    assert [c.url.path.endswith("/exec") for c in stand.calls].count(True) == 1


def test_504_with_no_such_process_is_unknown(stand: StandIn) -> None:
    stand.handler = lambda p, _r: (
        refusal(504, "outcome_unknown") if p == "/exec" else refusal(404, "not_found")
    )
    with pytest.raises(GuestUnknownOutcomeError):
        client(stand).guest("cube_1").run("make")


def test_a_refused_token_is_replaced_once_and_the_started_command_is_read(stand: StandIn) -> None:
    def handler(path: str, request: httpx.Request) -> httpx.Response:
        if path != "/exec":
            return stream(exit_frame(0))
        first = request.headers["authorization"] == "Bearer v1.t1"
        return refusal(401, "invalid_token") if first else refusal(409, "process_exists")

    stand.handler = handler
    assert client(stand).guest("cube_1").run("true").exit_code == 0
    assert stand.mints == 2


def test_the_callers_own_id_that_exists_is_an_error(stand: StandIn) -> None:
    stand.handler = lambda _p, _r: refusal(409, "process_exists")
    with pytest.raises(KrovaError) as caught:
        client(stand).guest("cube_1").run("true", id="p000000000001")
    assert caught.value.code == "process_exists"


def test_signal_timeout_and_output_cap(stand: StandIn, monkeypatch: pytest.MonkeyPatch) -> None:
    guest = client(stand).guest("cube_1")
    stand.handler = lambda _p, _r: stream(start(), out(b"abcdef"), exit_frame(143, "TERM"))
    result = guest.run("x", keep_output_bytes=4)
    assert (result.exit_code, result.signal, result.stdout, result.truncated) == (
        -1,
        "TERM",
        "abcd",
        True,
    )
    clock = iter([0.0, 10.0])
    monkeypatch.setattr("krova.guest._now", lambda: next(clock, 10.0))
    stand.handler = lambda _p, _r: stream(start(), out(b"x"), exit_frame(137, "KILL"))
    with pytest.raises(GuestRunTimeoutError) as caught:
        guest.run("sleep 9", timeout=5)
    assert caught.value.stdout == "x"


@pytest.mark.parametrize(
    "answer",
    [refusal(409, "exec_unavailable"), httpx.Response(404, text="<html>404</html>")],
)
def test_an_api_that_is_not_there_says_so(stand: StandIn, answer: httpx.Response) -> None:
    stand.mint_answer = answer
    with pytest.raises(GuestUnavailableError, match="SSH still works") as caught:
        client(stand).guest("cube_1").run("true")
    assert caught.value.code == "exec_unavailable"
    assert stand.calls == []


def test_other_refusals_keep_their_code(stand: StandIn) -> None:
    stand.mint_answer = refusal(403, "exec_not_enabled_for_key")
    with pytest.raises(KrovaError) as caught:
        client(stand).guest("cube_1").files.stat("a")
    assert caught.value.code == "exec_not_enabled_for_key"
    assert not isinstance(caught.value, GuestUnavailableError)


def test_a_cleartext_host_url_is_refused(stand: StandIn) -> None:
    stand.mint_answer = httpx.Response(200, json={"baseUrl": "http://host.invalid", "token": "t"})
    with pytest.raises(ValueError, match="https"):
        client(stand).guest("cube_1").files.stat("a")


def test_processes(stand: StandIn) -> None:
    record = {
        "id": "p000000000001",
        "pid": 7,
        "name": "web",
        "state": "running",
        "exitCode": None,
        "startedAt": "",
    }

    def handler(path: str, request: httpx.Request) -> httpx.Response:
        if request.method == "POST" and path == "/processes":
            return refusal(504, "outcome_unknown")
        if path == "/processes":
            return httpx.Response(200, json={"processes": [record]})
        if path.endswith("/signal"):
            return httpx.Response(200, json={"sent": True})
        if path.endswith("/output"):
            return stream(out(b"abc", 5))
        if request.method == "DELETE":
            return httpx.Response(204)
        return httpx.Response(200, json=record)

    stand.handler = handler
    processes = client(stand).guest("cube_1").processes
    started = processes.start("serve", name="web")
    assert started.pid == 7
    assert body(stand.calls[0])["id"].startswith("p")
    assert processes.list()[0].name == "web"
    assert processes.signal("p000000000001") is True
    chunks = processes.output("p000000000001", offset=5)
    assert [(c.offset, c.data) for c in chunks] == [(5, b"abc")]
    processes.remove("p000000000001")
    with pytest.raises(ValueError):
        processes.get("../x")


def test_files(stand: StandIn) -> None:
    entry = {
        "name": "f",
        "kind": "file",
        "sizeBytes": 1,
        "modifiedAt": "2026-01-01T00:00:00Z",
        "mode": 420,
        "permissions": "0644",
    }

    def handler(path: str, _request: httpx.Request) -> httpx.Response:
        if path == "/files/read":
            return httpx.Response(200, content=b"\x00\x01")
        if path == "/files/list":
            return httpx.Response(200, json={"entries": [entry], "truncated": True})
        if path == "/files/stat":
            return httpx.Response(200, json=entry)
        if path == "/files/write":
            return httpx.Response(200, json={"size": 3})
        return httpx.Response(204)

    stand.handler = handler
    files = client(stand).guest("cube_1").files
    files.write("a b", b"\x00\n\xff", mode=0o600)
    line, _, data = stand.calls[-1].content.partition(b"\n")
    assert json.loads(line) == {"path": "a b", "mode": 0o600}
    assert data == b"\x00\n\xff"
    assert stand.calls[-1].headers["content-length"] == str(len(line) + 4)
    assert files.read("x", max_bytes=2) == b"\x00\x01"
    assert body(stand.calls[-1]) == {"path": "x", "length": 2}
    assert files.stat("f").size_bytes == 1
    assert [e.name for e in files.list("d", max_entries=1)] == ["f"]
    with pytest.raises(KrovaError, match="max_entries"):
        files.list("d")
    files.mkdir("m", create_parents=True)
    files.remove("r", recursive=True)
    files.move("a", "b")
    assert [body(c) for c in stand.calls[-3:]] == [
        {"path": "m", "createParents": True},
        {"path": "r", "recursive": True},
        {"path": "a", "to": "b"},
    ]


def test_a_cut_download_is_not_returned(stand: StandIn) -> None:
    class Cut(httpx.SyncByteStream):
        def __iter__(self):
            yield b"abc"
            raise httpx.ReadError("cut")

    stand.handler = lambda _p, _r: httpx.Response(200, stream=Cut())
    with pytest.raises(KrovaError) as caught:
        client(stand).guest("cube_1").files.read("x")
    assert caught.value.code == "guest_unreachable"


def test_the_agent_toolbox_works_on_a_guest(stand: StandIn) -> None:
    from krova.integrations._core import CubeToolbox

    stand.handler = lambda _p, _r: stream(start(), out(b"ok"), exit_frame(0))
    assert "ok" in CubeToolbox(client(stand).guest("cube_1")).run("true")


def test_closing_a_guest_leaves_the_callers_transport_open(stand: StandIn) -> None:
    class Shared(httpx.MockTransport):
        closed = False

        def close(self) -> None:
            self.closed = True

    transport = Shared(stand)
    with Krova(api_key="kro_test", space_id="spc_1", transport=transport).guest("cube_1"):
        pass
    assert not transport.closed


def record(process_id: str) -> dict:
    return {"id": process_id, "pid": 9, "name": "", "state": "running", "exitCode": None}


def id_of(request: httpx.Request) -> str:
    return request.url.path.rsplit("/", 1)[-1]


def test_an_uncoded_5xx_after_exec_is_checked_by_id(stand: StandIn) -> None:
    stand.handler = lambda p, _r: httpx.Response(502) if p == "/exec" else stream(exit_frame(0))
    assert client(stand).guest("cube_1").run("make").exit_code == 0


def test_an_uncoded_5xx_after_a_change_is_unknown_and_a_read_is_unavailable(
    stand: StandIn,
) -> None:
    stand.handler = lambda _p, _r: httpx.Response(502)
    guest = client(stand).guest("cube_1")
    for change in (
        lambda: guest.files.write("a", "x"),
        lambda: guest.files.mkdir("a"),
        lambda: guest.files.remove("a"),
        lambda: guest.files.move("a", "b"),
        lambda: guest.processes.signal("p000000000001"),
        lambda: guest.processes.remove("p000000000001"),
    ):
        with pytest.raises(KrovaError) as caught:
            change()
        assert (caught.value.code, caught.value.status) == ("outcome_unknown", 502)
    with pytest.raises(GuestUnavailableError):
        guest.files.stat("a")


@pytest.mark.parametrize("failure", ["dropped", "502", "cut"])
def test_processes_start_finds_what_did_start(stand: StandIn, failure: str) -> None:
    def handler(_path: str, request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            return httpx.Response(200, json=record(id_of(request)))
        if failure == "dropped":
            raise httpx.RemoteProtocolError("dropped")
        return httpx.Response(502) if failure == "502" else httpx.Response(201, content=b"{")

    stand.handler = handler
    started = client(stand).guest("cube_1").processes.start("serve")
    assert started.id == body(stand.calls[0])["id"]
    assert [c.method for c in stand.calls].count("POST") == 1


def test_processes_start_carries_the_id_when_the_check_fails(stand: StandIn) -> None:
    def handler(_path: str, request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            return refusal(404, "not_found")
        raise httpx.RemoteProtocolError("dropped")

    stand.handler = handler
    with pytest.raises(GuestUnknownOutcomeError) as caught:
        client(stand).guest("cube_1").processes.start("serve")
    assert caught.value.process_id == body(stand.calls[0])["id"]


def test_the_hosts_own_refusal_is_kept_when_there_is_no_process(stand: StandIn) -> None:
    stand.handler = lambda _p, r: (
        refusal(404, "not_found") if r.method == "GET" else refusal(503, "guest_exec_unavailable")
    )
    guest = client(stand).guest("cube_1")
    for call in (lambda: guest.processes.start("serve"), lambda: guest.run("make")):
        with pytest.raises(KrovaError) as caught:
            call()
        assert caught.value.code == "guest_exec_unavailable"


def expiring(request: httpx.Request) -> httpx.Response:
    return stream(start(), out(b"half"), {"type": "error", "code": "token_expired"})


@pytest.mark.parametrize(
    "answer",
    [
        httpx.Response(502, text="bad gateway"),
        refusal(409, "cube_paused"),
        httpx.Response(429, json={"error": "slow down"}),
        httpx.RemoteProtocolError("dropped"),
    ],
)
def test_a_token_that_cannot_be_renewed_keeps_the_id_and_output(
    stand: StandIn, answer: httpx.Response | Exception
) -> None:
    down = False

    def mint(request: httpx.Request) -> httpx.Response:
        if down and request.url.path.endswith("/guest-access"):
            if isinstance(answer, Exception):
                raise answer
            stand.mint_answer = answer
        return stand(request)

    def handler(_path: str, request: httpx.Request) -> httpx.Response:
        nonlocal down
        down = True
        return expiring(request)

    stand.handler = handler
    krova = Krova(
        api_key="kro_test", space_id="spc_1", transport=httpx.MockTransport(mint), max_retries=0
    )
    with pytest.raises(GuestUnknownOutcomeError) as caught:
        krova.guest("cube_1").run("make")
    assert caught.value.stdout == "half"
    assert caught.value.process_id == body(stand.calls[0])["id"]
    assert caught.value.__cause__ is not None


def test_a_renewal_that_fails_once_is_retried(stand: StandIn) -> None:
    failures: list[int] = []

    def mint(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/guest-access") and stand.mints == 1 and not failures:
            failures.append(1)
            return httpx.Response(502)
        return stand(request)

    stand.handler = lambda p, r: expiring(r) if p == "/exec" else stream(exit_frame(0))
    krova = Krova(
        api_key="kro_test", space_id="spc_1", transport=httpx.MockTransport(mint), max_retries=0
    )
    assert krova.guest("cube_1").run("make").exit_code == 0


def test_stderr_arrives_while_the_command_still_runs(stand: StandIn) -> None:
    seen = threading.Event()

    class Running(httpx.SyncByteStream):
        """stdout of a command that ends only after its stderr has been delivered."""

        def __iter__(self) -> Iterator[bytes]:
            assert seen.wait(5), "stderr was not delivered while stdout was open"
            yield json.dumps(exit_frame(0)).encode() + b"\n"

    def handler(path: str, request: httpx.Request) -> httpx.Response:
        if path == "/exec":
            return stream()
        if request.url.params["stream"] == "stdout":
            return httpx.Response(200, stream=Running())
        return stream(out(b"progress", name="stderr"), exit_frame(0))

    stand.handler = handler
    result = client(stand).guest("cube_1").run("make", on_stderr=lambda _t: seen.set())
    assert result.stderr == "progress"


def test_an_error_from_a_callback_is_not_wrapped(stand: StandIn) -> None:
    stand.handler = lambda p, _r: stream() if p == "/exec" else stream(out(b"x"), exit_frame(0))

    def boom(_text: str) -> None:
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        client(stand).guest("cube_1").run("make", on_stdout=boom)


def test_the_readme_says_the_api_is_live_and_what_it_needs() -> None:
    readme = (Path(__file__).resolve().parent.parent / "README.md").read_text()
    section = readme.split("### The exec and files API")[1].split("\n### ")[0]
    assert "not generally available yet" not in section
    assert "live on krova.cloud" in section
    assert "Run commands and access files" in section
    assert "exec_access" in section
    assert "OAuth tokens cannot mint" in section


def test_a_token_cleared_by_the_other_reader_does_not_crash(
    stand: StandIn, monkeypatch: pytest.MonkeyPatch
) -> None:
    stand.handler = lambda _p, _r: httpx.Response(204)
    guest = client(stand).guest("cube_1")
    guest.files.mkdir("a")

    def clearing() -> float:
        guest._access, held = None, guest._access
        return held[2] if held else 0.0

    monkeypatch.setattr("krova.guest.time.monotonic", clearing)
    guest.files.mkdir("b")


def test_the_other_stream_is_closed_when_one_fails(stand: StandIn) -> None:
    closed = threading.Event()

    class Pings(httpx.SyncByteStream):
        def __iter__(self) -> Iterator[bytes]:
            for _ in range(500):
                closed.wait(0.01)
                yield b'{"type":"ping"}\n'

        def close(self) -> None:
            closed.set()

    def handler(path: str, request: httpx.Request) -> httpx.Response:
        if path == "/exec":
            return stream()
        if request.url.params["stream"] == "stdout":
            return httpx.Response(200, stream=Pings())
        return refusal(409, "cube_paused")

    stand.handler = handler
    with pytest.raises(GuestUnknownOutcomeError):
        client(stand).guest("cube_1").run("make")
    assert closed.wait(1), "the stdout stream stayed open"
