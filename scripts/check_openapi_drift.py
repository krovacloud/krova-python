"""OpenAPI drift gate for the krova Python SDK.

``openapi.json`` is a SNAPSHOT of the spec krova.cloud serves at /api/v1/openapi.json, and
``krova/_generated`` is generated from it by ``scripts/generate.sh``. Nothing in the API repo
pushes the spec here, so the snapshot only moves when a human copies it. This script fetches the
live spec, normalizes both documents the same way (object keys sorted) and refuses to pass when
they differ. It mirrors ``scripts/check-openapi-drift.mjs`` in krova-node.

    python3 scripts/check_openapi_drift.py

Exit codes are distinct on purpose. A green run must mean "verified against the live spec",
never "could not reach it".

    0  the snapshot matches the live spec
    1  drift: the documents differ, or a pending pointer is stale
    2  could not reach or parse the live spec, or openapi-pending.json is malformed or too
       broad: NOT a drift verdict

Set KROVA_API_BASE to check a preview deployment or a local server.

Refresh the snapshot with ``curl -fsSL https://krova.cloud/api/v1/openapi.json -o openapi.json``
and then run ``bash scripts/generate.sh``. Do not rewrite it from this script: the key order of
the served document decides the field order of the generated models.

PENDING API CHANGES. A method for an endpoint that krova-cloud has merged but not yet deployed
needs the NEW spec in the snapshot, and the live spec cannot match it until the deploy.
``openapi-pending.json`` lists JSON Pointers (RFC 6901) into the spec that are allowed to differ
for that window. The check removes them from BOTH documents before comparing, so everything else
is still held to equality, and it says which pointers it skipped. Empty the list after the
krova-cloud deploy. A pointer whose live value already equals the snapshot's is STALE, and the
check exits 1 until it is removed.

Pointers must be narrow: ``/paths/<path>/<method>`` or deeper, one new schema
``/components/schemas/<Schema>``, a schema example ``/components/schemas/<Schema>/example`` or
deeper, ``/components/schemas/<Schema>/properties/<field>`` or deeper, or the ``required`` list
of one schema, ``/components/schemas/<Schema>/required``, or ``/tags`` (display metadata only).
Anything broader exits 2.
"""

from __future__ import annotations

import copy
import json
import os
import sys
import urllib.request
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
METHODS = frozenset({"get", "put", "post", "delete", "options", "head", "patch", "trace"})


class Abort(Exception):
    """Stop with this exit code and message: the check could not give a drift verdict."""

    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def sort_keys(value: Any) -> Any:
    if isinstance(value, list):
        return [sort_keys(v) for v in value]
    if isinstance(value, dict):
        return {k: sort_keys(value[k]) for k in sorted(value)}
    return value


def serialize(doc: Any) -> str:
    return json.dumps(sort_keys(doc), indent=2, ensure_ascii=False) + "\n"


def parse_pointer(pointer: str) -> list[str]:
    if not pointer.startswith("/"):
        raise Abort(2, f'"{pointer}" is not a JSON Pointer (must start with "/").')
    return [part.replace("~1", "/").replace("~0", "~") for part in pointer[1:].split("/")]


def check_narrow(pointer: str, keys: list[str]) -> None:
    operation = keys[0] == "paths" and len(keys) >= 3 and keys[2] in METHODS
    # One whole schema is the narrowest way to declare a schema the live API does not serve yet.
    schema = keys[0] == "components" and keys[1:2] == ["schemas"] and len(keys) == 3
    # Schema examples carry no generated types, so one schema's example (or a field inside it)
    # can be pending without hiding its shape.
    example = keys[0] == "components" and keys[1:2] == ["schemas"]
    example = example and keys[3:4] == ["example"] and len(keys) >= 4
    field = keys[0] == "components" and keys[1:2] == ["schemas"] and keys[3:4] == ["properties"]
    field = field and len(keys) >= 5
    required = keys[0] == "components" and keys[1:2] == ["schemas"] and keys[3:] == ["required"]
    # The top-level tag list carries only display metadata; it never feeds generated SDK types.
    tag_list = keys == ["tags"]
    if operation or schema or example or field or required or tag_list:
        return
    raise Abort(
        2,
        f'"{pointer}" is too broad. Use /paths/<path>/<method> or deeper, '
        "/components/schemas/<Schema>, /components/schemas/<Schema>/example or deeper, "
        "/components/schemas/<Schema>/properties/<field> or deeper, "
        "/components/schemas/<Schema>/required, or /tags.",
    )


_MISSING = object()


def get_at(doc: Any, keys: list[str]) -> Any:
    node = doc
    for key in keys:
        if isinstance(node, dict) and key in node:
            node = node[key]
        elif isinstance(node, list) and key.isdigit() and 0 <= int(key) < len(node):
            node = node[int(key)]
        else:
            return _MISSING
    return node


def without_pointers(doc: dict, pointers: list[str]) -> dict:
    """A deep copy of ``doc`` without the value at each pointer. A pointer whose parent is
    missing is skipped: the pending entry may name something only one side has."""
    result = copy.deepcopy(doc)
    for pointer in pointers:
        keys = parse_pointer(pointer)
        parent = get_at(result, keys[:-1])
        if isinstance(parent, dict):
            parent.pop(keys[-1], None)
            # Dropping the only operation of a path leaves an empty path object on one side and
            # no key on the other; that is not a difference worth reporting.
            if keys[0] == "paths" and len(keys) == 3 and not parent:
                result["paths"].pop(keys[1], None)
        elif isinstance(parent, list) and keys[-1].isdigit():
            index = int(keys[-1])
            if 0 <= index < len(parent):
                parent.pop(index)
    return result


def load_pending(path: Path) -> list[str]:
    try:
        text = path.read_text()
    except FileNotFoundError:
        return []
    except OSError as err:
        raise Abort(2, f"could not read it: {err}") from err
    try:
        parsed = json.loads(text)
    except ValueError as err:
        raise Abort(2, f"could not read it: {err}") from err
    ignore = parsed.get("ignore") if isinstance(parsed, dict) else None
    if not isinstance(ignore, list) or not all(isinstance(p, str) for p in ignore):
        raise Abort(2, '"ignore" must be an array of JSON Pointer strings.')
    for pointer in ignore:
        check_narrow(pointer, parse_pointer(pointer))
    return ignore


def fetch_spec(url: str) -> dict:
    request = urllib.request.Request(
        url, headers={"accept": "application/json", "user-agent": "krova-python-drift-check"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
        return json.load(response)


def required_sets(doc: Any) -> dict[str, str]:
    found: dict[str, str] = {}

    def walk(node: Any, path: str) -> None:
        if isinstance(node, list):
            for i, item in enumerate(node):
                walk(item, f"{path}[{i}]")
        elif isinstance(node, dict):
            for key, value in node.items():
                if key == "required" and isinstance(value, list) and all(
                    isinstance(e, str) for e in value
                ):
                    found[path or "."] = ", ".join(sorted(value))
                else:
                    walk(value, f"{path}.{key}" if path else key)

    walk(doc, "")
    return found


def report_lines(live: dict, snapshot: dict) -> list[str]:
    lines: list[str] = []
    live_paths, snap_paths = set(live.get("paths", {})), set(snapshot.get("paths", {}))
    added, removed = sorted(live_paths - snap_paths), sorted(snap_paths - live_paths)
    if added:
        lines.append(f"  new operations not in the snapshot: {', '.join(added)}")
    if removed:
        lines.append(f"  operations the API no longer serves: {', '.join(removed)}")
    live_schemas = set(live.get("components", {}).get("schemas", {}))
    snap_schemas = set(snapshot.get("components", {}).get("schemas", {}))
    if live_schemas - snap_schemas:
        lines.append(f"  new schemas: {', '.join(sorted(live_schemas - snap_schemas))}")
    if snap_schemas - live_schemas:
        lines.append(f"  dropped schemas: {', '.join(sorted(snap_schemas - live_schemas))}")
    live_required, snap_required = required_sets(live), required_sets(snapshot)
    for path, value in live_required.items():
        if snap_required.get(path) != value:
            lines.append(f"  required set changed at {path}")
            lines.append(f"      live: {value}")
            lines.append(f"      snapshot: {snap_required.get(path, '(absent)')}")
    for path in snap_required:
        if path not in live_required:
            lines.append(f"  required set only in the snapshot: {path}")
    return lines


def run(
    snapshot_path: Path,
    pending_path: Path,
    url: str,
    fetch: Callable[[str], dict] = fetch_spec,
) -> int:
    try:
        pending = load_pending(pending_path)
    except Abort as err:
        print(f"{pending_path.name}: {err.message}", file=sys.stderr)
        return err.code

    try:
        live = fetch(url)
    except Exception as err:  # a fetch or parse failure is "could not check", never a pass
        print(f"Could not fetch {url}: {err}", file=sys.stderr)
        return 2
    snapshot = json.loads(snapshot_path.read_text())

    live_doc = without_pointers(live, pending)
    snapshot_doc = without_pointers(snapshot, pending)

    def value_text(doc: dict, pointer: str) -> str:
        value = get_at(doc, parse_pointer(pointer))
        return serialize(None if value is _MISSING else value)

    stale = [p for p in pending if value_text(live, p) == value_text(snapshot, p)]
    skipped = [p for p in pending if p not in stale]

    def report_stale() -> None:
        print(
            f"These pending pointer(s) in {pending_path.name} are already live or point at "
            "nothing; remove them:",
            file=sys.stderr,
        )
        for pointer in stale:
            print(f"  {pointer}", file=sys.stderr)

    live_text, snapshot_text = serialize(live_doc), serialize(snapshot_doc)
    if live_text == snapshot_text:
        if stale:
            report_stale()
            return 1
        print(f"{snapshot_path.name} matches {url}")
        if skipped:
            print(
                f"Skipped {len(skipped)} pending pointer(s) the live API does not serve yet "
                f"({pending_path.name}):"
            )
            for pointer in skipped:
                print(f"  {pointer}")
            print("Those parts were NOT verified against the live API.")
            print("Empty the ignore list after the krova-cloud deploy.")
        return 0

    if stale:
        report_stale()
    live_lines, snapshot_lines = Counter(live_text.split("\n")), Counter(snapshot_text.split("\n"))
    changed = sum(((live_lines - snapshot_lines) + (snapshot_lines - live_lines)).values())
    print(f"DRIFT: {snapshot_path.name} no longer matches {url}", file=sys.stderr)
    print("", file=sys.stderr)
    lines = report_lines(live_doc, snapshot_doc)
    if lines:
        print("Type-affecting differences:", file=sys.stderr)
        for line in lines:
            print(line, file=sys.stderr)
        print("", file=sys.stderr)
    print(f"{changed} normalized line(s) differ in total.", file=sys.stderr)
    print("", file=sys.stderr)
    print("Refresh with:", file=sys.stderr)
    print(f"  curl -fsSL {url} -o openapi.json", file=sys.stderr)
    print("  bash scripts/generate.sh", file=sys.stderr)
    print("", file=sys.stderr)
    print(
        "If the snapshot is deliberately ahead of the live API (a method for an endpoint that is "
        f'merged but not deployed), list those spec pointers in "ignore" in {pending_path.name}.',
        file=sys.stderr,
    )
    return 1


def main() -> int:
    base = os.environ.get("KROVA_API_BASE", "https://krova.cloud").rstrip("/")
    return run(
        ROOT / "openapi.json",
        ROOT / "openapi-pending.json",
        f"{base}/api/v1/openapi.json",
    )


if __name__ == "__main__":
    sys.exit(main())
