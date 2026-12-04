"""The parity guard: every public REST operation has a Python method, and every option it has is a
keyword argument of that method.

``openapi.json`` is the contract and ``parity.json`` binds it to the hand-written layer. The
manifest is keyed ``"METHOD /path"``. An entry is either ``{"skip": "<why>"}`` or

- ``method``: a dotted path from the client, for example ``"cubes.create"``;
- ``query``, ``body`` and ``headers``: each API field name (a query parameter, a top-level body
  property or a header) mapped to the keyword argument that carries it, a list of keyword
  arguments when one field is spread over several (``resources`` is ``vcpu``, ``ram_gb`` and
  ``disk_gb``), or ``{"skip": "<why>"}``.

A new operation, a new field or a renamed argument fails this test until the manifest says what
Python does with it.
"""

from __future__ import annotations

import inspect
import json
from pathlib import Path
from typing import Any

import pytest

from krova import Krova

ROOT = Path(__file__).resolve().parent.parent
HTTP_METHODS = {"get", "put", "post", "delete", "patch"}
SECTIONS = {"query": "query", "headers": "header"}


def operations(spec: dict) -> dict[str, dict[str, set[str]]]:
    """Each operation of the spec as its query parameters, header parameters and body fields."""
    found: dict[str, dict[str, set[str]]] = {}
    for path, item in spec["paths"].items():
        for method, operation in item.items():
            if method not in HTTP_METHODS:
                continue
            params = operation.get("parameters", [])
            schema = (
                operation.get("requestBody", {})
                .get("content", {})
                .get("application/json", {})
                .get("schema", {})
            )
            found[f"{method.upper()} {path}"] = {
                "query": {p["name"] for p in params if p["in"] == "query"},
                "headers": {p["name"] for p in params if p["in"] == "header"},
                "body": set(schema.get("properties", {})),
            }
    return found


def resolve(client: Any, dotted: str) -> Any:
    target = client
    for part in dotted.split("."):
        target = getattr(target, part)
    return target


def kwargs_of(value: Any) -> list[str]:
    """The keyword arguments a manifest value names; a skip names none."""
    if isinstance(value, dict):
        return []
    return [value] if isinstance(value, str) else list(value)


def check_parity(spec: dict, manifest: dict, client: Any) -> list[str]:
    """Every way the manifest and the spec, or the manifest and the client, disagree."""
    problems: list[str] = []
    spec_ops = operations(spec)

    for key in sorted(spec_ops.keys() - manifest.keys()):
        problems.append(f"{key}: in the spec, not in parity.json")
    for key in sorted(manifest.keys() - spec_ops.keys()):
        problems.append(f"{key}: in parity.json, not in the spec")

    for key in sorted(spec_ops.keys() & manifest.keys()):
        entry = manifest[key]
        if "skip" in entry:
            if not str(entry["skip"]).strip():
                problems.append(f"{key}: a skip needs a reason")
            continue

        try:
            method = resolve(client, entry["method"])
        except (AttributeError, KeyError):
            problems.append(f"{key}: no method {entry.get('method')!r} on the client")
            continue
        parameters = inspect.signature(method).parameters

        for section in ("query", "headers", "body"):
            fields = spec_ops[key][section]
            mapped = entry.get(section, {})
            for name in sorted(fields - mapped.keys()):
                problems.append(f"{key}: {section} field {name!r} is not in parity.json")
            for name in sorted(mapped.keys() - fields):
                problems.append(f"{key}: parity.json maps {section} {name!r}, not in the spec")
            for name, value in mapped.items():
                if isinstance(value, dict) and not str(value.get("skip", "")).strip():
                    problems.append(f"{key}: {section} field {name!r} skip needs a reason")
                for kwarg in kwargs_of(value):
                    if kwarg not in parameters:
                        problems.append(
                            f"{key}: {entry['method']} has no keyword {kwarg!r} for {name!r}"
                        )
    return problems


@pytest.fixture(scope="module")
def spec() -> dict:
    return json.loads((ROOT / "openapi.json").read_text())


@pytest.fixture(scope="module")
def manifest() -> dict:
    return json.loads((ROOT / "parity.json").read_text())


@pytest.fixture(scope="module")
def client() -> Krova:
    return Krova(api_key="kro_test", space_id="spc_1")


def test_the_python_layer_covers_every_operation_and_option_of_the_spec(spec, manifest, client):
    assert check_parity(spec, manifest, client) == []


# The checker itself: a guard that cannot fail guards nothing. -----------------------------------

TINY_SPEC = {
    "paths": {
        "/things": {
            "get": {"parameters": [{"name": "limit", "in": "query"}]},
            "post": {
                "parameters": [{"name": "Idempotency-Key", "in": "header"}],
                "requestBody": {
                    "content": {
                        "application/json": {"schema": {"properties": {"name": {}, "size": {}}}}
                    }
                },
            },
        }
    }
}


class FakeThings:
    def list(self, *, limit=None): ...
    def create(self, *, name, size=None, idempotency_key=None): ...


class FakeClient:
    things = FakeThings()


GOOD = {
    "GET /things": {"method": "things.list", "query": {"limit": "limit"}},
    "POST /things": {
        "method": "things.create",
        "body": {"name": "name", "size": "size"},
        "headers": {"Idempotency-Key": "idempotency_key"},
    },
}


def test_the_checker_passes_a_matching_manifest():
    assert check_parity(TINY_SPEC, GOOD, FakeClient()) == []


def test_the_checker_reports_an_operation_missing_from_the_manifest():
    manifest = {k: v for k, v in GOOD.items() if k != "POST /things"}

    assert check_parity(TINY_SPEC, manifest, FakeClient()) == [
        "POST /things: in the spec, not in parity.json"
    ]


def test_the_checker_reports_an_operation_the_spec_dropped():
    manifest = {**GOOD, "DELETE /things": {"skip": "gone"}}

    assert check_parity(TINY_SPEC, manifest, FakeClient()) == [
        "DELETE /things: in parity.json, not in the spec"
    ]


def test_the_checker_reports_a_body_field_the_manifest_does_not_map():
    manifest = {**GOOD, "POST /things": {**GOOD["POST /things"], "body": {"name": "name"}}}

    assert check_parity(TINY_SPEC, manifest, FakeClient()) == [
        "POST /things: body field 'size' is not in parity.json"
    ]


def test_the_checker_reports_a_missing_idempotency_key_mapping():
    manifest = {**GOOD, "POST /things": {**GOOD["POST /things"], "headers": {}}}

    assert check_parity(TINY_SPEC, manifest, FakeClient()) == [
        "POST /things: headers field 'Idempotency-Key' is not in parity.json"
    ]


def test_the_checker_reports_a_keyword_the_method_lacks():
    manifest = {**GOOD, "GET /things": {"method": "things.list", "query": {"limit": "page_size"}}}

    assert check_parity(TINY_SPEC, manifest, FakeClient()) == [
        "GET /things: things.list has no keyword 'page_size' for 'limit'"
    ]


def test_the_checker_reports_a_method_the_client_lacks():
    manifest = {**GOOD, "GET /things": {"method": "things.nope", "query": {"limit": "limit"}}}

    assert check_parity(TINY_SPEC, manifest, FakeClient()) == [
        "GET /things: no method 'things.nope' on the client"
    ]


def test_the_checker_accepts_a_field_spread_over_several_keywords():
    body = {"name": ["name", "size"], "size": "size"}
    manifest = {**GOOD, "POST /things": {**GOOD["POST /things"], "body": body}}

    assert check_parity(TINY_SPEC, manifest, FakeClient()) == []


def test_the_checker_demands_a_reason_for_a_skip():
    manifest = {**GOOD, "GET /things": {"skip": " "}}

    assert check_parity(TINY_SPEC, manifest, FakeClient()) == ["GET /things: a skip needs a reason"]


def test_the_checker_accepts_a_skipped_field_with_a_reason():
    manifest = {
        **GOOD,
        "POST /things": {
            **GOOD["POST /things"],
            "body": {"name": "name", "size": {"skip": "not offered"}},
        },
    }

    assert check_parity(TINY_SPEC, manifest, FakeClient()) == []
