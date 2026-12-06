"""``shell.files.list``, ``stat``, ``remove`` and ``read(max_bytes=...)``, and the ``SshError`` they
raise. The SFTP server is a stand-in that returns real ``paramiko.SFTPAttributes``; the same calls
run against a real ``sshd`` in ``test_files_sshd.py``."""

from __future__ import annotations

import errno
import io
import stat as stat_module
from types import SimpleNamespace

import paramiko
import pytest

from krova import (
    CubeShell,
    FileInfo,
    HostKeyMismatchError,
    KrovaError,
    PortWaitTimeout,
    PrivateKeyError,
    ProcessError,
    RunTimeoutError,
    SshError,
)


def attrs(name: str, mode: int, size: int = 0, mtime: int = 0) -> paramiko.SFTPAttributes:
    entry = paramiko.SFTPAttributes()
    entry.filename = name
    entry.st_mode = mode
    entry.st_size = size
    entry.st_mtime = mtime
    return entry


class FakeFile(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class FakeSftp:
    """A directory tree in a dict: path -> SFTPAttributes (for a directory, a list of them)."""

    def __init__(self) -> None:
        self.dirs: dict[str, list[paramiko.SFTPAttributes]] = {}
        self.stats: dict[str, paramiko.SFTPAttributes] = {}
        self.lstats: dict[str, paramiko.SFTPAttributes] = {}
        self.data: dict[str, bytes] = {}
        self.removed: list[str] = []
        self.denied: set[str] = set()
        self.opened: list[tuple[str, str]] = []
        self.read_entries = 0

    def _check(self, path: str, table: dict) -> None:
        if path in self.denied:
            raise OSError(errno.EACCES, "Permission denied")
        if path not in table:
            raise OSError(errno.ENOENT, "No such file")

    def listdir_attr(self, path):
        self._check(path, self.dirs)
        return list(self.dirs[path])

    def listdir_iter(self, path):
        self._check(path, self.dirs)
        for entry in self.dirs[path]:
            self.read_entries += 1
            yield entry

    def stat(self, path):
        self._check(path, self.stats)
        return self.stats[path]

    def lstat(self, path):
        self._check(path, self.lstats)
        return self.lstats[path]

    def remove(self, path):
        self._check(path, self.lstats)
        self.removed.append(path)

    def open(self, path, mode="r"):
        self.opened.append((path, mode))
        self._check(path, self.data)
        return FakeFile(self.data[path])

    def getfo(self, path, fl):
        self._check(path, self.data)
        fl.write(self.data[path])

    def close(self):
        pass


def shell_with(sftp: FakeSftp) -> CubeShell:
    ssh = SimpleNamespace(open_sftp=lambda: sftp, close=lambda: None)
    return CubeShell(ssh, host="h", port=22, user="root")  # type: ignore[arg-type]


REG = stat_module.S_IFREG | 0o644
DIR = stat_module.S_IFDIR | 0o755
LNK = stat_module.S_IFLNK | 0o777


def test_list_returns_entries_sorted_by_name_with_kind_size_time_mode_and_permissions():
    sftp = FakeSftp()
    sftp.dirs["proj"] = [
        attrs("sub", DIR),
        attrs("link", LNK),
        attrs(".", DIR),
        attrs("b.txt", REG, 5),
        attrs("..", DIR),
        attrs("a.txt", REG | 0o111, 6, 1_700_000_000),
    ]

    entries = shell_with(sftp).files.list("proj")

    assert [(e.name, e.kind) for e in entries] == [
        ("a.txt", "file"),
        ("b.txt", "file"),
        ("link", "symlink"),
        ("sub", "directory"),
    ]
    first = entries[0]
    assert isinstance(first, FileInfo)
    assert first.size_bytes == 6
    assert first.modified_at == "2023-11-14T22:13:20.000Z"
    assert first.mode == 0o755
    assert first.permissions == "0755"
    assert entries[1].permissions == "0644"


def test_max_entries_stops_reading_the_directory_once_that_many_entries_are_in_hand():
    sftp = FakeSftp()
    sftp.dirs["big"] = [attrs(".", DIR), attrs("..", DIR)] + [
        attrs(f"f{i:05}", REG) for i in range(5000)
    ]

    entries = shell_with(sftp).files.list("big", max_entries=3)

    assert [e.name for e in entries] == ["f00000", "f00001", "f00002"]
    assert sftp.read_entries == 5  # the dot entries do not count, and nothing past the third
    assert len(shell_with(sftp).files.list("big")) == 5000


def test_max_entries_larger_than_the_directory_returns_everything():
    sftp = FakeSftp()
    sftp.dirs["d"] = [attrs("b", REG), attrs("a", REG)]

    assert [e.name for e in shell_with(sftp).files.list("d", max_entries=10)] == ["a", "b"]


@pytest.mark.parametrize("bad", [0, -1, 1.5, True, "3"])
def test_max_entries_must_be_a_positive_whole_number(bad):
    sftp = FakeSftp()
    sftp.dirs["d"] = []

    with pytest.raises(ValueError, match="max_entries"):
        shell_with(sftp).files.list("d", max_entries=bad)


def test_list_with_max_entries_of_a_missing_directory_still_names_the_path():
    with pytest.raises(SshError, match="Cannot list nope"):
        shell_with(FakeSftp()).files.list("nope", max_entries=5)


def test_the_permissions_text_has_four_digits_and_keeps_the_special_bits():
    sftp = FakeSftp()
    sftp.dirs["d"] = [
        attrs("setuid", stat_module.S_IFREG | 0o4755),
        attrs("plain", stat_module.S_IFREG | 0o007),
    ]

    by_name = {e.name: e for e in shell_with(sftp).files.list("d")}

    assert by_name["setuid"].permissions == "4755"
    assert by_name["setuid"].mode == 0o4755
    assert by_name["plain"].permissions == "0007"


def test_a_device_or_socket_is_kind_other():
    sftp = FakeSftp()
    sftp.dirs["d"] = [attrs("tty", stat_module.S_IFCHR | 0o600), attrs("s", stat_module.S_IFSOCK)]

    assert [e.kind for e in shell_with(sftp).files.list("d")] == ["other", "other"]


def test_list_of_a_missing_directory_raises_an_ssh_error_that_names_the_path():
    with pytest.raises(SshError) as caught:
        shell_with(FakeSftp()).files.list("nope")

    assert "nope" in str(caught.value) and "no such file" in str(caught.value)
    assert isinstance(caught.value, KrovaError)


def test_a_permission_error_says_permission_denied():
    sftp = FakeSftp()
    sftp.denied.add("secret")

    with pytest.raises(SshError, match=r"Cannot list secret: permission denied\."):
        shell_with(sftp).files.list("secret")


def test_stat_follows_a_symlink_and_names_the_entry_by_the_path_given():
    sftp = FakeSftp()
    sftp.stats["proj/link"] = attrs("a.txt", REG, 6, 1_700_000_000)

    info = shell_with(sftp).files.stat("proj/link")

    assert (info.name, info.kind, info.size_bytes) == ("link", "file", 6)


def test_stat_of_a_missing_path_raises_an_ssh_error_that_names_it():
    with pytest.raises(SshError, match="proj/missing"):
        shell_with(FakeSftp()).files.stat("proj/missing")


def test_remove_deletes_a_file_and_a_symlink_without_following_it():
    sftp = FakeSftp()
    sftp.lstats["f.txt"] = attrs("f.txt", REG)
    sftp.lstats["link"] = attrs("link", LNK)

    shell = shell_with(sftp)
    shell.files.remove("f.txt")
    shell.files.remove("link")

    assert sftp.removed == ["f.txt", "link"]


def test_remove_refuses_a_directory_and_deletes_nothing():
    sftp = FakeSftp()
    sftp.lstats["sub"] = attrs("sub", DIR)

    with pytest.raises(SshError, match=r"Cannot remove sub: it is a directory\."):
        shell_with(sftp).files.remove("sub")

    assert sftp.removed == []


def test_remove_of_a_missing_file_raises_an_ssh_error():
    with pytest.raises(SshError, match="Cannot remove gone"):
        shell_with(FakeSftp()).files.remove("gone")


@pytest.mark.parametrize("bad", ["", "a\x00b"])
def test_an_empty_path_or_one_with_a_nul_byte_is_refused_before_anything_is_sent(bad):
    sftp = FakeSftp()
    sftp.opened = []
    files = shell_with(sftp).files

    for call in (files.list, files.stat, files.remove, files.read):
        with pytest.raises(ValueError):
            call(bad)

    assert sftp.opened == [] and sftp.removed == []


def test_read_with_max_bytes_returns_at_most_that_many_bytes_from_the_start():
    sftp = FakeSftp()
    sftp.data["a.txt"] = b"alpha!"
    files = shell_with(sftp).files

    assert files.read("a.txt", max_bytes=3) == b"alp"
    assert files.read("a.txt", max_bytes=100) == b"alpha!"
    assert files.read("a.txt") == b"alpha!"


@pytest.mark.parametrize("bad", [0, -1, 1.5, True, "3"])
def test_read_rejects_a_max_bytes_that_is_not_a_positive_whole_number(bad):
    sftp = FakeSftp()
    sftp.data["a.txt"] = b"x"

    with pytest.raises(ValueError, match="max_bytes"):
        shell_with(sftp).files.read("a.txt", max_bytes=bad)

    assert sftp.opened == []


def test_a_missing_file_on_read_is_an_ssh_error_that_names_the_path_and_still_a_file_not_found():
    with pytest.raises(SshError, match=r"proj/missing\.txt.*no such file") as caught:
        shell_with(FakeSftp()).files.read("proj/missing.txt")

    # Code written before SshError existed caught FileNotFoundError: it still does.
    assert isinstance(caught.value, FileNotFoundError)
    assert isinstance(caught.value, OSError)


def test_a_permission_error_on_read_is_still_a_permission_error():
    sftp = FakeSftp()
    sftp.denied.add("locked")

    with pytest.raises(SshError) as caught:
        shell_with(sftp).files.read("locked", max_bytes=10)

    assert isinstance(caught.value, PermissionError)


def test_every_ssh_layer_error_is_an_ssh_error_and_a_krova_error():
    for cls in (
        HostKeyMismatchError,
        PrivateKeyError,
        RunTimeoutError,
        ProcessError,
        PortWaitTimeout,
    ):
        assert issubclass(cls, SshError) and issubclass(cls, KrovaError)
