"""SSH keepalive: a Cube that stops answering ends a running command instead of hanging it."""

from __future__ import annotations

import select
import socket
import threading
import time

import httpx
import pytest
from exec_server import ed25519_pair
from test_shell import FakeChannel, LoopbackServer, fake_shell, host_key_of

import krova.shell as shell_module
from krova import Krova, RunResult


class FreezableProxy:
    """A TCP relay to the loopback server that can go silent without closing anything, which is
    what a frozen Cube or a network that went away looks like from this side."""

    def __init__(self, upstream_port: int) -> None:
        self.upstream_port = upstream_port
        self.frozen = threading.Event()
        self.sock = socket.socket()
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(4)
        self.port = self.sock.getsockname()[1]
        self.pairs: list[socket.socket] = []
        threading.Thread(target=self._accept, daemon=True).start()

    def _accept(self) -> None:
        while True:
            try:
                client, _ = self.sock.accept()
            except OSError:
                return
            upstream = socket.create_connection(("127.0.0.1", self.upstream_port))
            self.pairs += [client, upstream]
            threading.Thread(target=self._pump, args=(client, upstream), daemon=True).start()
            threading.Thread(target=self._pump, args=(upstream, client), daemon=True).start()

    def _pump(self, source: socket.socket, sink: socket.socket) -> None:
        while True:
            if self.frozen.is_set():
                time.sleep(0.01)
                continue
            try:
                ready, _, _ = select.select([source], [], [], 0.05)
                if not ready or self.frozen.is_set():
                    continue
                data = source.recv(4096)
                if not data:
                    return
                sink.sendall(data)
            except (OSError, ValueError):  # the other side or close() shut the socket
                return

    def close(self) -> None:
        self.sock.close()
        for sock in self.pairs:
            sock.close()


@pytest.fixture
def loopback():
    client_text, client_key = ed25519_pair()
    _, host_key = ed25519_pair()
    server = LoopbackServer(host_key, client_key)
    from types import SimpleNamespace

    yield SimpleNamespace(server=server, client_text=client_text, host_key=host_key)
    server.close()


@pytest.fixture
def proxy(loopback):
    relay = FreezableProxy(loopback.server.port)
    yield relay
    relay.close()


def open_through(loopback, proxy, **kwargs):
    return shell_module.open_shell(
        host="127.0.0.1",
        port=proxy.port,
        user="root",
        host_keys=[host_key_of(loopback.host_key)],
        private_key=loopback.client_text,
        timeout=10,
        **kwargs,
    )


def run_in_thread(shell, command):
    box: dict = {}

    def target():
        try:
            box["result"] = shell.run(command)
        except BaseException as error:
            box["error"] = error

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    return thread, box


def test_a_run_with_no_timeout_on_a_frozen_cube_ends_as_connection_lost(loopback, proxy):
    shell = open_through(loopback, proxy, keepalive_interval=0.1)
    thread, box = run_in_thread(shell, "hang")
    time.sleep(0.3)
    assert thread.is_alive()  # the command is running and the server is answering keepalives

    proxy.frozen.set()
    thread.join(10)

    assert not thread.is_alive(), "run() hung on a frozen Cube"
    result = box["result"]
    assert (result.exit_code, result.connection_lost) == (-1, True)


def test_a_connection_that_keeps_answering_is_not_dropped(loopback, proxy):
    with open_through(loopback, proxy, keepalive_interval=0.05) as shell:
        time.sleep(0.6)  # a dozen keepalives, all answered

        result = shell.run("x")

    assert (result.stdout, result.exit_code, result.connection_lost) == ("out:x", 7, False)


def test_a_few_slow_answers_do_not_drop_the_connection(loopback, proxy):
    """Two silent intervals in a row are under the limit of three."""
    with open_through(loopback, proxy, keepalive_interval=0.2) as shell:
        proxy.frozen.set()
        time.sleep(0.3)
        proxy.frozen.clear()
        time.sleep(0.5)

        assert shell.run("x").exit_code == 7


def test_keepalive_interval_zero_sends_none(loopback, proxy):
    shell = open_through(loopback, proxy, keepalive_interval=0)
    try:
        assert not [t for t in threading.enumerate() if t.name == "krova-ssh-keepalive"]
    finally:
        shell.close()


def test_the_default_is_ten_seconds(loopback, proxy):
    shell = open_through(loopback, proxy)
    try:
        assert shell_module.DEFAULT_KEEPALIVE_INTERVAL == 10.0
        assert [t for t in threading.enumerate() if t.name == "krova-ssh-keepalive"]
    finally:
        shell.close()


def test_closing_the_shell_stops_the_keepalive_thread(loopback, proxy):
    shell = open_through(loopback, proxy, keepalive_interval=30)
    shell.close()

    deadline = time.monotonic() + 2
    while time.monotonic() < deadline:
        if not [t for t in threading.enumerate() if t.name == "krova-ssh-keepalive"]:
            break
        time.sleep(0.02)

    assert not [t for t in threading.enumerate() if t.name == "krova-ssh-keepalive"]


@pytest.mark.parametrize("bad", [-1, float("nan"), float("inf"), True, "10"])
def test_a_bad_interval_is_refused_before_anything_connects(bad):
    with pytest.raises(ValueError, match="keepalive_interval"):
        shell_module.open_shell(
            host="127.0.0.1",
            port=1,
            user="root",
            host_keys=["ssh-ed25519 AAAA"],
            private_key="x",
            keepalive_interval=bad,
        )


def test_cubes_connect_passes_the_interval_on(loopback, monkeypatch):
    seen = {}

    def fake_open_shell(**kwargs):
        seen.update(kwargs)
        return "shell"

    monkeypatch.setattr("krova.cubes.open_shell", fake_open_shell)
    body = {"host": "127.0.0.1", "port": 22, "user": "root", "hostKeys": []}
    client = Krova(
        api_key="kro_test",
        space_id="spc_1",
        transport=httpx.MockTransport(lambda request: httpx.Response(200, json=body)),
    )

    client.cubes.connect("cub_1", private_key="k", keepalive_interval=3.5)
    assert seen["keepalive_interval"] == 3.5
    client.cubes.connect("cub_1", private_key="k")
    assert seen["keepalive_interval"] == 10.0


# connection_lost on a run, with a mocked channel ------------------------------------------------


def test_a_command_that_exits_normally_is_not_connection_lost():
    result = fake_shell(FakeChannel(status=3)).run("x")

    assert (result.exit_code, result.connection_lost) == (3, False)


def test_a_channel_that_closed_with_no_status_and_no_signal_is_connection_lost():
    result = fake_shell(FakeChannel(status=-1)).run("x")

    assert (result.exit_code, result.connection_lost) == (-1, True)


def test_a_command_killed_by_a_signal_is_not_connection_lost():
    chan = FakeChannel(status=-1)
    chan.krova_exit_signal = "KILL"
    result = fake_shell(chan).run("x")

    assert (result.exit_code, result.connection_lost) == (-1, False)


def test_run_result_compares_equal_to_the_old_three_field_form_when_the_connection_held():
    assert RunResult(stdout="a", stderr="b", exit_code=0) == RunResult("a", "b", 0, False)
