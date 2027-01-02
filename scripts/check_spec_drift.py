"""Spec drift gate for the krova Python SDK.

The v1 spec schema (``krova/sandbox/krova-spec-v1.json``) and the shared golden vectors
(``tests/data/node-vectors.json``) are byte-for-byte copies of krova-node's
``packages/sdk/spec/krova-spec-v1.json`` and ``packages/sdk/spec/vectors.json``. This script
compares both copies with the files on krova-node's ``main`` (or another ref), so the Node and
Python readers cannot drift apart without a red check. The tests check the other half: that the
copies still equal the pin in ``tests/data/node-spec.pin.json``.

While a Node change is pinned ahead of ``main`` pending merge, a default-``main`` run whose copies
differ from ``main`` falls back to the pin's explicit ``commit`` and passes only when both copies
match that commit byte-for-byte. An explicit ``--ref`` or ``--node-dir`` stays strict and never
uses the pin fallback.

    python3 scripts/check_spec_drift.py [--ref REF] [--node-dir PATH]

Exit codes are distinct on purpose. A green run must mean "compared with Node", never "could not
reach it".

    0  both copies equal Node's files (or, on the default ref, the pinned-commit files)
    1  drift: a copy differs from Node's file (and from the pinned commit on the default ref)
    2  could not read Node's files (no network, or the ref has no such file yet): NOT a verdict

``--node-dir`` reads the files from a local krova-node checkout instead of GitHub.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIN_PATH = ROOT / "tests" / "data" / "node-spec.pin.json"
RAW = "https://raw.githubusercontent.com/krovacloud/krova-node/{ref}/{path}"
# (path in this repo, path in krova-node)
PAIRS = (
    ("krova/sandbox/krova-spec-v1.json", "packages/sdk/spec/krova-spec-v1.json"),
    ("tests/data/node-vectors.json", "packages/sdk/spec/vectors.json"),
)


def compare(local: bytes, node: bytes) -> bool:
    """True when the two files are the same bytes."""
    return local == node


def fetch(ref: str, node_path: str, node_dir: Path | None) -> bytes:
    if node_dir is not None:
        return (node_dir / node_path).read_bytes()
    url = RAW.format(ref=ref, path=node_path)
    with urllib.request.urlopen(url, timeout=30) as response:  # noqa: S310 - fixed https host
        return response.read()


def pinned_commit() -> str | None:
    try:
        pin = json.loads(PIN_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    commit = pin.get("commit") if isinstance(pin, dict) else None
    return commit if isinstance(commit, str) and commit.strip() else None


def mismatches_at(ref: str, node_dir: Path | None) -> list[str] | None:
    drifted: list[str] = []
    for local_path, node_path in PAIRS:
        try:
            node = fetch(ref, node_path, node_dir)
        except (OSError, urllib.error.URLError) as error:
            print(f"Could not read {node_path} at {ref}: {error}. NOT checked.", file=sys.stderr)
            return None
        if not compare((ROOT / local_path).read_bytes(), node):
            drifted.append(f"{local_path} differs from krova-node {node_path} at {ref}")
    return drifted


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--ref", default=None, help="krova-node branch, tag or commit (default: main)"
    )
    parser.add_argument("--node-dir", type=Path, help="a local krova-node checkout")
    args = parser.parse_args(argv)
    ref = "main" if args.ref is None else args.ref

    drifted = mismatches_at(ref, args.node_dir)
    if drifted is None:
        return 2
    if not drifted:
        print(f"Both spec files equal krova-node's at {ref}.")
        return 0

    if args.ref is None and args.node_dir is None:
        commit = pinned_commit()
        if commit:
            pinned_drifted = mismatches_at(commit, None)
            if pinned_drifted is None:
                return 2
            if not pinned_drifted:
                print(
                    f"Pinned ahead of Node main pending merge (commit {commit}): "
                    "both spec files match that commit."
                )
                return 0
            drifted = pinned_drifted

    print("\n".join(drifted), file=sys.stderr)
    print(
        "Copy Node's files again, update tests/data/node-spec.pin.json, and port any change "
        "of behavior.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
