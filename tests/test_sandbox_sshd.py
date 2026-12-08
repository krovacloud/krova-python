"""The same flow against a real OpenSSH ``sshd`` and its real login shell, so what the test server
could hide (end of file on stdin, exit statuses, quoting by a real shell, what ``ps`` shows) is
checked. Skipped when this machine has no ``sshd`` or no ``ps``."""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import threading
import time

import pytest
from sandbox_fixture import SandboxFixture, start_sandbox_fixture
from sshd_helper import SSHD, start_sshd, tools_missing

from krova import sandbox_down, sandbox_up
from krova.sandbox import validate_spec

pytestmark = pytest.mark.skipif(
    SSHD is None or shutil.which("ps") is None or bool(tools_missing()),
    reason="needs sshd, ps and the usual coreutils",
)

SECRET = "real-sshd-secret-VALUE-5d1e"


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    root = tmp_path_factory.mktemp("sshd")
    home = tmp_path_factory.mktemp("home")
    sshd = start_sshd(root, home=home)
    if sshd is None:
        pytest.skip("sshd did not start")
    host_type, host_blob = sshd.host_key_line.split()
    fx = start_sandbox_fixture(
        home,
        real={
            "private_key": sshd.client_key_text,
            "ssh": {
                "host": "127.0.0.1",
                "port": sshd.port,
                "user": sshd.user,
                "hostKeys": [{"type": host_type, "key": host_blob}],
            },
        },
    )
    try:
        yield fx, home
    finally:
        fx.close()
        sshd.stop()


def spec(**extra):
    return validate_spec({"version": 1, "name": "real", **extra}).spec


def up(fx: SandboxFixture, spec_, **options):
    return sandbox_up(
        fx.client,
        spec_,
        private_key=fx.private_key,
        poll_interval=0.02,
        ssh_retry=0.05,
        **options,
    )


def test_writes_the_secret_at_0600_owned_by_the_login_user_and_keeps_it_out_of_the_process_list(
    world,
):
    fx, home = world
    seen: list[str] = []
    polling = threading.Event()

    def poll() -> None:
        while not polling.is_set():
            seen.append(
                subprocess.run(["ps", "-eo", "args"], capture_output=True, text=True).stdout
            )
            time.sleep(0.1)

    thread = threading.Thread(target=poll, daemon=True)
    thread.start()
    try:
        result = up(
            fx,
            spec(
                env={"APP": "one"},
                secrets=["TOKEN"],
                create='printf %s "$TOKEN" | wc -c > "$HOME/token.len"',
                # Long enough for the polling above to look at the Cube's process list.
                start="sleep 2",
                ready='test "$(cat "$HOME/token.len")" -gt 10',
            ),
            secret_values={"TOKEN": SECRET},
        )
    finally:
        polling.set()
        thread.join()

    assert result.created is True
    secrets_file = home / ".krova" / "secrets.env"
    assert secrets_file.read_text() == f"TOKEN='{SECRET}'\n"
    status = secrets_file.stat()
    assert stat.S_IMODE(status.st_mode) == 0o600 and status.st_uid == os.getuid()
    assert (home / ".krova" / "env").read_text() == "APP='one'\n"
    assert len(seen) > 5, "the process list was sampled while the sandbox came up"
    assert all(SECRET not in snapshot for snapshot in seen), "the secret appeared in a process list"
    assert all(SECRET not in f"{r.url}{r.body}" for r in fx.requests)


def test_running_it_again_finds_the_cube_and_down_deletes_it(world):
    fx, home = world

    again = up(fx, spec(start='echo s >> "$HOME/start.count"'))

    assert again.created is False and len(fx.cubes) == 1
    assert (home / "start.count").read_text() == "s\n"
    assert sandbox_down(fx.client, "real", private_key=fx.private_key).found == 1
