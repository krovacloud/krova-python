"""The parts that need a real OpenSSH server: the SSH ``signal`` request behind ``spawn(...).kill``,
the ``exit-signal`` report behind ``wait()``, and background processes surviving a dropped
connection. The tests start ``sshd`` on a loopback port as the current user, with a throwaway host
key, and skip when ``sshd`` is not installed or will not start."""

from __future__ import annotations

import getpass
import os
import shutil
import socket
import subprocess
import time

import pytest
from exec_server import ed25519_pair

import krova.shell as shell_module
from krova.shell import ExitStatus

SSHD = shutil.which("sshd") or ("/usr/sbin/sshd" if os.path.exists("/usr/sbin/sshd") else None)

pytestmark = pytest.mark.skipif(
    SSHD is None or shutil.which("setsid") is None,
    reason="needs sshd and setsid, as on a Cube",
)


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(scope="module")
def sshd(tmp_path_factory):
    root = tmp_path_factory.mktemp("sshd")
    client_text, client_key = ed25519_pair()
    host_text, host_key = ed25519_pair()
    (root / "host_key").write_text(host_text)
    (root / "host_key").chmod(0o600)
    (root / "authorized_keys").write_text(f"{client_key.get_name()} {client_key.get_base64()}\n")
    port = free_port()
    (root / "sshd_config").write_text(
        "\n".join(
            [
                f"Port {port}",
                "ListenAddress 127.0.0.1",
                f"HostKey {root / 'host_key'}",
                f"AuthorizedKeysFile {root / 'authorized_keys'}",
                "PasswordAuthentication no",
                "KbdInteractiveAuthentication no",
                "UsePAM no",
                "StrictModes no",
                f"PidFile {root / 'sshd.pid'}",
                "LogLevel ERROR",
                "",
            ]
        )
    )
    proc = subprocess.Popen(
        [SSHD, "-D", "-e", "-f", str(root / "sshd_config")],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )

    def connect():
        return shell_module.open_shell(
            host="127.0.0.1",
            port=port,
            user=getpass.getuser(),
            host_keys=[f"{host_key.get_name()} {host_key.get_base64()}"],
            private_key=client_text,
            timeout=10,
        )

    try:
        deadline = time.monotonic() + 10
        trial = None
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                reason = proc.stderr.read().decode(errors="replace").strip()
                pytest.skip(f"sshd did not start: {reason}")
            try:
                trial = connect()
                break
            except Exception as error:
                last = error
                time.sleep(0.2)
        if trial is None:
            pytest.skip(f"could not log in to the test sshd: {last!r}")
        trial.close()
        yield connect
    finally:
        proc.terminate()
        proc.wait(10)


@pytest.fixture
def shell(sshd):
    with sshd() as shell:
        yield shell


def test_kill_ends_the_process_and_wait_reports_the_signal(shell):
    proc = shell.spawn("exec sleep 300")
    time.sleep(0.5)

    proc.kill()

    assert proc.wait(timeout=10) == ExitStatus(exit_code=-1, signal="TERM")


def test_kill_takes_a_signal_name_in_any_case_with_or_without_sig(shell):
    proc = shell.spawn("exec sleep 300")
    time.sleep(0.5)

    proc.kill("sigkill")

    assert proc.wait(timeout=10) == ExitStatus(exit_code=-1, signal="KILL")


def test_a_normal_exit_has_no_signal_and_kill_afterwards_does_nothing(shell):
    proc = shell.spawn("exit 6")

    assert proc.wait(timeout=10) == ExitStatus(exit_code=6, signal=None)
    proc.kill()


def test_run_streams_chunks_over_real_ssh(shell):
    chunks: list[str] = []

    result = shell.run("echo a; sleep 0.3; echo b", on_stdout=chunks.append)

    assert chunks == ["a\n", "b\n"] and result.stdout == "a\nb\n"


def test_a_background_process_outlives_the_connection_that_started_it(sshd):
    first = sshd()
    started = first.processes.start("printf one; sleep 1; printf two; sleep 300", name="survivor")
    time.sleep(0.5)
    first.close()  # the connection drops while the process is mid-run

    with sshd() as second:
        try:
            info = second.processes.get(started.id)
            assert (info.running, info.name, info.pid) == (True, "survivor", started.pid)
            resumed = second.processes.logs(started.id, offset=3, follow=True)
            seen = b""
            for piece in resumed:
                seen += piece.data
                if seen == b"two":
                    break
            assert seen == b"two"
        finally:
            second.processes.kill(started.id)
            assert second.processes.wait(started.id, timeout=10).exit_code == 143
            second.processes.remove(started.id)
            assert second.processes.list() == []
