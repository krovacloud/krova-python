"""The third security round on ``shell.files.sync``: a pull that holds directory descriptors, a git
failure that never turns into a plain walk, the matcher, what is reported as skipped, local names
that are not UTF-8, terminal escapes in Cube-derived text, and the order of the remote commands."""

from __future__ import annotations

import errno
import os
import stat
import time
from pathlib import Path

import pytest
from conftest import skip_on_macos_bsd_chmod
from exec_server import ExecServer
from sshd_helper import tools_missing

import krova.sync as sync_module
from krova import RunResult, SshFileNotFoundError, SshPermissionError, SyncError
from krova.sync import (
    _git_env,
    _write_below,
    compile_excludes,
    list_local_files,
    sync_directory,
)

needs_tools = pytest.mark.skipif(
    bool(tools_missing()), reason=f"needs {', '.join(tools_missing())} on this machine"
)
needs_dir_fd = pytest.mark.skipif(
    os.open not in os.supports_dir_fd or not hasattr(os, "O_NOFOLLOW"),
    reason="needs dir_fd and O_NOFOLLOW",
)


class ScriptedTransport:
    """A Cube that answers ``exec`` with canned results and records every command."""

    def __init__(self, listing=(), exit_code=0, stderr="", stdout=None, exists=True):
        self.listing = list(listing)
        self.exit_code = exit_code
        self.stderr = stderr
        self.stdout = stdout
        self.exists = exists
        self.commands: list[str] = []
        self.pulled: list[list[str]] = []

    def exec(self, command, *, cwd=None, stdin=None):
        self.commands.append(command)
        if command.startswith("test -d"):
            return RunResult(stdout="", stderr="", exit_code=0 if self.exists else 1)
        if command.endswith("pwd -P"):  # where the project folder and the login directory are
            where = "/home/u/app" if cwd else "/home/u"
            return RunResult(stdout=f"{where}\n", stderr="", exit_code=0)
        out = self.stdout if self.stdout is not None else "".join(f"{p}\0" for p in self.listing)
        return RunResult(stdout=out, stderr=self.stderr, exit_code=self.exit_code)

    def push(self, remote_root, local_root, files):
        raise AssertionError("nothing is sent here")

    def pull(self, remote_root, local_root, files):
        self.pulled.append(list(files))


# ---------------------------------------------------------------- 1. a pull holds directory fds


@needs_dir_fd
def test_a_folder_swapped_for_a_link_after_the_check_is_not_written_into(tmp_path, monkeypatch):
    root = tmp_path / "local"
    (root / "out").mkdir(parents=True)
    victim = tmp_path / "victim"
    victim.mkdir()
    real_check = sync_module._check_no_links

    def check_then_swap(local_root, files):
        real_check(local_root, files)  # the check passes: out is a real folder
        (root / "out").rename(root / "out-real")
        (root / "out").symlink_to(victim)  # and then it is swapped for a link

    monkeypatch.setattr(sync_module, "_check_no_links", check_then_swap)
    cube = ScriptedTransport(listing=["./out/r.txt"])
    transport = sync_module.ShellSyncTransport(
        type("Sh", (), {"spawn": lambda self, cmd, cwd=None: _CatProcess(b"data")})()
    )
    cube.pull = transport.pull  # the real writer, with a canned cat

    with pytest.raises(SyncError, match="link"):
        sync_directory(cube, root, "app", pull=["out"])

    assert list(victim.iterdir()) == [], "nothing was written into the folder the link leads to"


@needs_dir_fd
def test_a_folder_swapped_while_a_file_is_being_written_does_not_redirect_the_write(tmp_path):
    root = tmp_path / "local"
    (root / "out").mkdir(parents=True)
    victim = tmp_path / "victim"
    victim.mkdir()

    def chunks():
        yield b"first "
        (root / "out").rename(root / "out-real")
        (root / "out").symlink_to(victim)
        yield b"second"

    _write_below(str(root), "out/r.txt", chunks())

    assert (root / "out-real" / "r.txt").read_bytes() == b"first second"
    assert list(victim.iterdir()) == []
    assert sorted(p.name for p in (root / "out-real").iterdir()) == ["r.txt"]


@needs_dir_fd
def test_write_below_creates_missing_folders_without_following_links(tmp_path):
    root = tmp_path / "local"
    root.mkdir()

    _write_below(str(root), "a/b/c.txt", iter([b"x"]))

    assert (root / "a/b/c.txt").read_bytes() == b"x"
    assert stat.S_IMODE((root / "a/b/c.txt").stat().st_mode) & 0o7000 == 0


@needs_dir_fd
def test_write_below_refuses_a_link_in_the_way_and_leaves_no_temp_file(tmp_path):
    root = tmp_path / "local"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (root / "a").symlink_to(outside)

    with pytest.raises(SyncError, match="link"):
        _write_below(str(root), "a/c.txt", iter([b"x"]))

    assert list(outside.iterdir()) == []


@needs_dir_fd
def test_write_below_refuses_a_file_where_a_folder_is_needed(tmp_path):
    root = tmp_path / "local"
    root.mkdir()
    (root / "a").write_text("a file")

    with pytest.raises(SyncError, match="not a folder"):
        _write_below(str(root), "a/c.txt", iter([b"x"]))

    assert (root / "a").read_text() == "a file"


class _CatProcess:
    def __init__(self, data: bytes) -> None:
        from krova.shell import ExitStatus

        self.stdout = type("S", (), {"iter_bytes": lambda s: iter([data])})()
        self.stderr = type("S", (), {"iter_bytes": lambda s: iter([])})()
        self._status = ExitStatus(exit_code=0, signal=None)

    def wait(self):
        return self._status

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return None


# ---------------------------------------------------------------- 2. git failing is not "no repo"


def fake_git(tmp_path: Path, monkeypatch, stderr: str, code: int = 128) -> None:
    bin_dir = tmp_path / "fakebin"
    bin_dir.mkdir()
    script = bin_dir / "git"
    script.write_text(f"#!/bin/sh\necho '{stderr}' >&2\nexit {code}\n")
    script.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ['PATH']}")


def folder_with_a_secret(tmp_path: Path) -> Path:
    folder = tmp_path / "proj"
    folder.mkdir()
    (folder / "a.txt").write_text("a")
    (folder / ".env").write_text("SECRET=1")
    (folder / ".gitignore").write_text(".env\n")
    return folder


def test_a_git_error_other_than_not_a_repo_is_an_error_not_a_walk_that_ignores_gitignore(
    tmp_path, monkeypatch
):
    folder = folder_with_a_secret(tmp_path)
    fake_git(tmp_path, monkeypatch, "fatal: detected dubious ownership in repository at '/x'")

    with pytest.raises(SyncError, match="dubious ownership"):
        list_local_files(folder, compile_excludes([]))


def test_a_folder_that_is_not_a_repository_is_walked(tmp_path, monkeypatch):
    folder = folder_with_a_secret(tmp_path)
    fake_git(tmp_path, monkeypatch, "fatal: not a git repository (or any parent): .git")

    local = list_local_files(folder, compile_excludes([]))

    assert local.source == "walk" and ".env" in local.files


def test_a_machine_with_no_git_is_walked(tmp_path, monkeypatch):
    folder = folder_with_a_secret(tmp_path)
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))

    assert list_local_files(folder, compile_excludes([])).source == "walk"


def test_the_git_error_text_has_its_terminal_escapes_removed(tmp_path, monkeypatch):
    folder = folder_with_a_secret(tmp_path)
    fake_git(tmp_path, monkeypatch, "fatal: \x1b[2Jboom")

    with pytest.raises(SyncError) as caught:
        list_local_files(folder, compile_excludes([]))

    assert "\x1b" not in str(caught.value) and "boom" in str(caught.value)


# ---------------------------------------------------------------- 3. the git environment


def test_the_git_environment_drops_every_variable_that_names_a_program(monkeypatch):
    names = (
        "GIT_EXTERNAL_DIFF",
        "GIT_SSH",
        "GIT_SSH_COMMAND",
        "GIT_ASKPASS",
        "SSH_ASKPASS",
        "GIT_EDITOR",
        "GIT_PROXY_COMMAND",
        "GIT_CONFIG_PARAMETERS",
    )
    for name in names:
        monkeypatch.setenv(name, "/tmp/evil")
    monkeypatch.setenv("GIT_PAGER", "/tmp/evil")

    env = _git_env()

    assert not [name for name in names if name in env]
    assert env["GIT_PAGER"] == "cat" and env["GIT_TERMINAL_PROMPT"] == "0"
    assert env["GIT_OPTIONAL_LOCKS"] == "0" and env["LC_ALL"] == "C"


def test_every_git_call_switches_off_the_options_that_run_a_program():
    config = {sync_module._GIT[i + 1] for i, a in enumerate(sync_module._GIT) if a == "-c"}

    assert {
        "core.fsmonitor=false",
        "diff.external=",
        "protocol.allow=never",
        "gc.auto=0",
        "core.hooksPath=/dev/null",
    } <= config


# ---------------------------------------------------------------- 4. the matcher


def test_a_name_with_a_newline_is_excluded_like_any_other():
    assert compile_excludes(["secrets/**"])("secrets/a\nb.txt")
    assert compile_excludes(["**/*.pem"])("a\nb/key.pem")
    assert compile_excludes(["**/*.pem"])("dir/ke\ny.pem")
    assert compile_excludes(["a*b*c*"])("a\nb\nc\nd")  # the linear matcher agrees


def test_a_very_long_name_cannot_make_a_two_star_pattern_take_quadratic_time():
    excluded = compile_excludes(["*a*b"])

    started = time.monotonic()
    assert not excluded("a" * 200_000)
    assert excluded("a" * 100 + "b")
    assert time.monotonic() - started < 10


# ---------------------------------------------------------------- 5. dropped entries are reported


def test_a_pull_reports_every_entry_it_left_behind_with_the_reason(tmp_path):
    cube = ScriptedTransport(
        listing=[
            "./out/ok.txt",
            "./out/a:b.txt",
            "./out/n~1",
            "./out/e~1/z",
            "./out/.git/config",
            "./out/b\\c.txt",
        ]
    )

    result = sync_directory(cube, tmp_path, "app", pull=["out"])

    assert result.transferred == ["out/ok.txt"]
    assert result.skipped == [
        "out/.git/config",
        "out/a:b.txt",
        "out/b\\c.txt",
        "out/e~1/z",
        "out/n~1",
    ]
    assert set(result.skipped_reasons) == set(result.skipped)
    assert "colon" in result.skipped_reasons["out/a:b.txt"]
    assert ".git" in result.skipped_reasons["out/.git/config"]
    assert "backslash" in result.skipped_reasons["out/b\\c.txt"]
    assert "short name" in result.skipped_reasons["out/n~1"]


@needs_tools
@skip_on_macos_bsd_chmod
def test_a_push_reports_why_each_skipped_file_was_skipped(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    server = ExecServer(home)
    folder = tmp_path / "proj"
    folder.mkdir()
    (folder / "ok.txt").write_text("a")
    (folder / "real.txt").write_text("r")
    (folder / "link.txt").symlink_to(folder / "real.txt")
    (folder / "back\\slash.txt").write_text("b")
    try:
        with server.connect() as shell:
            result = shell.files.sync(folder, str(home / "dest"))
    finally:
        server.close()

    assert result.skipped == ["back\\slash.txt", "link.txt"]
    assert "backslash" in result.skipped_reasons["back\\slash.txt"]
    assert "symlink" in result.skipped_reasons["link.txt"]


# ---------------------------------------------------------------- 6. names that are not UTF-8


def test_a_local_file_name_that_is_not_utf8_is_a_sync_error_naming_it(tmp_path):
    folder = tmp_path / "proj"
    folder.mkdir()
    try:
        (folder / os.fsdecode(b"bad\xff.txt")).write_text("x")
    except OSError:
        pytest.skip("this file system refuses a name that is not UTF-8")

    with pytest.raises(SyncError, match=r"bad\\udcff\.txt|bad\\xff\.txt"):
        list_local_files(folder, compile_excludes([]))


# ---------------------------------------------------------------- 7. escapes in Cube-derived text


def test_a_failing_command_message_has_its_terminal_escapes_removed():
    cube = ScriptedTransport(exit_code=1, stderr="\x1b[2J\x1b]0;pwned\x07oops\nsecond line\x00")

    with pytest.raises(SyncError) as caught:
        sync_directory(cube, "/tmp", "app", pull=["out"])

    text = str(caught.value)
    assert not [c for c in text if ord(c) < 32 and c not in "\n\t"]
    assert "oops" in text and "second line" in text


def test_a_file_error_message_has_its_terminal_escapes_removed():
    from test_files import FakeSftp, shell_with

    from krova import SshError

    class Sftp(FakeSftp):
        def listdir_attr(self, path):
            raise OSError(5, "disk \x1b[31mfailure\x1b[0m")

    with pytest.raises(SshError) as caught:
        shell_with(Sftp()).files.list("d")

    assert "\x1b" not in str(caught.value) and "failure" in str(caught.value)


def test_a_failed_copy_back_message_has_its_terminal_escapes_removed(tmp_path):
    from krova.shell import ExitStatus

    class Failing(_CatProcess):
        def __init__(self):
            super().__init__(b"half")
            self.stderr = type("S", (), {"iter_bytes": lambda s: iter([b"\x1b[2Jcat: bad"])})()
            self._status = ExitStatus(exit_code=1, signal=None)

    shell = type("Sh", (), {"spawn": lambda self, cmd, cwd=None: Failing()})()

    with pytest.raises(SyncError) as caught:
        sync_module.ShellSyncTransport(shell).pull("/remote", str(tmp_path), ["out/r.txt"])

    assert "\x1b" not in str(caught.value) and "cat: bad" in str(caught.value)


def test_raw_names_stay_raw_in_the_data_fields(tmp_path):
    cube = ScriptedTransport(listing=["./out/\x1b[2Jname.txt"])

    result = sync_directory(cube, tmp_path, "app", pull=["out"])

    assert result.transferred == ["out/\x1b[2Jname.txt"]


# ---------------------------------------------------------------- 8. errno


def test_a_missing_file_error_carries_enoent_and_a_refused_one_eacces():
    from test_files import FakeSftp, shell_with

    missing = pytest.raises(SshFileNotFoundError)
    with missing as caught:
        shell_with(FakeSftp()).files.stat("nope")
    assert caught.value.errno == errno.ENOENT and caught.value.filename == "nope"

    sftp = FakeSftp()
    sftp.denied.add("locked")
    with pytest.raises(SshPermissionError) as refused:
        shell_with(sftp).files.stat("locked")
    assert refused.value.errno == errno.EACCES


# ---------------------------------------------------------------- 9. a refused delete runs no mkdir


def test_a_delete_refused_for_an_empty_local_list_runs_nothing_on_the_cube(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    cube = ScriptedTransport(exists=False)

    with pytest.raises(SyncError, match="no local files"):
        sync_directory(cube, empty, "app", delete=True)

    assert cube.commands == []


def test_a_delete_refused_for_its_count_never_ran_mkdir(tmp_path):
    folder = tmp_path / "proj"
    folder.mkdir()
    (folder / "keep.txt").write_text("k")
    extras = "".join(f"./old/{i}.txt\0" for i in range(8))
    cube = ScriptedTransport(stdout=extras, exists=True)

    with pytest.raises(SyncError, match="Refusing to delete 8 files"):
        sync_directory(cube, folder, "app", delete=True, max_delete=5)

    assert not [c for c in cube.commands if c.startswith("mkdir")]


def test_a_root_that_does_not_exist_yet_has_nothing_to_delete_and_is_created_then(tmp_path):
    folder = tmp_path / "proj"
    folder.mkdir()
    (folder / "keep.txt").write_text("k")
    cube = ScriptedTransport(stdout="", exists=False)
    cube.push = lambda root, local, files: cube.commands.append(f"push {files}")

    result = sync_directory(cube, folder, "fresh", delete=True)

    assert result.deleted == []
    order = [c.split()[0] for c in cube.commands]
    assert order.index("mkdir") < order.index("push")
