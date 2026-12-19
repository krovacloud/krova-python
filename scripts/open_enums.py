"""Make the enums that the API sends in a response accept a value the SDK does not know.

Run by ``scripts/generate.sh`` after the generator, so ``krova/_generated`` stays exactly what the
pinned generator and this script make from ``openapi.json`` (CI regenerates it and fails on any
difference). It adds a ``_missing_`` hook to every ``str`` enum in ``krova/_generated/models``
whose file name has no ``_body_`` in it, and an import of ``open_enum_member`` from
``krova/_open_enums.py`` (see that file for why). A ``_body_`` enum is a request argument and stays
closed.

Running it again changes nothing. Only the standard library is used.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "krova" / "_generated" / "models"

IMPORT = "from ..._open_enums import open_enum_member\n"
CLASS = re.compile(r"^class (\w+)\(str, Enum\):$", re.MULTILINE)
STR_METHOD = "    def __str__(self) -> str:\n"


def is_response_side(path: Path) -> bool:
    """A request-body enum is named ``..._body_...``. Every other enum can arrive in a response."""
    return "_body_" not in path.name and not path.name.endswith("_body.py")


def open_up(text: str) -> str | None:
    """The file text with the hook added, or ``None`` when the file has no ``str`` enum or has the
    hook already."""
    match = CLASS.search(text)
    if match is None or "_missing_" in text:
        return None
    if text.count(STR_METHOD) != 1:
        raise ValueError(f"expected one __str__ in the {match[1]} file")
    hook = (
        "    @classmethod\n"
        f'    def _missing_(cls, value: object) -> "{match[1]} | None":\n'
        "        return open_enum_member(cls, value)  # type: ignore[return-value]\n"
        "\n"
    )
    text = text.replace(STR_METHOD, hook + STR_METHOD)
    return text.replace("from enum import Enum\n", "from enum import Enum\n\n" + IMPORT, 1)


def main() -> int:
    changed = 0
    for path in sorted(MODELS.glob("*.py")):
        if not is_response_side(path):
            continue
        text = path.read_text()
        updated = open_up(text)
        if updated is not None:
            path.write_text(updated)
            changed += 1
    print(f"open_enums: {changed} response enums now accept a value they do not list")
    return 0


if __name__ == "__main__":
    sys.exit(main())
