"""``files.list``, ``stat``, ``remove`` and ``read(max_bytes=...)`` over the SFTP subsystem of a
real ``sshd``. Skipped when ``sshd`` is not installed or will not start."""

from __future__ import annotations

import os

import pytest
from sshd_helper import SSHD, start_sshd

from krova import SshError, SshFileNotFoundError

pytestmark = pytest.mark.skipif(SSHD is None, reason="needs sshd")


@pytest.fixture(scope="module")
def shell(tmp_path_factory):
    sshd = start_sshd(tmp_path_factory.mktemp("sshd"))
    if sshd is None:
        pytest.skip("sshd did not start")
    shell = sshd.connect()
    try:
        yield shell
    finally:
        shell.close()
        sshd.stop()


@pytest.fixture
def proj(tmp_path):
    (tmp_path / "sub").mkdir()
    (tmp_path / "b.txt").write_text("bravo")
    (tmp_path / "a.txt").write_text("alpha!")
    (tmp_path / "a.txt").chmod(0o640)
    os.utime(tmp_path / "a.txt", (1_700_000_000, 1_700_000_000))
    (tmp_path / "link").symlink_to("a.txt")
    return tmp_path


def test_list_over_real_sftp(shell, proj):
    entries = shell.files.list(str(proj))

    assert [(e.name, e.kind) for e in entries] == [
        ("a.txt", "file"),
        ("b.txt", "file"),
        ("link", "symlink"),
        ("sub", "directory"),
    ]
    a = entries[0]
    assert (a.size_bytes, a.modified_at) == (6, "2023-11-14T22:13:20.000Z")
    assert (a.mode, a.permissions) == (0o640, "0640")


def test_max_entries_over_real_sftp(shell, tmp_path):
    for i in range(30):
        (tmp_path / f"f{i:02}").write_text("x")

    few = shell.files.list(str(tmp_path), max_entries=4)

    assert len(few) == 4 and all(e.name.startswith("f") for e in few)
    assert len(shell.files.list(str(tmp_path), max_entries=100)) == 30


def test_list_of_a_missing_directory_names_the_path(shell, proj):
    missing = str(proj / "nope")

    with pytest.raises(SshFileNotFoundError, match="nope") as caught:
        shell.files.list(missing)

    assert isinstance(caught.value, SshError)


def test_stat_follows_a_symlink(shell, proj):
    info = shell.files.stat(str(proj / "link"))

    assert (info.name, info.kind, info.size_bytes) == ("link", "file", 6)
    assert shell.files.stat(str(proj / "sub")).kind == "directory"


def test_remove_a_file_a_symlink_and_never_a_directory(shell, proj):
    shell.files.remove(str(proj / "b.txt"))
    shell.files.remove(str(proj / "link"))

    assert not (proj / "b.txt").exists() and not (proj / "link").is_symlink()
    assert (proj / "a.txt").read_text() == "alpha!"
    with pytest.raises(SshError, match="it is a directory"):
        shell.files.remove(str(proj / "sub"))
    assert (proj / "sub").is_dir()


def test_remove_of_a_missing_file_names_the_path(shell, proj):
    with pytest.raises(SshError, match="missing"):
        shell.files.remove(str(proj / "missing"))


def test_read_with_max_bytes_over_real_sftp(shell, proj):
    path = str(proj / "a.txt")

    assert shell.files.read(path, max_bytes=3) == b"alp"
    assert shell.files.read(path, max_bytes=100) == b"alpha!"
    assert shell.files.read(path) == b"alpha!"


def test_read_of_a_missing_file_names_the_path(shell, proj):
    with pytest.raises(SshError, match=r"missing\.txt.*no such file"):
        shell.files.read(str(proj / "missing.txt"))
