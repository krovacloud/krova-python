"""Spec drift gate for the krova Python SDK.

The v1 spec schema (``krova/sandbox/krova-spec-v1.json``) and the shared golden vectors
(``tests/data/node-vectors.json``) are byte-for-byte copies of krova-node's
``packages/sdk/spec/krova-spec-v1.json`` and ``packages/sdk/spec/vectors.json``. This script
compares both copies with the files on krova-node's ``main`` (or another ref), so the Node and
Python readers cannot drift apart without a red check. The tests check the other half: that the
copies still equal the pin in ``tests/data/node-spec.pin.json``.

    python3 scripts/check_spec_drift.py [--ref REF] [--node-dir PATH]

Exit codes are distinct on purpose. A green run must mean "compared with Node", never "could not
reach it".

    0  both copies equal Node's files
    1  drift: a copy differs from Node's file
    2  could not read Node's files (no network, or the ref has no such file yet): NOT a verdict

``--node-dir`` reads the files from a local krova-node checkout instead of GitHub.
"""

from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--ref", default="main", help="krova-node branch, tag or commit")
    parser.add_argument("--node-dir", type=Path, help="a local krova-node checkout")
    args = parser.parse_args(argv)

    drifted: list[str] = []
    for local_path, node_path in PAIRS:
        try:
            node = fetch(args.ref, node_path, args.node_dir)
        except (OSError, urllib.error.URLError) as error:
            print(
                f"Could not read {node_path} at {args.ref}: {error}. NOT checked.", file=sys.stderr
            )
            return 2
        if not compare((ROOT / local_path).read_bytes(), node):
            drifted.append(f"{local_path} differs from krova-node {node_path} at {args.ref}")
    if drifted:
        print("\n".join(drifted), file=sys.stderr)
        print(
            "Copy Node's files again, update tests/data/node-spec.pin.json, and port any change "
            "of behavior.",
            file=sys.stderr,
        )
        return 1
    print(f"Both spec files equal krova-node's at {args.ref}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
