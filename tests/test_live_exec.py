"""Live output: run with callbacks, and spawn. Commands run in a real /bin/sh behind a real SSH
server (tests/exec_server.py)."""

from __future__ import annotations

import threading
import time

import pytest
from exec_server import ExecServer

from krova import RunTimeoutError
from krova.shell import ExitStatus


@pytest.fixture
def server(tmp_path):
    server = ExecServer(tmp_path)
    yield server
    server.close()


@pytest.fixture
def shell(server):
    with server.connect() as shell:
        yield shell


# ---------------------------------------------------------------- run(on_stdout, on_stderr)


def test_run_hands_each_chunk_to_the_callbacks_as_it_arrives_and_still_returns_the_result(shell):
    seen: list[tuple[str, str, float]] = []
    start = time.monotonic()

    result = shell.run(
        "printf one; sleep 0.4; printf warn >&2; sleep 0.4; printf two; exit 3",
        on_stdout=lambda chunk: seen.append(("out", chunk, time.monotonic() - start)),
        on_stderr=lambda chunk: seen.append(("err", chunk, time.monotonic() - start)),
    )

    assert (result.stdout, result.stderr, result.exit_code) == ("onetwo", "warn", 3)
    assert [(kind, chunk) for kind, chunk, _ in seen] == [
        ("out", "one"),
        ("err", "warn"),
        ("out", "two"),
    ]
    assert seen[0][2] < 0.6, "the first chunk must arrive before the command ends"


def test_run_without_callbacks_is_unchanged(shell):
    result = shell.run("printf out; printf err >&2")

    assert (result.stdout, result.stderr, result.exit_code) == ("out", "err", 0)


def test_a_character_split_across_chunks_reaches_the_callback_whole(shell):
    chunks: list[str] = []

    result = shell.run(r"printf '\303'; sleep 0.3; printf '\251'", on_stdout=chunks.append)

    assert "".join(chunks) == "é" == result.stdout
    assert "�" not in "".join(chunks)


def test_only_the_callback_you_pass_is_called(shell):
    out: list[str] = []

    shell.run("printf a; printf b >&2", on_stdout=out.append)

    assert out == ["a"]


def test_a_callback_that_raises_stops_the_command_and_its_error_reaches_the_caller(shell):
    def boom(chunk: str) -> None:
        raise ZeroDivisionError("callback failed")

    start = time.monotonic()
    with pytest.raises(ZeroDivisionError, match="callback failed"):
        shell.run("printf x; sleep 30", on_stdout=boom)

    assert time.monotonic() - start < 10
    assert shell.run("printf alive").stdout == "alive"


def test_run_timeout_still_applies_with_callbacks(shell):
    chunks: list[str] = []

    with pytest.raises(RunTimeoutError) as caught:
        shell.run("printf start; sleep 30", timeout=0.6, on_stdout=chunks.append)

    assert chunks == ["start"]
    assert caught.value.stdout == "start"


# ---------------------------------------------------------------- spawn


def test_spawn_streams_stdout_and_stderr_and_reports_the_exit(shell):
    proc = shell.spawn("printf one; printf warn >&2; sleep 0.2; printf two; exit 4")

    assert "".join(proc.stdout) == "onetwo"
    assert "".join(proc.stderr) == "warn"
    assert proc.wait() == ExitStatus(exit_code=4, signal=None)


def test_spawn_output_arrives_while_the_process_runs(shell):
    proc = shell.spawn("printf first; sleep 1.5; printf second")

    start = time.monotonic()
    first = next(proc.stdout)

    assert first == "first"
    assert time.monotonic() - start < 1.0
    assert "".join(proc.stdout) == "second"
    assert proc.wait().exit_code == 0


def test_spawn_write_and_close_stdin_feed_the_process(shell):
    proc = shell.spawn("cat")

    proc.write("hello ")
    proc.write(b"world")
    proc.close_stdin()

    assert "".join(proc.stdout) == "hello world"
    assert proc.wait().exit_code == 0


def test_spawn_stdin_stays_open_until_closed(shell):
    proc = shell.spawn("read line; printf 'got:%s' \"$line\"")

    time.sleep(0.3)
    proc.write("ping\n")

    assert "".join(proc.stdout) == "got:ping"
    assert proc.wait().exit_code == 0


def test_spawn_quotes_a_list_command_and_applies_cwd_and_env(shell, tmp_path):
    (tmp_path / "work").mkdir()
    proc = shell.spawn(["printf", "%s|%s", "$(id)", "a b"], cwd="work", env={"X": "1;2"})
    assert "".join(proc.stdout) == "$(id)|a b"
    assert proc.wait().exit_code == 0

    proc = shell.spawn("printf '%s:%s' \"$PWD\" \"$X\"", cwd="work", env={"X": "1;2"})
    assert "".join(proc.stdout) == f"{tmp_path / 'work'}:1;2"
    proc.wait()


def test_spawn_refuses_an_empty_command(shell):
    with pytest.raises(ValueError):
        shell.spawn("  ")


def test_wait_times_out_without_stopping_the_process(shell):
    proc = shell.spawn("printf start; sleep 1; printf end")

    with pytest.raises(RunTimeoutError):
        proc.wait(timeout=0.2)

    assert "".join(proc.stdout) == "startend"
    assert proc.wait().exit_code == 0


@pytest.mark.parametrize("name", ["STOP", "USR3", "CONT", "9", "TERM;id", "", "KILL "])
def test_kill_only_takes_a_signal_the_ssh_protocol_defines(shell, name):
    with shell.spawn("sleep 30") as proc:
        with pytest.raises(ValueError, match="signal"):
            proc.kill(name)


@pytest.mark.parametrize("name", ["TERM", "sigterm", "SIGKILL", "hup", "USR1", "INT", "QUIT"])
def test_kill_accepts_the_signals_the_ssh_protocol_defines(shell, name):
    with shell.spawn("sleep 30") as proc:
        proc.kill(name)  # the exec test server ignores the request; this only checks the name


def test_wait_can_be_called_twice(shell):
    proc = shell.spawn("exit 2")

    assert proc.wait().exit_code == 2
    assert proc.wait().exit_code == 2


def test_close_ends_the_streams_of_a_running_process(shell):
    proc = shell.spawn("printf start; sleep 30")
    assert next(proc.stdout) == "start"

    done = threading.Event()
    threading.Thread(target=lambda: (list(proc.stdout), done.set()), daemon=True).start()
    proc.close()

    assert done.wait(5)


def test_spawn_as_a_context_manager_closes_the_channel(shell):
    with shell.spawn("sleep 30") as proc:
        pass

    assert list(proc.stdout) == []


def test_spawn_can_hand_over_raw_bytes(shell):
    proc = shell.spawn(r"printf '\377\000x'")

    assert b"".join(proc.stdout.iter_bytes()) == b"\xff\x00x"
    proc.wait()


def test_spawn_on_a_closed_connection_raises(server):
    shell = server.connect()
    shell.close()

    with pytest.raises(ConnectionError):
        shell.spawn("true")
