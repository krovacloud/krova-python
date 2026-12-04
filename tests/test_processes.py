"""Background processes: ``shell.processes``. Commands run in a real /bin/sh behind a real SSH
server (tests/exec_server.py) whose HOME is a temp directory. They need ``setsid`` and ``nohup``,
which the Cubes have; the tests skip where the machine running them does not (macOS)."""

from __future__ import annotations

import os
import re
import shutil
import signal
import stat
import time
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from exec_server import ExecServer

from krova import ProcessError, RunTimeoutError
from krova.processes import CubeProcesses, ProcessInfo

pytestmark = pytest.mark.skipif(
    shutil.which("setsid") is None or shutil.which("nohup") is None,
    reason="needs setsid and nohup, which Cubes have",
)

ID = re.compile(r"[a-z0-9][a-z0-9-]{0,62}")


@pytest.fixture
def server(tmp_path):
    server = ExecServer(tmp_path)
    yield server
    server.close()


@pytest.fixture
def shell(server):
    with server.connect() as shell:
        yield shell
    # Stop anything a test left running.
    for pid_file in server.home.glob(".krova/proc/*/pid"):
        try:
            os.killpg(int(pid_file.read_text()), signal.SIGKILL)
        except (OSError, ValueError):
            pass


def wait_for(predicate, timeout=10.0):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if predicate():
            return True
        time.sleep(0.05)
    return False


# ---------------------------------------------------------------- start


def test_start_returns_a_generated_id_and_the_pid_and_runs_in_the_background(shell, tmp_path):
    started = shell.processes.start("sleep 30")

    assert ID.fullmatch(started.id)
    assert started.pid > 1
    info = shell.processes.get(started.id)
    assert (info.running, info.exit_code, info.pid) == (True, None, started.pid)


def test_start_writes_out_err_pid_and_exit_files_in_a_private_directory(shell, tmp_path):
    started = shell.processes.start("printf out; printf err >&2; exit 5")
    shell.processes.wait(started.id, timeout=10)

    directory = tmp_path / ".krova" / "proc" / started.id
    assert stat.S_IMODE(directory.stat().st_mode) == 0o700
    assert (directory / "out").read_text() == "out"
    assert (directory / "err").read_text() == "err"
    assert (directory / "exit").read_text().strip() == "5"
    assert (directory / "pid").read_text().strip() == str(started.pid)


def test_start_ids_are_unique(shell):
    ids = {shell.processes.start("true").id for _ in range(5)}

    assert len(ids) == 5


def test_start_quotes_a_list_command(shell, tmp_path):
    started = shell.processes.start(["printf", "%s", "$(touch pwned); a b"])
    shell.processes.wait(started.id, timeout=10)

    assert shell.processes.logs(started.id).text == "$(touch pwned); a b"
    assert not (tmp_path / "pwned").exists()


def test_start_applies_cwd_and_env(shell, tmp_path):
    (tmp_path / "work").mkdir()
    started = shell.processes.start(
        "printf '%s:%s' \"$PWD\" \"$X\"", cwd="work", env={"X": "1;$(id)"}
    )
    shell.processes.wait(started.id, timeout=10)

    assert shell.processes.logs(started.id).text == f"{tmp_path / 'work'}:1;$(id)"


def test_start_keeps_a_name_with_odd_characters_and_a_failing_command_is_an_exit_code(shell):
    started = shell.processes.start("exit 9", name="nightly job: it's $HOME")

    info = shell.processes.wait(started.id, timeout=10)

    assert (info.name, info.running, info.exit_code) == ("nightly job: it's $HOME", False, 9)


def test_start_does_not_give_the_process_the_ssh_channel(shell):
    # If the process held the channel open, start would not return until it ended.
    began = time.monotonic()
    shell.processes.start("sleep 30")

    assert time.monotonic() - began < 5


@pytest.mark.parametrize("bad", ["", "a\nb", "a\x00b", "x" * 201, "tab\there"])
def test_start_refuses_a_bad_name(shell, server, bad):
    before = len(server.interface.commands)

    with pytest.raises(ValueError, match="name"):
        shell.processes.start("true", name=bad)
    assert len(server.interface.commands) == before


def test_start_refuses_a_bad_command_before_sending(shell, server):
    before = len(server.interface.commands)

    with pytest.raises(ValueError):
        shell.processes.start("  ")
    with pytest.raises(ValueError):
        shell.processes.start("true", env={"bad name": "x"})
    assert len(server.interface.commands) == before


# ---------------------------------------------------------------- list, get, wait


def test_list_reports_running_and_finished_processes_with_name_and_start_time(shell):
    before = datetime.now(UTC).replace(microsecond=0)
    done = shell.processes.start("exit 3", name="quick")
    live = shell.processes.start("sleep 30")
    shell.processes.wait(done.id, timeout=10)

    listed = {info.id: info for info in shell.processes.list()}

    assert set(listed) == {done.id, live.id}
    assert isinstance(listed[done.id], ProcessInfo)
    assert (listed[done.id].name, listed[done.id].running, listed[done.id].exit_code) == (
        "quick",
        False,
        3,
    )
    assert (listed[live.id].name, listed[live.id].running, listed[live.id].exit_code) == (
        None,
        True,
        None,
    )
    for info in listed.values():
        assert info.started_at.tzinfo is not None
        assert before <= info.started_at <= datetime.now(UTC)


def test_list_is_empty_when_nothing_was_started(shell):
    assert shell.processes.list() == []


def test_wait_returns_when_the_process_exits(shell):
    started = shell.processes.start("sleep 0.5; exit 2")

    info = shell.processes.wait(started.id, timeout=10)

    assert (info.running, info.exit_code) == (False, 2)


def test_wait_times_out_and_leaves_the_process_running(shell):
    started = shell.processes.start("sleep 30")

    with pytest.raises(RunTimeoutError):
        shell.processes.wait(started.id, timeout=0.6)

    assert shell.processes.get(started.id).running


def test_get_an_unknown_id_raises(shell):
    with pytest.raises(ProcessError, match="no process"):
        shell.processes.get("nope")


# ---------------------------------------------------------------- logs


def test_logs_read_from_a_byte_offset_so_a_dropped_client_can_resume(shell):
    started = shell.processes.start("printf 'héllo wörld'")
    shell.processes.wait(started.id, timeout=10)
    whole = "héllo wörld".encode()

    first = shell.processes.logs(started.id)
    assert (first.data, first.offset) == (whole, len(whole))
    assert first.text == "héllo wörld"

    rest = shell.processes.logs(started.id, offset=6)
    assert (rest.data, rest.offset) == (whole[6:], len(whole))

    nothing = shell.processes.logs(started.id, offset=len(whole))
    assert (nothing.data, nothing.offset) == (b"", len(whole))


def test_logs_read_stderr_and_arbitrary_bytes(shell):
    started = shell.processes.start(r"printf '\377\000z' >&2")
    shell.processes.wait(started.id, timeout=10)

    assert shell.processes.logs(started.id, stream="err").data == b"\xff\x00z"
    assert shell.processes.logs(started.id, stream="out").data == b""


def test_logs_follow_streams_until_the_process_exits(shell):
    started = shell.processes.start("printf one; sleep 1; printf two; sleep 1; printf three")

    pieces = list(shell.processes.logs(started.id, follow=True))

    assert b"".join(piece.data for piece in pieces) == b"onetwothree"
    assert pieces[-1].offset == len(b"onetwothree")
    assert len(pieces) >= 2, "output must arrive while the process runs"
    assert not shell.processes.get(started.id).running


def test_logs_follow_resumes_from_an_offset(shell):
    started = shell.processes.start("printf abc; sleep 0.5; printf def")

    pieces = list(shell.processes.logs(started.id, offset=2, follow=True))

    assert b"".join(piece.data for piece in pieces) == b"cdef"


def test_logs_follow_of_a_finished_process_returns_what_is_left_and_stops(shell):
    started = shell.processes.start("printf done")
    shell.processes.wait(started.id, timeout=10)

    pieces = list(shell.processes.logs(started.id, follow=True))

    assert b"".join(piece.data for piece in pieces) == b"done"


def test_logs_stop_following_when_the_process_is_killed(shell):
    started = shell.processes.start("printf up; sleep 30")
    assert wait_for(lambda: shell.processes.logs(started.id).data == b"up")

    shell.processes.kill(started.id, "KILL")

    assert b"".join(piece.data for piece in shell.processes.logs(started.id, follow=True)) == b"up"


def test_logs_refuse_a_bad_stream_or_offset_before_sending(shell, server):
    started = shell.processes.start("true")
    before = len(server.interface.commands)

    with pytest.raises(ValueError, match="stream"):
        shell.processes.logs(started.id, stream="both")  # type: ignore[arg-type]
    for offset in (-1, 1.5, True, "0"):
        with pytest.raises(ValueError, match="offset"):
            shell.processes.logs(started.id, offset=offset)  # type: ignore[arg-type]
    assert len(server.interface.commands) == before


# ---------------------------------------------------------------- kill and remove


def alive(pid: int) -> bool:
    try:
        state = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[0]
    except OSError:
        return False
    return state != "Z"  # a zombie has died; nothing has reaped it yet


def test_kill_stops_the_whole_process_group_and_records_the_exit(shell, tmp_path):
    child_file = tmp_path / "child.pid"
    started = shell.processes.start("sleep 300 & echo $! > child.pid; wait")
    assert wait_for(lambda: child_file.exists() and child_file.read_text().strip())
    child = int(child_file.read_text())
    assert alive(child)

    shell.processes.kill(started.id)
    info = shell.processes.wait(started.id, timeout=10)

    assert (info.running, info.exit_code) == (False, 143)
    assert wait_for(lambda: not alive(child)), "the child of the process must be stopped too"


def test_kill_takes_a_signal_name(shell):
    started = shell.processes.start("sleep 300")

    shell.processes.kill(started.id, "sigkill")

    assert wait_for(lambda: not shell.processes.get(started.id).running)


def test_kill_of_a_finished_process_does_nothing(shell):
    started = shell.processes.start("true")
    shell.processes.wait(started.id, timeout=10)

    shell.processes.kill(started.id)

    assert shell.processes.get(started.id).exit_code == 0


def test_kill_refuses_a_bad_signal(shell, server):
    started = shell.processes.start("sleep 30")
    before = len(server.interface.commands)

    for bad in ("", "-9", "TERM; id", "9", "A" * 20):
        with pytest.raises(ValueError, match="signal"):
            shell.processes.kill(started.id, bad)
    assert len(server.interface.commands) == before


def test_remove_refuses_while_running_then_deletes_the_directory(shell, tmp_path):
    started = shell.processes.start("sleep 0.8")
    directory = tmp_path / ".krova" / "proc" / started.id

    with pytest.raises(ProcessError, match="running"):
        shell.processes.remove(started.id)
    assert directory.exists()

    shell.processes.wait(started.id, timeout=10)
    shell.processes.remove(started.id)

    assert not directory.exists()
    with pytest.raises(ProcessError, match="no process"):
        shell.processes.get(started.id)


def test_a_missing_process_raises_for_kill_remove_and_logs(shell):
    for call in (
        lambda: shell.processes.kill("gone"),
        lambda: shell.processes.remove("gone"),
        lambda: shell.processes.logs("gone"),
        lambda: shell.processes.wait("gone"),
    ):
        with pytest.raises(ProcessError, match="no process"):
            call()


# ---------------------------------------------------------------- ids are validated


@pytest.mark.parametrize(
    "bad", ["", "../x", "a/b", "A", "a b", "a;b", "$(id)", "-x", "a" * 64, "é", "a\n", ".", ".."]
)
def test_every_method_refuses_a_bad_id_without_sending_anything(bad):
    sent: list = []
    stub = SimpleNamespace(run=lambda *a, **k: sent.append((a, k)))
    processes = CubeProcesses(stub)  # type: ignore[arg-type]

    for call in (
        lambda: processes.get(bad),
        lambda: processes.logs(bad),
        lambda: processes.logs(bad, follow=True).__next__(),
        lambda: processes.wait(bad),
        lambda: processes.kill(bad),
        lambda: processes.remove(bad),
    ):
        with pytest.raises(ValueError, match="process id"):
            call()
    assert sent == []
