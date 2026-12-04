"""Background processes: ``shell.processes``. Commands run in a real /bin/sh behind a real SSH
server (tests/exec_server.py) whose HOME is a temp directory. They need ``setsid`` and ``nohup``,
which the Cubes have; the tests skip where the machine running them does not (macOS)."""

from __future__ import annotations

import os
import re
import shutil
import signal
import stat
import subprocess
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

ID = re.compile(r"p[0-9a-f]{12}")
MISSING = "p" + "0" * 12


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
        if pid_file.parent.name == PLANTED:
            continue  # a planted pid file names a process that is not ours (or pid 0, or pid 1)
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
        shell.processes.get(MISSING)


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
        lambda: shell.processes.kill(MISSING),
        lambda: shell.processes.remove(MISSING),
        lambda: shell.processes.logs(MISSING),
        lambda: shell.processes.wait(MISSING),
    ):
        with pytest.raises(ProcessError, match="no process"):
            call()


# ---------------------------------------------------------------- ids are validated


@pytest.mark.parametrize(
    "bad",
    [
        "",
        "../x",
        "a/b",
        "A",
        "a b",
        "a;b",
        "$(id)",
        "-x",
        "a" * 64,
        "é",
        "a\n",
        ".",
        "..",
        "gone",  # well formed once, but the SDK makes p plus 12 hex digits
        "p" + "0" * 11,
        "p" + "0" * 13,
        "p" + "g" * 12,
        "P" + "0" * 12,
        "p" + "0" * 12 + "\n",
    ],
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


# ---------------------------------------------------------------- a saved pid is not trusted

PLANTED = "pabcdef012345"


def plant(tmp_path, pid_text: str, process_id: str = PLANTED):
    directory = tmp_path / ".krova" / "proc" / process_id
    directory.mkdir(parents=True)
    (directory / "pid").write_text(pid_text + "\n")
    return directory


def plant_without_pid(tmp_path, age: float = 0, process_id: str = PLANTED):
    directory = tmp_path / ".krova" / "proc" / process_id
    directory.mkdir(parents=True)
    if age:
        stamp = time.time() - age
        os.utime(directory, (stamp, stamp))
    return directory


def test_a_young_directory_with_no_pid_file_is_listed_as_starting(shell, tmp_path):
    directory = plant_without_pid(tmp_path, age=30)

    info = shell.processes.get(PLANTED)

    assert (info.running, info.pid, info.exit_code) == (True, None, None)
    assert abs(info.started_at.timestamp() - (time.time() - 30)) < 5
    assert [(p.id, p.running, p.pid) for p in shell.processes.list()] == [(PLANTED, True, None)]
    with pytest.raises(ProcessError, match="running"):
        shell.processes.remove(PLANTED)
    assert directory.exists()
    with pytest.raises(ProcessError, match="no pid"):
        shell.processes.kill(PLANTED)


def test_an_old_directory_with_no_pid_file_reads_as_ended_and_can_be_removed(shell, tmp_path):
    directory = plant_without_pid(tmp_path, age=120)

    info = shell.processes.get(PLANTED)

    assert (info.running, info.pid, info.exit_code) == (False, None, None)
    assert [(p.id, p.running) for p in shell.processes.list()] == [(PLANTED, False)]
    shell.processes.remove(PLANTED)
    assert not directory.exists()


@pytest.fixture
def stranger():
    """A live process that is not one of ours, leading its own process group."""
    proc = subprocess.Popen(["sleep", "300"], start_new_session=True)
    yield proc
    proc.kill()
    proc.wait()


def test_a_pid_file_naming_a_live_process_that_is_not_ours_reads_as_ended(
    shell, tmp_path, stranger
):
    directory = plant(tmp_path, str(stranger.pid))

    info = shell.processes.get(PLANTED)

    assert (info.running, info.exit_code, info.pid) == (False, None, stranger.pid)
    assert [(p.id, p.running) for p in shell.processes.list()] == [(PLANTED, False)]
    assert shell.processes.wait(PLANTED, timeout=5).running is False
    shell.processes.kill(PLANTED)  # must not signal the stranger's group
    time.sleep(0.2)
    assert stranger.poll() is None
    shell.processes.remove(PLANTED)
    assert not directory.exists()
    assert stranger.poll() is None


@pytest.mark.parametrize("pid", ["1", "0", "abc", "12x", "-5", "00", "99999999999999999999"])
def test_a_pid_that_is_not_a_whole_number_above_one_reads_as_ended(shell, tmp_path, pid):
    plant(tmp_path, pid)

    assert shell.processes.get(PLANTED).running is False
    shell.processes.kill(PLANTED)


def test_a_live_process_of_ours_still_reads_as_running_through_the_pid_check(shell):
    started = shell.processes.start("sleep 30")

    assert shell.processes.get(started.id).running is True


def test_a_process_directory_that_is_a_symlink_is_not_followed(shell, tmp_path, stranger):
    real = tmp_path / "elsewhere"
    real.mkdir()
    (real / "pid").write_text(f"{stranger.pid}\n")
    proc_dir = tmp_path / ".krova" / "proc"
    proc_dir.mkdir(parents=True)
    (proc_dir / PLANTED).symlink_to(real)

    assert shell.processes.list() == []
    for call in (
        lambda: shell.processes.get(PLANTED),
        lambda: shell.processes.kill(PLANTED),
        lambda: shell.processes.remove(PLANTED),
    ):
        with pytest.raises(ProcessError, match="no process"):
            call()
    assert (real / "pid").exists()


def test_start_refuses_when_the_proc_directory_is_a_symlink(shell, tmp_path):
    real = tmp_path / "elsewhere"
    real.mkdir()
    (tmp_path / ".krova").mkdir()
    (tmp_path / ".krova" / "proc").symlink_to(real)

    with pytest.raises(ProcessError, match="symlink"):
        shell.processes.start("true")
    assert list(real.iterdir()) == []


# ---------------------------------------------------------------- start details


def test_the_umask_of_the_customers_command_is_not_changed(shell):
    started = shell.processes.start("umask")
    shell.processes.wait(started.id, timeout=10)

    assert shell.processes.logs(started.id).text == shell.run("umask").stdout


def test_the_directory_is_private_even_though_the_command_umask_is_not(shell, tmp_path):
    started = shell.processes.start("true")

    assert stat.S_IMODE((tmp_path / ".krova" / "proc" / started.id).stat().st_mode) == 0o700


def test_the_term_trap_is_set_before_the_pid_is_written():
    from krova.processes import _WRAPPER

    assert _WRAPPER.index("trap") < _WRAPPER.index("> \"$1/pid\"")


def test_a_failed_start_removes_its_directory_and_says_why(server, tmp_path, monkeypatch):
    fake = tmp_path / "fakebin"
    fake.mkdir()
    (fake / "setsid").write_text("#!/bin/sh\nexit 1\n")
    (fake / "setsid").chmod(0o755)
    server.interface.path_prefix = str(fake)
    monkeypatch.setattr("krova.processes._START_POLLS", 10)
    with server.connect() as shell:
        with pytest.raises(ProcessError, match="did not report its pid"):
            shell.processes.start("true")
        assert list((tmp_path / ".krova" / "proc").iterdir()) == []


# ---------------------------------------------------------------- wait honors its timeout


def test_wait_hands_the_time_left_to_each_call_it_makes():
    timeouts: list = []

    def run(command, timeout=None, **kwargs):
        timeouts.append(timeout)
        line = f"{PLANTED}\t42\tR\t1700000000\t-\t\n"
        return SimpleNamespace(exit_code=0, stdout=line, stderr="")

    processes = CubeProcesses(SimpleNamespace(run=run))  # type: ignore[arg-type]

    with pytest.raises(RunTimeoutError):
        processes.wait(PLANTED, timeout=0.5)

    assert timeouts and all(t is not None and 0 < t <= 0.5 for t in timeouts)


# ---------------------------------------------------------------- UTF-8 across chunk boundaries


def test_logs_hold_back_an_incomplete_character_so_text_never_breaks(shell):
    started = shell.processes.start(r"printf 'a\303'; sleep 1.5; printf '\251b'")
    assert wait_for(lambda: shell.processes.logs(started.id).offset >= 1)

    early = shell.processes.logs(started.id)
    assert (early.data, early.offset, early.text) == (b"a", 1, "a")

    shell.processes.wait(started.id, timeout=10)
    rest = shell.processes.logs(started.id, offset=early.offset)
    assert (rest.data, rest.text, rest.offset) == ("éb".encode(), "éb", 4)


def test_logs_follow_never_splits_a_character_between_pieces(shell):
    started = shell.processes.start(r"printf 'x\342\202'; sleep 1; printf '\254y'")

    pieces = list(shell.processes.logs(started.id, follow=True))

    for piece in pieces:
        piece.data.decode("utf-8")  # strict: raises if a piece ends inside a character
    assert "".join(piece.text for piece in pieces) == "x€y"
    assert pieces[-1].offset == len("x€y".encode())
    assert len(pieces) >= 2


def test_a_truncated_character_at_the_end_of_a_finished_process_is_still_returned(shell):
    started = shell.processes.start(r"printf 'ok\303'")
    shell.processes.wait(started.id, timeout=10)

    assert shell.processes.logs(started.id).data == b"ok\xc3"
    assert b"".join(p.data for p in shell.processes.logs(started.id, follow=True)) == b"ok\xc3"


@pytest.mark.parametrize(
    "data, kept",
    [
        (b"", 0),
        (b"abc", 3),
        ("é".encode(), 2),
        (b"a\xc3", 1),
        ("€".encode(), 3),
        ("€".encode()[:2], 0),
        ("€".encode()[:1], 0),
        (b"x" + "😀".encode()[:3], 1),
        ("😀".encode(), 4),
        (b"\xff\xff", 2),
        (b"\x80\x80", 2),
        (b"ab\xc0", 3),  # 0xC0 can never start a character, so it is not held
    ],
)
def test_complete_utf8_length_holds_back_only_a_cut_off_character(data, kept):
    from krova.processes import complete_utf8_length

    assert complete_utf8_length(data) == kept


def test_invalid_bytes_are_not_mistaken_for_an_unfinished_character(shell):
    started = shell.processes.start(r"printf '\377\377'; sleep 1")

    assert wait_for(lambda: shell.processes.logs(started.id).data == b"\xff\xff")
