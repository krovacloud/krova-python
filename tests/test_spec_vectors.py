"""The shared golden vectors: the Node reader and this one must agree on every canonical string,
every hash and every validation verdict.

``tests/data/node-vectors.json`` is a byte-for-byte copy of krova-node's
``packages/sdk/spec/vectors.json`` at ``main``.
``tests/data/node-spec.pin.json`` records the git blob id of that file and of the schema
``krova/sandbox/krova-spec-v1.json``, and a test recomputes both, so editing either copy without
syncing it from Node fails here. ``scripts/check_spec_drift.py`` compares them with Node's own
files.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from krova.sandbox import SpecError, canonical_json, spec_hash, validate_spec

ROOT = Path(__file__).resolve().parent.parent
VECTORS_FILE = ROOT / "tests" / "data" / "node-vectors.json"
SCHEMA_FILE = ROOT / "krova" / "sandbox" / "krova-spec-v1.json"
PIN_FILE = ROOT / "tests" / "data" / "node-spec.pin.json"
VECTORS = json.loads(VECTORS_FILE.read_text(encoding="utf-8"))


def blob_id(data: bytes) -> str:
    """The git blob id of a file's bytes, which GitHub shows as the file's ``sha``."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def test_the_copies_are_the_files_node_published():
    pin = json.loads(PIN_FILE.read_text(encoding="utf-8"))
    assert blob_id(VECTORS_FILE.read_bytes()) == pin["vectors"]["blob"]
    assert blob_id(SCHEMA_FILE.read_bytes()) == pin["schema"]["blob"]


@pytest.mark.parametrize(
    "case", VECTORS["hash"]["canonicalJsonCases"], ids=lambda c: str(c["value"])
)
def test_canonical_json_writes_the_same_text_as_node(case):
    if "error" in case:
        with pytest.raises(TypeError, match="integer"):
            canonical_json(case["value"])
    else:
        assert canonical_json(case["value"]) == case["canonical"]


@pytest.mark.parametrize("case", VECTORS["hash"]["cases"], ids=lambda c: c["name"])
def test_every_hash_vector_gives_the_same_canonical_string_and_hash(case):
    from krova.sandbox import hash_inputs

    spec = validate_spec(case["spec"], default_name="demo").spec
    files = case.get("fileContents", {})

    def read(file):
        assert file.from_ in files, f"the vector gives no bytes for {file.from_}"
        return files[file.from_].encode("utf-8")

    assert canonical_json(hash_inputs(spec, read)) == case["canonical"]
    assert spec_hash(spec, read) == case["hash"]


@pytest.mark.parametrize("case", VECTORS["ownerId"]["cases"], ids=lambda c: c["name"])
def test_every_owner_id_vector_gives_the_same_sandbox_id_byte_for_byte(case):
    from krova.sandbox import sandbox_owner_id

    key = case["key"]
    for as_text_or_bytes in (key, key.encode("utf-8")):
        got = sandbox_owner_id(case["spaceId"], case["sandbox"], as_text_or_bytes, case["cubeId"])
        assert got == case["id"]


@pytest.mark.parametrize("case", VECTORS["builder"]["id"]["cases"], ids=lambda c: c["name"])
def test_every_builder_id_vector_gives_the_same_id_byte_for_byte(case):
    from krova.sandbox import builder_owner_id

    key = case["privateKey"]
    for as_text_or_bytes in (key, key.encode("utf-8")):
        got = builder_owner_id(case["spaceId"], case["hash"], as_text_or_bytes, case["cubeId"])
        assert got == case["id"]


def test_the_default_max_template_age_matches_node():
    from krova.sandbox import DEFAULT_MAX_TEMPLATE_AGE_DAYS

    assert DEFAULT_MAX_TEMPLATE_AGE_DAYS == VECTORS["builder"]["maxTemplateAgeDays"]


def test_the_owner_id_cases_cover_lf_crlf_padding_an_indent_and_a_key_that_is_not_pem():
    names = [c["name"] for c in VECTORS["ownerId"]["cases"]]
    assert len(names) == 5
    assert "CRLF" in names[1] and "indented" in names[3] and "not PEM" in names[4]


def test_the_vectors_cover_non_ascii_quotes_newlines_and_code_point_order():
    text = json.dumps(VECTORS["hash"]["cases"], ensure_ascii=False)
    assert "héllo" in text
    assert '\\"q\\"' in text
    assert "\\nline" in text
    assert "😀" in text and "～" in text


@pytest.mark.parametrize("case", VECTORS["dockerfile"]["cases"], ids=lambda c: c["name"])
def test_every_dockerfile_vector_gives_the_same_setup_or_error(case, tmp_path):
    from krova.sandbox import DockerfileError, dockerfile_to_setup, parse_dockerfile

    for name, text in (case.get("fileContents") or {}).items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    if "error" in case:
        with pytest.raises(DockerfileError) as caught:
            dockerfile_to_setup(parse_dockerfile(case["dockerfile"]), context_dir=str(tmp_path))
        assert case["error"] in str(caught.value)
        return
    out = dockerfile_to_setup(parse_dockerfile(case["dockerfile"]), context_dir=str(tmp_path))
    assert out.image == case["image"]
    assert out.setup == case["setup"]
    assert [{"path": f.path, "mode": f.mode} for f in out.files] == case["files"]


@pytest.mark.parametrize("case", VECTORS["validation"]["cases"], ids=lambda c: c["name"])
def test_every_validation_vector_gives_the_same_verdict_and_first_path(case):
    options = {"default_name": case["defaultName"]} if "defaultName" in case else {}
    if case["valid"]:
        validate_spec(case["spec"], **options)
        return
    with pytest.raises(SpecError) as caught:
        validate_spec(case["spec"], **options)
    assert caught.value.issues[0].path == case["path"]
