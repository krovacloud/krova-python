"""Write a release version into a pyproject.toml, for the build in the Release workflow.

Usage: set_version.py PYPROJECT VERSION

Only the ``version`` in the ``[project]`` table changes. The workflow runs this on its own checkout
before ``uv build``, so the wheel and sdist carry the released version. The change is never
committed: the version in the repository is a floor (see scripts/release_plan.py).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import release_plan


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pyproject", type=Path)
    parser.add_argument("version")
    args = parser.parse_args(argv)
    try:
        text = release_plan.set_version(args.pyproject.read_text(), args.version)
    except ValueError as error:
        print(f"set_version: {error}", file=sys.stderr)
        return 1
    args.pyproject.write_text(text)
    print(f"set_version: {args.pyproject} now has version {args.version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
