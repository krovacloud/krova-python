"""The OpenAPI drift gate (scripts/check_openapi_drift.py), run against local documents."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_openapi_drift.py"
_spec = importlib.util.spec_from_file_location("check_openapi_drift", SCRIPT)
assert _spec and _spec.loader
drift = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(drift)

URL = "https://example.test/api/v1/openapi.json"
CUBES_PARAMS = "/paths/~1spaces~1{spaceId}~1cubes/get/parameters"


def spec(**extra_paths: dict) -> dict:
    return {
        "openapi": "3.1.0",
        "paths": {
            "/regions": {"get": {"summary": "Regions"}},
            "/spaces/{spaceId}/cubes": {
                "get": {"parameters": [{"name": "spaceId"}], "responses": {"200": {}}},
            },
            **extra_paths,
        },
        "components": {"schemas": {"Cube": {"required": ["id", "name"]}}},
    }


def run(tmp_path: Path, live: object, snapshot: dict, pending: object = None, *, fail=False):
    snapshot_path = tmp_path / "openapi.json"
    pending_path = tmp_path / "openapi-pending.json"
    snapshot_path.write_text(json.dumps(snapshot))
    if pending is not None:
        pending_path.write_text(pending if isinstance(pending, str) else json.dumps(pending))

    def fetch(url: str) -> dict:
        if fail:
            raise OSError("connection refused")
        assert url == URL
        return live  # type: ignore[return-value]

    return drift.run(snapshot_path, pending_path, URL, fetch)


def test_equal_documents_pass_even_when_keys_are_in_another_order(tmp_path, capsys):
    live = spec()
    reordered = json.loads(json.dumps(live, sort_keys=True))

    assert run(tmp_path, live, reordered) == 0
    assert "matches" in capsys.readouterr().out


def test_a_new_operation_is_drift_and_is_named(tmp_path, capsys):
    live = spec(**{"/images": {"get": {}}})

    assert run(tmp_path, live, spec()) == 1
    assert "/images" in capsys.readouterr().err


def test_a_changed_required_set_is_drift_and_is_reported(tmp_path, capsys):
    live = spec()
    live["components"]["schemas"]["Cube"]["required"] = ["id"]

    assert run(tmp_path, live, spec()) == 1
    assert "required set changed" in capsys.readouterr().err


def test_an_unreachable_spec_is_exit_2_never_a_pass(tmp_path, capsys):
    assert run(tmp_path, spec(), spec(), fail=True) == 2
    assert "Could not fetch" in capsys.readouterr().err


def test_a_pending_pointer_skips_a_known_difference_and_says_so(tmp_path, capsys):
    snapshot = spec()
    snapshot["paths"]["/spaces/{spaceId}/cubes"]["get"]["parameters"].append({"name": "page"})

    assert run(tmp_path, spec(), snapshot, {"ignore": [CUBES_PARAMS]}) == 0
    out = capsys.readouterr().out
    assert CUBES_PARAMS in out
    assert "NOT verified" in out


def test_a_pending_pointer_can_address_one_parameter_description_by_index(tmp_path, capsys):
    live = spec()
    live["paths"]["/spaces/{spaceId}/cubes"]["get"]["parameters"][0]["description"] = "Old"
    snapshot = spec()
    snapshot["paths"]["/spaces/{spaceId}/cubes"]["get"]["parameters"][0]["description"] = "New"
    pointer = CUBES_PARAMS + "/0/description"

    assert run(tmp_path, live, snapshot, {"ignore": [pointer]}) == 0
    assert pointer in capsys.readouterr().out


def test_a_pending_pointer_does_not_hide_other_differences(tmp_path):
    snapshot = spec()
    snapshot["paths"]["/spaces/{spaceId}/cubes"]["get"]["parameters"].append({"name": "page"})
    live = spec(**{"/images": {"get": {}}})

    assert run(tmp_path, live, snapshot, {"ignore": [CUBES_PARAMS]}) == 1


def test_a_pointer_the_live_api_already_serves_is_stale_and_fails(tmp_path, capsys):
    assert run(tmp_path, spec(), spec(), {"ignore": [CUBES_PARAMS]}) == 1
    assert "remove them" in capsys.readouterr().err


@pytest.mark.parametrize(
    "pointer",
    [
        "",
        "paths",
        "/paths",
        "/components/schemas",
        "/components/schemas/Cube/properties",
        "/components/schemas/Cube/type",
        "/paths/~1regions",
    ],
)
def test_a_pointer_that_is_not_narrow_is_exit_2(tmp_path, pointer):
    assert run(tmp_path, spec(), spec(), {"ignore": [pointer]}) == 2


def test_a_new_schema_can_be_pending_as_a_whole(tmp_path):
    snapshot = spec()
    snapshot["components"]["schemas"]["NewThing"] = {"type": "object"}
    pointer = "/components/schemas/NewThing"

    assert run(tmp_path, spec(), snapshot, {"ignore": [pointer]}) == 0
    elsewhere = tmp_path / "no-pending"
    elsewhere.mkdir()
    assert run(elsewhere, spec(), snapshot) == 1


def test_a_schema_example_can_be_pending_without_hiding_its_shape(tmp_path):
    snapshot = spec()
    snapshot["components"]["schemas"]["Cube"]["example"] = {"id": "cube_1"}
    pointer = "/components/schemas/Cube/example"

    assert run(tmp_path, spec(), snapshot, {"ignore": [pointer]}) == 0
    elsewhere = tmp_path / "no-pending"
    elsewhere.mkdir()
    assert run(elsewhere, spec(), snapshot) == 1


def test_a_pending_pointer_may_name_the_required_list_of_one_schema(tmp_path):
    snapshot = spec()
    snapshot["components"]["schemas"]["Cube"]["required"] = ["id", "name", "isTemplate"]
    pointer = "/components/schemas/Cube/required"

    assert run(tmp_path, spec(), snapshot, {"ignore": [pointer]}) == 0
    elsewhere = tmp_path / "no-pending"
    elsewhere.mkdir()
    assert run(elsewhere, spec(), snapshot) == 1  # without the pointer it is drift


@pytest.mark.parametrize("pending", ["not json", {"ignore": "x"}, {"ignore": [1]}, {}])
def test_a_malformed_pending_file_is_exit_2(tmp_path, pending):
    assert run(tmp_path, spec(), spec(), pending) == 2


def test_a_missing_pending_file_is_fine(tmp_path):
    assert run(tmp_path, spec(), spec()) == 0


def test_the_committed_snapshot_and_pending_file_are_well_formed():
    root = SCRIPT.parent.parent
    snapshot = json.loads((root / "openapi.json").read_text())
    pending = drift.load_pending(root / "openapi-pending.json")

    assert snapshot["paths"]
    for pointer in pending:
        drift.check_narrow(pointer, drift.parse_pointer(pointer))
