"""``shell.run(..., stdin=...)``: data for the command's standard input, which the sync uses to hand
file lists and file contents to ``xargs`` and ``cat`` on the Cube."""

from __future__ import annotations

import pytest
from exec_server import ExecServer

from krova import RunTimeoutError


@pytest.fixture
def shell(tmp_path):
    server = ExecServer(tmp_path)
    try:
        with server.connect() as shell:
            yield shell
    finally:
        server.close()


def test_a_string_is_sent_as_utf8_and_bytes_are_sent_as_they_are(shell):
    assert shell.run("cat", stdin="héllo").stdout == "héllo"
    assert shell.run("wc -c", stdin=b"\x00\x01\x02").stdout.strip() == "3"


def test_without_stdin_the_command_still_sees_end_of_file(shell):
    assert shell.run("cat").stdout == ""


def test_a_large_input_goes_through_in_full(shell):
    size = 6 * 1024 * 1024

    assert shell.run("wc -c", stdin=b"x" * size).stdout.strip() == str(size)


def test_a_command_that_never_reads_its_input_does_not_hang_or_fail(shell):
    result = shell.run("echo done", stdin=b"x" * (4 * 1024 * 1024), timeout=20)

    assert (result.stdout, result.exit_code) == ("done\n", 0)


def test_the_timeout_still_applies_while_input_is_pending(shell):
    with pytest.raises(RunTimeoutError):
        shell.run("sleep 30", stdin=b"abc", timeout=1)


@pytest.mark.parametrize("bad", [123, ["a"], object()])
def test_stdin_must_be_text_or_bytes(shell, bad):
    with pytest.raises(TypeError, match="stdin"):
        shell.run("cat", stdin=bad)
