"""The exit webhook (``start(on_exit=...)``) and waiting for a port (``wait_for_port``).

Commands run in a real /bin/sh behind a real SSH server (tests/exec_server.py) and the webhook is
sent by the real ``curl``, ``wget`` or ``python3`` to a local HTTP server. Signatures are checked
with a Python port of ``verifyKrovaWebhook`` from krova-node ``packages/webhook/src/verify.ts``,
and the HMAC the Cube computes with ``sha256sum`` is checked against vectors computed by that
package's own ``computeSignature`` logic in Node (``createHmac("sha256", secret)`` over
``"<t>." + body``). The tests need ``setsid`` and ``nohup``, like the other process tests.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from exec_server import ExecServer

from krova import ExitHook, PortWait, PortWaitTimeout, ProcessError
from krova._hook_script import HOOK_SENDER
from krova.processes import HookState

# The HMAC functions are the top of the sender, up to where it reads its own arguments.
HMAC_FUNC = HOOK_SENDER.split("\nd=$1\n")[0]

pytestmark = pytest.mark.skipif(
    shutil.which("setsid") is None or shutil.which("nohup") is None,
    reason="needs setsid and nohup, which Cubes have",
)

SECRET = "whsec_process_hook_secret"


# ---------------------------------------------------------------- the Krova webhook scheme


def verify_krova_webhook(payload: bytes, header: str, secret: str, now: int | None = None) -> str:
    """verifyKrovaWebhook from krova-node packages/webhook/src/verify.ts, ported line by line:
    ``t=<unix seconds>,v1=<hex>`` in any order, the timestamp ``[1-9]\\d*``, HMAC-SHA256 of
    ``"<t>." + body`` as lowercase hex, compared in constant time, 300 seconds of tolerance."""
    timestamp = signature = None
    for part in header.split(","):
        key, eq, value = part.partition("=")
        if not eq:
            continue
        key, value = key.strip(), value.strip()
        if key == "t" and re.fullmatch(r"[1-9]\d*", value):
            timestamp = int(value)
        elif key == "v1" and value:
            signature = value
    if timestamp is None or signature is None:
        return "malformed_header"
    if abs((now if now is not None else int(time.time())) - timestamp) > 300:
        return "timestamp_out_of_tolerance"
    expected = hmac.new(secret.encode(), f"{timestamp}.".encode() + payload, hashlib.sha256)
    return "valid" if hmac.compare_digest(expected.hexdigest(), signature) else "invalid_signature"


# Computed with Node's createHmac, the same calls as computeSignature in verify.ts.
NODE_VECTORS = [
    ("whsec_test_secret", 1700000000, '{"type":"process.exited","processId":"p0123456789ab"}',
     "53c2190a7b9e2c1dfd183c181c21d28f7c9e97786ef1f09b1bd595f8417a55ea"),
    ("s3cr3t with spaces & é€", 1700000001, '{"a":"é","b":[1,2,3]}\n',
     "da8ce4fbd9093904d12a9036c3e2b1913b8780e55256e2da5526bbcd4eb06d3a"),
    ("k" * 100, 1700000002, "x",
     "1c8c9f2e9f6c76db4783b5bfe42a1ef3dff72feb821c42450c092d253c38a20d"),
    ("k" * 64, 1700000003, "exactly 64 byte key",
     "cf9205c720adc96710033c61e787913b35b6cfd3d1dd6b4f3cc57704dec7ec3d"),
    ("", 1700000004, "empty key",
     "76bec8274a83efb53f7616667c5f4731e8ba8a6bcadf0fca9c0403844a592e71"),
    # The vector hard-coded in packages/webhook/test/verify.test.ts (computed there with OpenSSL).
    ("whsec_known_answer", 1700000000, '{"event":"cube.provisioned","data":{"id":"cube_123"}}',
     "e00e4fd213fa93a87418c9f522d46be2100a3abd9ce8e535b5388185a06b7ac8"),
]  # fmt: skip


@pytest.mark.parametrize("secret, timestamp, body, expected", NODE_VECTORS)
def test_the_hmac_the_cube_computes_matches_the_node_verifiers_vectors(
    tmp_path, secret, timestamp, body, expected
):
    (tmp_path / "key").write_bytes(secret.encode())
    (tmp_path / "msg").write_bytes(f"{timestamp}.".encode() + body.encode())

    script = HMAC_FUNC + '\nhmac_hex "$1" "$2"'
    result = subprocess.run(
        ["/bin/sh", "-c", script, "t", tmp_path / "key", tmp_path / "msg"],
        capture_output=True,
        text=True,
        check=True,
    )

    assert result.stdout.strip() == expected
    header = f"t={timestamp},v1={result.stdout.strip()}"
    assert verify_krova_webhook(body.encode(), header, secret, now=timestamp) == "valid"


def test_the_port_of_the_verifier_rejects_what_the_node_one_rejects():
    body = b"{}"
    good = hmac.new(b"s", b"1700000000." + body, hashlib.sha256).hexdigest()

    assert verify_krova_webhook(body, f"t=1700000000,v1={good}", "s", now=1700000000) == "valid"
    assert verify_krova_webhook(body, f"v1={good},t=1700000000", "s", now=1700000000) == "valid"
    assert verify_krova_webhook(body, f"t=1700000000,v1={good}", "x", now=1700000000) == (
        "invalid_signature"
    )
    assert verify_krova_webhook(body, f"t=1700000000,v1={good}", "s", now=1700000301) == (
        "timestamp_out_of_tolerance"
    )
    assert verify_krova_webhook(body, "t=01,v1=ab", "s", now=1) == "malformed_header"


# ---------------------------------------------------------------- fixtures


class HookServer:
    """A local HTTP server that records what it is sent and answers with scripted statuses."""

    def __init__(self, statuses=(200,), delay: float = 0.0, redirect: bool = False) -> None:
        self.statuses = list(statuses)
        self.delay = delay
        self.redirect = redirect
        self.requests: list[dict] = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers.get("content-length", 0))
                body = self.rfile.read(length)
                outer.requests.append(
                    {
                        "method": "POST",
                        "path": self.path,
                        "headers": {k.lower(): v for k, v in self.headers.items()},
                        "body": body,
                    }
                )
                time.sleep(outer.delay)
                index = len(outer.requests) - 1
                status = outer.statuses[min(index, len(outer.statuses) - 1)]
                self.send_response(302 if outer.redirect else status)
                if outer.redirect:
                    self.send_header("Location", "/followed")
                self.send_header("Content-Length", "0")
                self.end_headers()

            def do_GET(self):
                outer.requests.append({"method": "GET", "path": self.path, "headers": {}})
                self.send_response(200)
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, *args):
                pass

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.httpd.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}/hook"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def posts(self) -> list[dict]:
        return [r for r in self.requests if r["method"] == "POST"]

    def close(self) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()


@pytest.fixture
def hooks():
    created: list[HookServer] = []

    def make(**kwargs) -> HookServer:
        created.append(HookServer(**kwargs))
        return created[-1]

    yield make
    for server in created:
        server.close()


@pytest.fixture(autouse=True)
def quick_backoff(monkeypatch):
    monkeypatch.setattr("krova.processes._HOOK_BACKOFF", "0 0 0")


@pytest.fixture
def server(tmp_path):
    server = ExecServer(tmp_path)
    yield server
    server.close()


@pytest.fixture
def shell(server):
    with server.connect() as shell:
        yield shell
    for pid_file in server.home.glob(".krova/proc/*/pid"):
        try:
            os.killpg(int(pid_file.read_text()), signal.SIGKILL)
        except (OSError, ValueError):
            pass


def wait_for(predicate, timeout=15.0):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        value = predicate()
        if value:
            return value
        time.sleep(0.05)
    return None


def hook_state(shell, process_id, attempts: int = 1) -> HookState:
    """The hook state once the wrapper has logged ``attempts`` attempts or given up."""

    def ready():
        state = shell.processes.get(process_id).hook
        done = state is not None and (state.delivered or state.attempts >= attempts)
        return state if done else None

    found = wait_for(ready)
    assert found is not None, "the webhook was not attempted in time"
    return found


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wget_version() -> str:
    """What ``wget --version`` prints on this machine, empty if there is no wget."""
    if shutil.which("wget") is None:
        return ""
    done = subprocess.run(["wget", "--version"], capture_output=True, text=True, check=False)
    return done.stdout + done.stderr


def path_without(tmp_path: Path, *names: str) -> str:
    """A PATH of symlinks to every program on this machine's PATH except ``names``."""
    farm = tmp_path / "farm"
    farm.mkdir()
    for directory in os.environ["PATH"].split(":"):
        if not os.path.isdir(directory):
            continue
        for entry in os.listdir(directory):
            if entry in names or (farm / entry).exists():
                continue
            target = os.path.join(directory, entry)
            if os.access(target, os.X_OK) and not os.path.isdir(target):
                (farm / entry).symlink_to(target)
    return str(farm)


# ---------------------------------------------------------------- W1: the exit webhook


def test_the_webhook_is_delivered_once_with_the_krova_signature_and_the_documented_payload(
    shell, hooks, tmp_path
):
    receiver = hooks()
    started = shell.processes.start(
        "exit 3",
        name="nightly",
        on_exit=ExitHook(url=receiver.url, secret=SECRET),
    )

    state = hook_state(shell, started.id)

    assert state == HookState(delivered=True, status=200, attempts=1)
    (request,) = receiver.posts()
    assert request["path"] == "/hook"
    headers = request["headers"]
    assert headers["content-type"] == "application/json"
    assert headers["x-krova-event"] == "process.exited"
    assert headers["x-krova-delivery"] == started.id
    assert verify_krova_webhook(request["body"], headers["x-krova-signature"], SECRET) == "valid"
    assert verify_krova_webhook(request["body"], headers["x-krova-signature"], "other") == (
        "invalid_signature"
    )
    payload = json.loads(request["body"])
    assert list(payload) == [
        "type",
        "processId",
        "name",
        "exitCode",
        "signal",
        "startedAt",
        "exitedAt",
        "cubeHostname",
    ]
    assert (payload["type"], payload["processId"], payload["name"]) == (
        "process.exited",
        started.id,
        "nightly",
    )
    assert (payload["exitCode"], payload["signal"]) == (3, None)
    iso = "%Y-%m-%dT%H:%M:%SZ"
    assert datetime.strptime(payload["startedAt"], iso) <= datetime.strptime(
        payload["exitedAt"], iso
    )
    assert payload["cubeHostname"] == Path("/proc/sys/kernel/hostname").read_text().strip()


def test_without_a_secret_the_webhook_is_sent_unsigned(shell, hooks):
    receiver = hooks()
    started = shell.processes.start("true", on_exit=ExitHook(url=receiver.url))

    assert hook_state(shell, started.id).delivered
    headers = receiver.posts()[0]["headers"]
    assert "x-krova-signature" not in headers
    assert headers["x-krova-event"] == "process.exited"
    assert json.loads(receiver.posts()[0]["body"])["name"] is None


def test_a_name_with_quotes_and_backslashes_stays_valid_json(shell, hooks):
    receiver = hooks()
    name = 'say "hi" \\ and é €'
    started = shell.processes.start("true", name=name, on_exit={"url": receiver.url})

    assert hook_state(shell, started.id).delivered
    assert json.loads(receiver.posts()[0]["body"])["name"] == name


def test_the_webhook_retries_on_a_500_and_stops_at_the_first_success(shell, hooks, tmp_path):
    receiver = hooks(statuses=[500, 200])
    started = shell.processes.start("true", on_exit=ExitHook(url=receiver.url, secret=SECRET))

    state = hook_state(shell, started.id, attempts=2)

    assert state == HookState(delivered=True, status=200, attempts=2)
    assert len(receiver.posts()) == 2
    log = (tmp_path / ".krova" / "proc" / started.id / "hook.log").read_text().splitlines()
    assert [line.split()[0] for line in log] == ["attempt=1", "attempt=2"]
    assert log[0].split()[2] == "status=500" and log[1].split()[2] == "status=200"
    for request in receiver.posts():  # every attempt carries a valid signature
        sig = request["headers"]["x-krova-signature"]
        assert verify_krova_webhook(request["body"], sig, SECRET) == "valid"


def test_the_webhook_gives_up_after_three_attempts_and_says_so(shell, hooks, tmp_path):
    receiver = hooks(statuses=[500])
    started = shell.processes.start("true", on_exit=ExitHook(url=receiver.url))

    assert wait_for(lambda: "gave_up" in _log(tmp_path, started.id))
    state = shell.processes.get(started.id).hook

    assert state == HookState(delivered=False, status=500, attempts=3)
    assert len(receiver.posts()) == 3
    assert _log(tmp_path, started.id).splitlines()[-1].startswith("gave_up at=")


def test_a_refused_connection_is_three_attempts_with_no_status(shell, tmp_path):
    started = shell.processes.start(
        "true", on_exit=ExitHook(url=f"http://127.0.0.1:{free_port()}/hook")
    )

    assert wait_for(lambda: "gave_up" in _log(tmp_path, started.id))

    assert shell.processes.get(started.id).hook == HookState(
        delivered=False, status=None, attempts=3
    )


def test_a_redirect_is_never_followed(shell, hooks, tmp_path):
    receiver = hooks(redirect=True)
    started = shell.processes.start("true", on_exit=ExitHook(url=receiver.url))

    assert wait_for(lambda: "gave_up" in _log(tmp_path, started.id))

    assert [r["path"] for r in receiver.requests] == ["/hook"] * 3
    assert shell.processes.get(started.id).hook == HookState(False, 302, 3)


def test_the_secret_is_never_in_a_command_line_and_the_files_are_private(shell, hooks, server):
    receiver = hooks(delay=2.0)
    started = shell.processes.start("true", on_exit=ExitHook(url=receiver.url, secret=SECRET))
    directory = server.home / ".krova" / "proc" / started.id

    assert wait_for(lambda: receiver.requests), "the sender never posted"
    seen = []  # every command line on this machine while the sender is mid-request
    for cmdline in Path("/proc").glob("[0-9]*/cmdline"):
        try:
            seen.append(cmdline.read_bytes())
        except OSError:
            pass
    assert any(b"krova-process-hook" in line for line in seen), "the scan missed the sender"
    assert not any(SECRET.encode() in line for line in seen)
    assert not any(SECRET in command for command in server.interface.commands)
    assert (directory / "hook").read_text() == SECRET
    assert oct((directory / "hook").stat().st_mode & 0o777) == "0o600"
    assert oct((directory / "hook.url").stat().st_mode & 0o777) == "0o600"
    assert oct((directory / "hook.log").stat().st_mode & 0o777) == "0o600"
    assert oct(directory.stat().st_mode & 0o777) == "0o700"
    assert wait_for(lambda: shell.processes.get(started.id).hook.delivered)


def test_a_killed_process_still_sends_the_webhook_with_the_signal(shell, hooks):
    receiver = hooks()
    started = shell.processes.start("sleep 300", on_exit=ExitHook(url=receiver.url, secret=SECRET))

    shell.processes.kill(started.id)

    assert hook_state(shell, started.id).delivered
    payload = json.loads(receiver.posts()[0]["body"])
    assert (payload["signal"], payload["exitCode"]) == ("TERM", 143)


def test_killing_with_kill_sends_the_webhook_too_and_records_the_exit(shell, hooks):
    receiver = hooks()
    started = shell.processes.start("sleep 300", on_exit=ExitHook(url=receiver.url, secret=SECRET))

    shell.processes.kill(started.id, "KILL")

    assert hook_state(shell, started.id).delivered
    payload = json.loads(receiver.posts()[0]["body"])
    assert (payload["signal"], payload["exitCode"]) == ("KILL", 137)
    info = shell.processes.get(started.id)
    assert (info.running, info.exit_code) == (False, 137)
    sig = receiver.posts()[0]["headers"]["x-krova-signature"]
    assert verify_krova_webhook(receiver.posts()[0]["body"], sig, SECRET) == "valid"


@pytest.mark.parametrize("name", ["USR1", "USR2", "ALRM", "PIPE", "ABRT", "FPE", "ILL", "SEGV"])
def test_a_process_that_handles_a_signal_stays_running_with_no_webhook(
    shell, hooks, tmp_path, name
):
    receiver = hooks()
    handler = f"trap 'echo got-{name} >> seen.log' {name}; "
    command = handler + "while [ ! -f stop ]; do sleep 0.1; done"
    started = shell.processes.start(command, on_exit=ExitHook(url=receiver.url))
    time.sleep(0.5)

    shell.processes.kill(started.id, name)

    assert wait_for(lambda: (tmp_path / "seen.log").exists()), "the process never got the signal"
    time.sleep(0.5)
    info = shell.processes.get(started.id)
    assert (info.running, info.exit_code, info.hook) == (True, None, HookState(False, None, 0))
    assert receiver.posts() == []
    with pytest.raises(ProcessError, match="running"):
        shell.processes.remove(started.id)

    (tmp_path / "stop").write_text("")  # now it ends on its own, with exit code 0
    assert hook_state(shell, started.id).delivered
    payload = json.loads(receiver.posts()[0]["body"])
    assert (payload["exitCode"], payload["signal"]) == (0, None)  # the signal it survived is gone


@pytest.mark.parametrize("name, code", [("USR1", 138), ("ABRT", 134), ("TERM", 143)])
def test_a_signal_that_ends_the_process_is_reported_with_its_exit_code(
    shell, hooks, name, code
):
    receiver = hooks()
    started = shell.processes.start("sleep 300", on_exit=ExitHook(url=receiver.url))

    shell.processes.kill(started.id, name)

    assert hook_state(shell, started.id).delivered
    payload = json.loads(receiver.posts()[0]["body"])
    assert (payload["exitCode"], payload["signal"]) == (code, name)
    assert shell.processes.get(started.id).exit_code == code


def test_only_kill_takes_the_path_that_writes_the_exit_for_the_wrapper():
    from krova.processes import _LETHAL_EXIT, _RECORDED, _WRAPPER

    assert _LETHAL_EXIT == {"KILL": 137}
    assert _RECORDED == set("TERM KILL ABRT ALRM FPE ILL PIPE SEGV USR1 USR2".split())
    traps = next(line for line in _WRAPPER.splitlines() if line.startswith("trap"))
    assert traps.split()[2:] == [
        "TERM", "INT", "USR1", "USR2", "ALRM", "PIPE", "ABRT", "FPE", "ILL", "SEGV",
    ]  # fmt: skip


def test_a_stale_signal_is_not_reported_for_a_signal_the_process_survived(shell, hooks):
    receiver = hooks()
    started = shell.processes.start("sleep 1; exit 0", on_exit=ExitHook(url=receiver.url))
    time.sleep(0.3)

    shell.processes.kill(started.id, "HUP")  # a background process ignores it and ends on its own

    assert hook_state(shell, started.id).delivered
    assert json.loads(receiver.posts()[0]["body"])["signal"] is None


@pytest.mark.parametrize("tool, hidden", [("wget", ("curl",)), ("python3", ("curl", "wget"))])
def test_the_webhook_falls_back_to_wget_then_python3(
    shell, server, hooks, tmp_path, tool, hidden
):
    if tool == "wget" and "GNU Wget" not in wget_version():
        pytest.skip("GNU wget is not installed here (the sender skips any other wget)")
    server.interface.path_override = path_without(tmp_path, *hidden)
    receiver = hooks(statuses=[500, 200])
    started = shell.processes.start("exit 4", on_exit=ExitHook(url=receiver.url, secret=SECRET))

    state = hook_state(shell, started.id, attempts=2)

    assert state == HookState(delivered=True, status=200, attempts=2)
    assert f"tool={tool}" in _log(tmp_path, started.id)
    request = receiver.posts()[-1]
    sig = request["headers"]["x-krova-signature"]
    assert verify_krova_webhook(request["body"], sig, SECRET) == "valid"
    assert json.loads(request["body"])["exitCode"] == 4


def test_a_wget_that_is_not_gnu_wget_is_skipped(shell, server, hooks, tmp_path):
    version = wget_version()
    if not version or "GNU Wget" in version:
        pytest.skip("this machine has no non-GNU wget (BusyBox) to skip")
    server.interface.path_override = path_without(tmp_path, "curl")
    receiver = hooks()
    started = shell.processes.start("true", on_exit=ExitHook(url=receiver.url))

    assert hook_state(shell, started.id).delivered
    assert "tool=python3" in _log(tmp_path, started.id)


def test_curl_is_preferred_when_it_is_there(shell, hooks, tmp_path):
    if shutil.which("curl") is None:
        pytest.skip("curl is not installed here")
    receiver = hooks()
    started = shell.processes.start("true", on_exit=ExitHook(url=receiver.url))

    assert hook_state(shell, started.id).delivered
    assert "tool=curl" in _log(tmp_path, started.id)


def test_with_no_way_to_send_the_attempt_is_logged_and_given_up(shell, server, hooks, tmp_path):
    server.interface.path_override = path_without(tmp_path, "curl", "wget", "python3")
    started = shell.processes.start("true", on_exit=ExitHook(url=hooks().url))

    assert wait_for(lambda: "gave_up" in _log(tmp_path, started.id))

    assert "attempt=1 tool=none status=-" in _log(tmp_path, started.id)
    assert shell.processes.get(started.id).hook == HookState(False, None, 1)


def test_a_process_without_a_hook_has_no_hook_state(shell):
    started = shell.processes.start("true")
    shell.processes.wait(started.id, timeout=10)

    assert shell.processes.get(started.id).hook is None
    assert [p.hook for p in shell.processes.list()] == [None]


def test_list_shows_the_hook_state_of_each_process(shell, hooks):
    receiver = hooks()
    hooked = shell.processes.start("true", on_exit=ExitHook(url=receiver.url))
    plain = shell.processes.start("true")
    assert hook_state(shell, hooked.id).delivered

    listed = {info.id: info.hook for info in shell.processes.list()}

    assert listed == {hooked.id: HookState(True, 200, 1), plain.id: None}


def test_the_sender_script_is_the_one_node_ships_byte_for_byte():
    """node#114 embeds the same script; both SDKs pin its hash so neither can drift alone."""
    from krova._hook_script import HOOK_SENDER

    raw = HOOK_SENDER.encode("utf-8")

    assert len(raw) == 5499
    assert hashlib.sha256(raw).hexdigest() == (
        "5ef1931fb8fa904af26964ad00d4335ce25a0363dc92107c44786cc7d70f0e4b"
    )


def process_directory(server, process_id: str) -> Path:
    return server.home / ".krova" / "proc" / process_id


def test_the_secret_and_the_url_are_deleted_once_the_webhook_is_delivered(
    shell, server, hooks, tmp_path
):
    receiver = hooks()
    started = shell.processes.start("true", on_exit=ExitHook(url=receiver.url, secret=SECRET))
    directory = process_directory(server, started.id)

    assert hook_state(shell, started.id).delivered

    assert wait_for(lambda: not (directory / "hook.url").exists())
    names = sorted(entry.name for entry in directory.iterdir())
    assert "hook" not in names and "hook.body" not in names and "hook.msg" not in names
    assert "hook.log" in names
    assert shell.processes.get(started.id).hook == HookState(True, 200, 1)
    shell.processes.remove(started.id)  # nothing is left that a delivery still needs


def test_the_secret_and_the_url_are_deleted_when_the_webhook_gives_up(
    shell, server, hooks, tmp_path
):
    receiver = hooks(statuses=[500])
    started = shell.processes.start("true", on_exit=ExitHook(url=receiver.url, secret=SECRET))
    directory = process_directory(server, started.id)

    assert wait_for(lambda: "gave_up" in _log(tmp_path, started.id))

    assert wait_for(lambda: not (directory / "hook.url").exists())
    assert not (directory / "hook").exists()
    assert shell.processes.get(started.id).hook == HookState(False, 500, 3)


def test_a_missing_signing_tool_sends_nothing_and_logs_why(shell, server, hooks, tmp_path):
    server.interface.path_override = path_without(tmp_path, "sha256sum")
    receiver = hooks()
    started = shell.processes.start("true", on_exit=ExitHook(url=receiver.url, secret=SECRET))
    directory = process_directory(server, started.id)

    assert wait_for(lambda: "gave_up" in _log(tmp_path, started.id))

    lines = _log(tmp_path, started.id).splitlines()
    assert len(lines) == 2
    assert re.fullmatch(
        r"attempt=1 tool=none status=- at=\d+ reason=missing_sha256sum", lines[0]
    ), lines[0]
    assert re.fullmatch(r"gave_up at=\d+", lines[1])
    assert receiver.posts() == []
    assert shell.processes.get(started.id).hook == HookState(False, None, 1)
    assert wait_for(lambda: not (directory / "hook").exists())
    assert not (directory / "hook.url").exists()


def test_curl_runs_without_a_curlrc_and_without_url_globbing():
    from krova._hook_script import HOOK_SENDER

    assert "set -- -q -sS -g -o /dev/null" in HOOK_SENDER
    assert "GNU Wget" in HOOK_SENDER
    assert 'limit="timeout 12"' in HOOK_SENDER


def planted_killable(server, receiver):
    """A process directory whose wrapper is a stand-in sleeper, to run the kill script alone."""
    process_id = "p" + "0" * 11 + "1"
    directory = process_directory(server, process_id)
    directory.mkdir(parents=True, mode=0o700)
    fake = subprocess.Popen(
        # Not a lone command: some shells (BusyBox) exec it and lose the directory argument.
        ["sh", "-c", "sleep 60; true", "krova-proc", str(directory)],
        start_new_session=True,
    )
    (directory / "pid").write_text(f"{fake.pid}\n")
    (directory / "out").write_text("")
    (directory / "err").write_text("")
    (directory / "hook.url").write_text(receiver.url + "\n")
    (directory / "hook.log").write_text("")
    return process_id, directory, fake


@pytest.mark.parametrize("wrapper_gone", [True, False])
def test_kill_starts_the_sender_when_exit_appeared_but_the_wrapper_is_gone(
    server, hooks, wrapper_gone
):
    """If ``exit`` shows up some other way and nobody is left to send the webhook, ``kill`` does;
    while the wrapper is still there it is the wrapper's job, so ``kill`` stays out of it."""
    from krova._hook_script import HOOK_SENDER
    from krova.processes import _KILL

    receiver = hooks()
    process_id, directory, fake = planted_killable(server, receiver)
    # Stands in for the signal: the exit appears, and the wrapper dies with it or is still there.
    effect = f"command kill -9 {fake.pid}; " if wrapper_gone else ""
    stub = f'kill() {{ {effect}echo 137 > "$d/exit"; return 0; }}\n'
    arguments = [process_id, "KILL", "137", "1", HOOK_SENDER, "1 5 25"]
    try:
        subprocess.run(
            ["sh", "-c", stub + _KILL, "krova", *arguments],
            env={**os.environ, "HOME": str(server.home)},
            check=True,
            timeout=30,
        )
        if wrapper_gone:
            assert wait_for(lambda: receiver.posts()), "the sender was never started"
        else:
            time.sleep(1.5)
            assert receiver.posts() == []
    finally:
        fake.kill()
        fake.wait()


def test_kill_tries_the_group_in_each_form_the_shells_accept():
    from krova.processes import _KILL

    plain = _KILL.index('kill -s "$2" "-$p"')
    dashes = _KILL.index('kill -s "$2" -- "-$p"')
    bare = _KILL.index('kill -s "$2" "$p"')
    assert plain < dashes < bare


# ------------------------------------------- the command prelude, with real python3 programs

HANDLES_USR1 = """
import pathlib, signal, time
signal.signal(signal.SIGUSR1, lambda *a: pathlib.Path("seen").write_text("x"))
pathlib.Path("ready").write_text("")
while not pathlib.Path("stop").exists():
    time.sleep(0.1)
"""

HANDLES_TERM_SLOWLY = """
import pathlib, signal, sys, time
def handler(*a):
    pathlib.Path("seen").write_text("x")
    time.sleep(1)
    sys.exit(5)
signal.signal(signal.SIGTERM, handler)
pathlib.Path("ready").write_text("")
while True:
    time.sleep(0.1)
"""

IGNORES_TERM = """
import pathlib, signal, time
signal.signal(signal.SIGTERM, signal.SIG_IGN)
pathlib.Path("ready").write_text("")
while True:
    time.sleep(0.1)
"""

# A command with a second statement is never exec'd by dash, so the shell that runs it stays in
# the process group and takes the group's signal itself; a lone command may be exec'd.
PROGRAM_FORMS = ["python3 prog.py", "python3 prog.py; true", "python3 prog.py; exit $?"]


def run_program(shell, tmp_path, source, form, **options):
    (tmp_path / "prog.py").write_text(source)
    started = shell.processes.start(form, **options)
    assert wait_for(lambda: (tmp_path / "ready").exists()), "the program never started"
    return started


def test_the_command_prelude_is_the_one_node_ships_byte_for_byte():
    from krova._hook_script import COMMAND_PRELUDE
    from krova.processes import _WRAPPER

    assert COMMAND_PRELUDE.splitlines() == [
        "trap : USR1 USR2 ALRM PIPE ABRT FPE ILL SEGV",
        'trap "exit \\$?" TERM INT',
    ]
    assert hashlib.sha256(COMMAND_PRELUDE.encode("utf-8")).hexdigest() == (
        "513ce65bad1c2082868bab7705e335b1f1d3c8c4db7c5ec6b3382497369a4b0c"
    )
    assert f"pre='{COMMAND_PRELUDE}'" in _WRAPPER
    assert 'sh -c "$pre\n$2"' in _WRAPPER


@pytest.mark.parametrize("form", PROGRAM_FORMS)
def test_a_program_that_handles_usr1_stays_running_and_the_sdk_says_so(
    shell, hooks, tmp_path, form
):
    receiver = hooks()
    started = run_program(
        shell, tmp_path, HANDLES_USR1, form, on_exit=ExitHook(url=receiver.url)
    )

    shell.processes.kill(started.id, "USR1")

    assert wait_for(lambda: (tmp_path / "seen").exists()), "the program never got USR1"
    time.sleep(0.7)
    info = shell.processes.get(started.id)
    assert (info.running, info.exit_code) == (True, None)
    assert receiver.posts() == []
    (tmp_path / "stop").write_text("")
    assert hook_state(shell, started.id).delivered
    payload = json.loads(receiver.posts()[0]["body"])
    assert (payload["exitCode"], payload["signal"]) == (0, None)


@pytest.mark.parametrize("form", ["python3 prog.py", "python3 prog.py; exit $?"])
def test_a_program_that_handles_term_gracefully_is_waited_for_and_its_exit_code_reported(
    shell, hooks, tmp_path, form
):
    receiver = hooks()
    started = run_program(
        shell, tmp_path, HANDLES_TERM_SLOWLY, form, on_exit=ExitHook(url=receiver.url)
    )

    shell.processes.kill(started.id, "TERM")

    assert wait_for(lambda: (tmp_path / "seen").exists()), "the program never got TERM"
    assert shell.processes.get(started.id).running  # it is still shutting down
    assert hook_state(shell, started.id).delivered
    payload = json.loads(receiver.posts()[0]["body"])
    assert (payload["exitCode"], payload["signal"]) == (5, None)
    assert shell.processes.get(started.id).exit_code == 5


@pytest.mark.parametrize("form", PROGRAM_FORMS)
def test_a_program_that_ignores_term_keeps_running_until_kill_ends_it_with_137(
    shell, hooks, tmp_path, form
):
    receiver = hooks()
    started = run_program(shell, tmp_path, IGNORES_TERM, form, on_exit=ExitHook(url=receiver.url))

    shell.processes.kill(started.id, "TERM")

    time.sleep(1.0)
    assert shell.processes.get(started.id).running
    assert receiver.posts() == []
    shell.processes.kill(started.id, "KILL")
    assert hook_state(shell, started.id).delivered
    payload = json.loads(receiver.posts()[0]["body"])
    assert (payload["exitCode"], payload["signal"]) == (137, "KILL")


def test_term_stops_a_shell_sequence_after_the_current_step_with_143(shell, hooks, tmp_path):
    receiver = hooks()
    started = shell.processes.start(
        "sleep 300; touch after", on_exit=ExitHook(url=receiver.url)
    )
    time.sleep(0.5)

    shell.processes.kill(started.id, "TERM")

    assert hook_state(shell, started.id).delivered
    payload = json.loads(receiver.posts()[0]["body"])
    assert (payload["exitCode"], payload["signal"]) == (143, "TERM")
    assert not (tmp_path / "after").exists()


def test_a_program_that_exits_by_itself_reports_its_own_exit_code(shell, hooks, tmp_path):
    receiver = hooks()
    started = shell.processes.start(
        "python3 -c 'raise SystemExit(7)'; exit $?", on_exit=ExitHook(url=receiver.url)
    )

    assert hook_state(shell, started.id).delivered
    payload = json.loads(receiver.posts()[0]["body"])
    assert (payload["exitCode"], payload["signal"]) == (7, None)


@pytest.mark.parametrize(
    "url",
    [
        "https://user:pass@example.com/hook",
        "https://user@example.com/hook",
        "https://:secret@example.com/hook",
        "http://user:pass@localhost:8080/hook",
        "https://example.com@evil.example/hook",
    ],
)
def test_a_url_with_credentials_is_refused_before_anything_is_sent(shell, server, url):
    before = len(server.interface.commands)

    with pytest.raises(ValueError, match="url"):
        shell.processes.start("true", on_exit=ExitHook(url=url))
    assert len(server.interface.commands) == before


def plant_exited(tmp_path, log: str | None, exit_age: float = 1.0) -> Path:
    directory = tmp_path / ".krova" / "proc" / "pabcdef012345"
    directory.mkdir(parents=True)
    (directory / "pid").write_text("999999\n")
    (directory / "exit").write_text("0\n")
    stamp = time.time() - exit_age
    os.utime(directory / "exit", (stamp, stamp))
    if log is not None:
        (directory / "hook.log").write_text(log)
    return directory


def test_remove_refuses_while_the_webhook_is_still_being_delivered(shell, hooks):
    receiver = hooks(delay=2.0)
    started = shell.processes.start("true", on_exit=ExitHook(url=receiver.url))
    shell.processes.wait(started.id, timeout=10)
    assert wait_for(lambda: receiver.requests), "the sender never posted"

    with pytest.raises(ProcessError, match="webhook"):
        shell.processes.remove(started.id)
    assert shell.processes.get(started.id).running is False  # it has exited; only the hook is open

    assert hook_state(shell, started.id).delivered
    shell.processes.remove(started.id)
    with pytest.raises(ProcessError, match="no process"):
        shell.processes.get(started.id)


def test_remove_waits_out_the_retries_but_not_the_give_up(shell, hooks, tmp_path):
    receiver = hooks(statuses=[500])
    started = shell.processes.start("true", on_exit=ExitHook(url=receiver.url))

    assert wait_for(lambda: "gave_up" in _log(tmp_path, started.id))

    shell.processes.remove(started.id)  # given up: nothing left to deliver


@pytest.mark.parametrize(
    "log, exit_age, refused",
    [
        ("", 1, True),  # exited a moment ago, the sender has not logged yet
        ("attempt=1 tool=curl status=500 at=1\n", 1, True),  # retrying
        ("attempt=1 tool=curl status=204 at=1\n", 1, False),  # delivered
        ("attempt=3 tool=curl status=500 at=1\ngave_up at=2\n", 1, False),  # gave up
        ("attempt=1 tool=curl status=500 at=1\n", 600, False),  # the sender died long ago
        (None, 1, False),  # no webhook was asked for
    ],
)
def test_remove_decides_on_the_hook_log_and_ignores_a_sender_that_died(
    shell, tmp_path, log, exit_age, refused
):
    directory = plant_exited(tmp_path, log, exit_age)

    if refused:
        with pytest.raises(ProcessError, match="webhook"):
            shell.processes.remove("pabcdef012345")
        assert directory.exists()
    else:
        shell.processes.remove("pabcdef012345")
        assert not directory.exists()


def test_hook_is_none_for_a_directory_with_no_hook_log(shell, tmp_path):
    plant_exited(tmp_path, None)

    assert shell.processes.get("pabcdef012345").hook is None


def test_a_hook_that_has_not_fired_yet_reads_as_nothing_attempted(shell, hooks):
    receiver = hooks()
    started = shell.processes.start("sleep 300", on_exit=ExitHook(url=receiver.url))

    assert shell.processes.get(started.id).hook == HookState(False, None, 0)


def test_hook_state_is_read_from_the_log_another_sdk_wrote(shell, tmp_path):
    directory = tmp_path / ".krova" / "proc" / "pabcdef012345"
    directory.mkdir(parents=True)
    (directory / "pid").write_text("999999\n")
    (directory / "exit").write_text("0\n")
    (directory / "hook.log").write_text(
        "attempt=1 tool=curl status=502 at=1733300000\n"
        "attempt=2 tool=curl status=204 at=1733300001\n"
    )

    assert shell.processes.get("pabcdef012345").hook == HookState(True, 204, 2)


def test_the_hook_state_is_one_snapshot_of_the_log_while_the_sender_is_still_writing(
    shell, tmp_path
):
    """Attempts and status come from one read of ``hook.log``. Counting the lines in one pass and
    reading the last one in another pairs a status with the wrong count when the sender logs an
    attempt in between: an attempt-1 count with the status of attempt 2, which is how a retry that
    ends in a 200 once read as ``HookState(delivered=True, status=200, attempts=1)``. Here line n
    carries status 100 + n, so a consistent read always has status == 100 + attempts."""
    directory = plant_exited(tmp_path, "")
    log = directory / "hook.log"
    lines = 450
    writing = threading.Event()

    def sender():
        with log.open("a") as handle:
            writing.set()
            for n in range(1, lines + 1):
                handle.write(f"attempt={n} tool=curl status={100 + n} at=1\n")
                handle.flush()
                time.sleep(0.002)

    writer = threading.Thread(target=sender)
    writer.start()
    writing.wait()
    seen = []
    while writer.is_alive():
        state = shell.processes.get("pabcdef012345").hook
        if state is not None and state.attempts:
            seen.append((state.attempts, state.status))
    writer.join()

    assert len({attempts for attempts, _ in seen}) > 5, "the log was not read while it grew"
    assert [(a, s) for a, s in seen if s != 100 + a] == []


@pytest.mark.parametrize(
    "url",
    [
        "http://example.com/hook",
        "ftp://example.com/hook",
        "https://",
        "https:///path",
        "javascript:alert(1)",
        "https://example.com/ho ok",
        "https://example.com/hook\n",
        "",
        "https://example.com/" + "a" * 2100,
    ],
)
def test_only_https_urls_are_accepted_and_nothing_is_sent_otherwise(shell, server, url):
    before = len(server.interface.commands)

    with pytest.raises(ValueError, match="url"):
        shell.processes.start("true", on_exit=ExitHook(url=url))
    assert len(server.interface.commands) == before


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/hook?token=abc",
        "http://localhost:8080/hook",
        "http://127.0.0.1:9/hook",
        "https://127.0.0.1/hook",
    ],
)
def test_https_anywhere_and_http_only_for_loopback_are_accepted(shell, url):
    started = shell.processes.start("true", on_exit=ExitHook(url=url))

    assert shell.processes.get(started.id).hook is not None


@pytest.mark.parametrize(
    "given, stored",
    [
        ("http://127.1:9/hook", "http://127.0.0.1:9/hook"),
        ("http://0x7f.1:9/hook", "http://127.0.0.1:9/hook"),
        ("http://2130706433:9/hook", "http://127.0.0.1:9/hook"),
        ("http://0177.0.0.1/hook", "http://127.0.0.1/hook"),
        ("http://LOCALHOST:9/hook", "http://localhost:9/hook"),
        ("https://203.0.113.7:8443/h?x=1", "https://203.0.113.7:8443/h?x=1"),
        ("https://0xcb.0.113.7/h", "https://203.0.113.7/h"),
    ],
)
def test_an_ipv4_spelling_is_normalized_the_way_a_url_parser_does_as_in_node(
    shell, tmp_path, given, stored
):
    """Node reads the URL with ``new URL`` and keeps its ``href``, so ``http://127.1/`` is loopback
    there; Python accepts exactly the same spellings and stores the same canonical host."""
    started = shell.processes.start("sleep 30", on_exit=ExitHook(url=given))

    saved = (tmp_path / ".krova" / "proc" / started.id / "hook.url").read_text().strip()
    assert saved == stored


@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.2/hook",  # another loopback address: http is only for 127.0.0.1, localhost
        "http://127.1.1/hook",  # 127.1.0.1, not 127.0.0.1
        "http://[::1]/hook",
        "http://localhost./hook",
        "http://example.com@127.0.0.1/hook",
        "http://0x7f.1.2.3.4/hook",
        "http://256.0.0.1/hook",
    ],
)
def test_http_is_refused_unless_the_host_is_exactly_localhost_or_127_0_0_1(shell, server, url):
    before = len(server.interface.commands)

    with pytest.raises(ValueError, match="url"):
        shell.processes.start("true", on_exit=ExitHook(url=url))
    assert len(server.interface.commands) == before


def test_a_bad_secret_or_hook_is_refused_before_sending(shell, server):
    before = len(server.interface.commands)

    for bad in (
        ExitHook(url="https://example.com/h", secret=""),
        ExitHook(url="https://example.com/h", secret="a\x00b"),
        ExitHook(url="https://example.com/h", secret="x" * 5000),
        {"url": "https://example.com/h", "secrt": "typo"},
        "https://example.com/h",
    ):
        with pytest.raises((ValueError, TypeError)):
            shell.processes.start("true", on_exit=bad)  # type: ignore[arg-type]
    assert len(server.interface.commands) == before


def test_a_secret_with_newlines_and_binary_survives_the_trip(shell, hooks):
    receiver = hooks()
    secret = "line one\nline two\ttab é€"
    started = shell.processes.start("true", on_exit=ExitHook(url=receiver.url, secret=secret))

    assert hook_state(shell, started.id).delivered
    request = receiver.posts()[0]
    sig = request["headers"]["x-krova-signature"]
    assert verify_krova_webhook(request["body"], sig, secret) == "valid"


# ---------------------------------------------------------------- W2: wait until a port is up

LISTENER = (
    "sleep {delay}; exec python3 -c "
    "'import socket,time; s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);"
    ' s.bind(("{bind}",{port})); s.listen(); time.sleep(300)\''
)


def test_start_returns_only_once_something_listens_on_the_port(shell):
    port = free_port()
    began = time.monotonic()

    started = shell.processes.start(
        LISTENER.format(delay=1.2, bind="127.0.0.1", port=port),
        wait_for_port=PortWait(port=port, timeout=20),
    )

    assert time.monotonic() - began >= 1.0
    with socket.create_connection(("127.0.0.1", port), timeout=2):
        pass
    assert shell.processes.get(started.id).running


def test_start_with_a_real_http_server_and_the_int_shorthand(shell, tmp_path):
    port = free_port()
    started = shell.processes.start(
        f"exec python3 -m http.server {port} --bind 127.0.0.1", wait_for_port=port
    )

    with socket.create_connection(("127.0.0.1", port), timeout=2):
        pass
    assert shell.processes.get(started.id).running


def test_start_accepts_the_port_wait_as_a_mapping(shell):
    port = free_port()

    shell.processes.start(
        LISTENER.format(delay=0, bind="127.0.0.1", port=port),
        wait_for_port={"port": port, "host": "127.0.0.1", "timeout": 20},
    )


def test_the_standalone_wait_resolves_for_a_process_started_elsewhere(shell):
    port = free_port()
    shell.processes.start(LISTENER.format(delay=1.0, bind="0.0.0.0", port=port))

    assert shell.processes.wait_for_port(port, timeout=20) is None


def test_the_wait_polls_inside_one_remote_script(shell, server):
    port = free_port()
    shell.processes.start(LISTENER.format(delay=1.5, bind="127.0.0.1", port=port))
    before = len(server.interface.commands)

    shell.processes.wait_for_port(port, timeout=20)

    assert len(server.interface.commands) == before + 1


def test_a_port_that_never_opens_times_out_and_leaves_the_process_alone(shell):
    started = shell.processes.start("sleep 300")

    with pytest.raises(PortWaitTimeout) as caught:
        shell.processes.wait_for_port(free_port(), timeout=1)

    assert (caught.value.exited, caught.value.process_id) == (False, None)
    assert shell.processes.get(started.id).running


def test_start_times_out_with_the_process_id_and_leaves_it_running(shell):
    port = free_port()

    with pytest.raises(PortWaitTimeout) as caught:
        shell.processes.start("sleep 300", wait_for_port=PortWait(port=port, timeout=1))

    error = caught.value
    assert (error.port, error.timeout, error.exited) == (port, 1, False)
    assert error.process_id is not None
    assert shell.processes.get(error.process_id).running


def test_start_rejects_early_with_the_exit_code_and_stderr_when_the_process_exits(shell):
    began = time.monotonic()

    with pytest.raises(PortWaitTimeout) as caught:
        shell.processes.start(
            "echo boom >&2; exit 7", wait_for_port=PortWait(port=free_port(), timeout=30)
        )

    error = caught.value
    assert time.monotonic() - began < 10
    assert (error.exited, error.exit_code) == (True, 7)
    assert "boom" in error.stderr
    assert error.process_id is not None


def test_only_the_last_4_kb_of_stderr_comes_back(shell):
    command = "i=0; while [ $i -lt 600 ]; do echo line-$i-0123456789 >&2; i=$((i+1)); done; exit 2"

    with pytest.raises(PortWaitTimeout) as caught:
        shell.processes.start(command, wait_for_port=PortWait(port=free_port(), timeout=30))

    stderr = caught.value.stderr
    assert len(stderr.encode()) <= 4096
    assert "line-599-0123456789" in stderr and "line-0-0123456789" not in stderr


@pytest.mark.parametrize("port", [0, -1, 65536, 80.5, "80", True, None])
def test_the_port_is_validated_before_anything_is_sent(shell, server, port):
    before = len(server.interface.commands)

    with pytest.raises(ValueError, match="port"):
        shell.processes.wait_for_port(port)  # type: ignore[arg-type]
    if port is not None:  # None means "do not wait" for start
        with pytest.raises(ValueError, match="port"):
            shell.processes.start("true", wait_for_port=port)  # type: ignore[arg-type]
    assert len(server.interface.commands) == before


def test_an_ssh_timeout_during_the_wait_surfaces_as_port_wait_timeout():
    from types import SimpleNamespace

    from krova import RunTimeoutError
    from krova.processes import CubeProcesses

    def run(command, timeout=None, **kwargs):
        raise RunTimeoutError("The command did not finish within 31s", timeout=31.0)

    processes = CubeProcesses(SimpleNamespace(run=run))  # type: ignore[arg-type]

    with pytest.raises(PortWaitTimeout) as caught:
        processes.wait_for_port(8080, timeout=1)
    assert (caught.value.port, caught.value.timeout, caught.value.exited) == (8080, 1, False)

    with pytest.raises(PortWaitTimeout) as caught:
        processes._wait_port(8080, "127.0.0.1", 1.0, "pabcdef012345")
    assert caught.value.process_id == "pabcdef012345"


def test_the_poll_pause_falls_back_to_a_whole_second_like_node():
    from krova.processes import _PORTWAIT

    assert "sleep 0.25 || sleep 1" in _PORTWAIT


def test_a_listener_on_ipv6_loopback_only_counts_for_127_0_0_1(shell):
    port = free_port()
    shell.processes.start(
        "exec python3 -c 'import socket,time; s=socket.socket(socket.AF_INET6); "
        f's.bind(("::1",{port})); s.listen(); time.sleep(300)\''
    )
    time.sleep(0.5)

    assert shell.processes.wait_for_port(port, host="127.0.0.1", timeout=10) is None
    with pytest.raises(PortWaitTimeout):
        shell.processes.wait_for_port(port, host="203.0.113.9", timeout=1)


@pytest.mark.parametrize("bad", ["127.00.0.1", "01.2.3.4", "1.2.3.04", "1.2.3.00", "127.0.0.001"])
def test_an_octet_with_a_leading_zero_is_refused_as_node_does(shell, bad):
    with pytest.raises(ValueError, match="host"):
        shell.processes.wait_for_port(80, host=bad)


@pytest.mark.parametrize("bad", ["::1", "no host", "1.2.3", "a;b", "", "1.2.3.4.5", "999.1.1.1"])
def test_a_host_that_is_not_an_ipv4_address_or_localhost_is_refused(shell, bad):
    with pytest.raises(ValueError, match="host"):
        shell.processes.wait_for_port(80, host=bad)


def test_a_listener_on_another_loopback_address_does_not_satisfy_127_0_0_1(shell):
    port = free_port()
    shell.processes.start(LISTENER.format(delay=0, bind="127.0.0.2", port=port))
    time.sleep(0.5)

    with pytest.raises(PortWaitTimeout):
        shell.processes.wait_for_port(port, host="127.0.0.1", timeout=1)
    assert shell.processes.wait_for_port(port, host="127.0.0.2", timeout=5) is None


def test_a_listener_on_all_addresses_satisfies_any_host(shell):
    port = free_port()
    shell.processes.start(LISTENER.format(delay=0, bind="0.0.0.0", port=port))

    assert shell.processes.wait_for_port(port, host="127.0.0.1", timeout=10) is None
    assert shell.processes.wait_for_port(port, host="localhost", timeout=10) is None


@pytest.mark.parametrize("timeout", [0, -1, "5", None, True, float("nan")])
def test_a_bad_timeout_is_refused(shell, timeout):
    with pytest.raises(ValueError, match="timeout"):
        shell.processes.wait_for_port(80, timeout=timeout)  # type: ignore[arg-type]


def _log(tmp_path: Path, process_id: str) -> str:
    path = tmp_path / ".krova" / "proc" / process_id / "hook.log"
    return path.read_text() if path.exists() else ""
