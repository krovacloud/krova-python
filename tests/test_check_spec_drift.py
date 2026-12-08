"""The spec drift script: 0 for equal files, 1 for drift, 2 when Node's files cannot be read."""

from __future__ import annotations

import shutil
from pathlib import Path

import check_spec_drift

ROOT = Path(__file__).resolve().parent.parent


def node_checkout(tmp_path: Path) -> Path:
    spec = tmp_path / "packages" / "sdk" / "spec"
    spec.mkdir(parents=True)
    shutil.copy(ROOT / "krova" / "sandbox" / "krova-spec-v1.json", spec / "krova-spec-v1.json")
    shutil.copy(ROOT / "tests" / "data" / "node-vectors.json", spec / "vectors.json")
    return tmp_path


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
