"""The spec drift script: 0 for equal files, 1 for drift, 2 when Node's files cannot be read."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import check_spec_drift

ROOT = Path(__file__).resolve().parent.parent
PIN = ROOT / "tests" / "data" / "node-spec.pin.json"


def node_checkout(tmp_path: Path) -> Path:
    spec = tmp_path / "packages" / "sdk" / "spec"
    spec.mkdir(parents=True)
    shutil.copy(ROOT / "krova" / "sandbox" / "krova-spec-v1.json", spec / "krova-spec-v1.json")
    shutil.copy(ROOT / "tests" / "data" / "node-vectors.json", spec / "vectors.json")
    return tmp_path


def local_files() -> dict[str, bytes]:
    return {
        node_path: (ROOT / local_path).read_bytes()
        for local_path, node_path in check_spec_drift.PAIRS
    }


def pin_commit(tmp_path: Path, monkeypatch, commit: str) -> None:
    pin = tmp_path / "node-spec.pin.json"
    pin.write_text(json.dumps({"commit": commit}), encoding="utf-8")
    monkeypatch.setattr(check_spec_drift, "PIN_PATH", pin)


def test_equal_files_pass(tmp_path, capsys):
    assert check_spec_drift.main(["--node-dir", str(node_checkout(tmp_path))]) == 0


def test_a_changed_vector_is_drift_and_names_the_file(tmp_path, capsys):
    node = node_checkout(tmp_path)
    vectors = node / "packages" / "sdk" / "spec" / "vectors.json"
    vectors.write_bytes(vectors.read_bytes().replace(b"the smallest spec", b"the tiniest spec", 1))

    assert check_spec_drift.main(["--node-dir", str(node)]) == 1
    assert "tests/data/node-vectors.json differs" in capsys.readouterr().err


def test_a_changed_schema_is_drift(tmp_path):
    node = node_checkout(tmp_path)
    schema = node / "packages" / "sdk" / "spec" / "krova-spec-v1.json"
    schema.write_bytes(schema.read_bytes() + b" ")

    assert check_spec_drift.main(["--node-dir", str(node)]) == 1


def test_a_missing_node_file_is_not_a_verdict(tmp_path):
    assert check_spec_drift.main(["--node-dir", str(tmp_path)]) == 2


def test_the_pin_names_the_node_commit():
    pin = json.loads(PIN.read_text(encoding="utf-8"))
    commit = pin["commit"]

    assert len(commit) == 40
    assert set(commit) <= set("0123456789abcdef")
    assert commit in pin["readFrom"]


def test_default_main_falls_back_to_the_pinned_commit_when_it_is_ahead(
    tmp_path, monkeypatch, capsys
):
    commit = "a" * 40
    pin_commit(tmp_path, monkeypatch, commit)
    files = local_files()

    def fake_fetch(ref: str, node_path: str, node_dir: Path | None) -> bytes:
        if ref == "main":
            return b"old main copy"
        assert ref == commit
        return files[node_path]

    monkeypatch.setattr(check_spec_drift, "fetch", fake_fetch)

    assert check_spec_drift.main([]) == 0
    out = capsys.readouterr().out
    assert f"Pinned ahead of Node main pending merge (commit {commit})" in out


def test_a_change_after_the_pinned_commit_is_still_drift(tmp_path, monkeypatch, capsys):
    commit = "b" * 40
    pin_commit(tmp_path, monkeypatch, commit)

    def fake_fetch(ref: str, node_path: str, node_dir: Path | None) -> bytes:
        if ref == "main":
            return b"old main copy"
        return b"changed after the pin"

    monkeypatch.setattr(check_spec_drift, "fetch", fake_fetch)

    assert check_spec_drift.main([]) == 1
    err = capsys.readouterr().err
    assert "differs from krova-node" in err
    assert commit in err


def test_an_explicit_ref_never_falls_back_to_the_pin(tmp_path, monkeypatch, capsys):
    pin_commit(tmp_path, monkeypatch, "c" * 40)
    calls: list[str] = []

    def fake_fetch(ref: str, node_path: str, node_dir: Path | None) -> bytes:
        calls.append(ref)
        return b"other copy"

    monkeypatch.setattr(check_spec_drift, "fetch", fake_fetch)
    for argv in (["--ref", "main"], ["--ref", "other"]):
        calls.clear()
        assert check_spec_drift.main(argv) == 1
        assert calls == [argv[1], argv[1]]
        assert "Pinned ahead" not in capsys.readouterr().out
