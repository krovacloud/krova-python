"""The same sync against a real OpenSSH ``sshd`` and its login shell instead of the test server.
Skipped when this machine has no ``sshd``, or lacks ``sha256sum``, ``xargs`` or ``find``."""

from __future__ import annotations

import pytest
from conftest import skip_on_macos_bsd_chmod
from sshd_helper import SSHD, start_sshd, tools_missing

pytestmark = pytest.mark.skipif(
    SSHD is None or bool(tools_missing()), reason="needs sshd, sha256sum, xargs and find"
)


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


@skip_on_macos_bsd_chmod
def test_push_a_no_op_second_push_a_one_file_change_delete_and_pull(shell, tmp_path):
    local = tmp_path / "local"
    dest = tmp_path / "remote" / "app"
    (local / "src").mkdir(parents=True)
    (local / "odd name").mkdir()
    (local / "bin").mkdir()
    (local / "a.txt").write_text("A")
    (local / "src/b.txt").write_text("B")
    (local / "bin/run.sh").write_text("#!/bin/sh\n")
    (local / "bin/run.sh").chmod(0o755)
    (local / "odd name/it's $(id).txt").write_text("q")

    first = shell.files.sync(local, str(dest))

    assert len(first.transferred) == 4 and first.unchanged == 0
    assert (dest / "bin/run.sh").stat().st_mode & 0o777 == 0o755
    assert (dest / "odd name/it's $(id).txt").read_text() == "q"

    second = shell.files.sync(local, str(dest))

    assert second.transferred == [] and second.unchanged == 4

    (local / "a.txt").write_text("A2")

    assert shell.files.sync(local, str(dest)).transferred == ["a.txt"]

    (dest / "stray.txt").write_text("s")
    (dest / "node_modules/x").mkdir(parents=True)
    (dest / "node_modules/x/y.js").write_text("n")

    deleted = shell.files.sync(local, str(dest), delete=True)

    assert deleted.deleted == ["stray.txt"]
    assert (dest / "node_modules/x/y.js").exists()

    (dest / "out/log").mkdir(parents=True)
    (dest / "out/result.xml").write_text("<ok/>")
    (dest / "out/log/run.txt").write_text("log")

    pulled = shell.files.sync(local, str(dest), pull=["out"])

    assert pulled.transferred == ["out/log/run.txt", "out/result.xml"]
    assert (local / "out/result.xml").read_text() == "<ok/>"
