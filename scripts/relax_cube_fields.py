"""Copy openapi.json with the sandbox fields of the Cube response made optional.

The API always sends these fields once it is deployed with them, but an older API (or one that
has not deployed them yet) does not. A required field would make the generated ``Cube`` raise
``KeyError`` on such a response, so ``scripts/generate.sh`` generates from this relaxed copy and
the committed ``openapi.json`` stays exactly what the API serves.

Usage: relax_cube_fields.py <openapi.json> <output.json>
"""

import json
import sys

SANDBOX_FIELDS = frozenset(
    {
        "deleteAfter",
        "deleteAt",
        "deleteWhenStopped",
        "idleAction",
        "autoSnapshots",
        "backupOnDelete",
        "labels",
        "sandbox",
    }
)


def main(src: str, dst: str) -> None:
    with open(src) as f:
        spec = json.load(f)
    cube = spec["components"]["schemas"]["Cube"]
    cube["required"] = [name for name in cube["required"] if name not in SANDBOX_FIELDS]
    with open(dst, "w") as f:
        json.dump(spec, f, separators=(",", ":"), ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
