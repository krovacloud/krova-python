"""Decide whether the Release workflow should publish a release.

Reads ``version`` from pyproject.toml and prints ``key=value`` lines for ``$GITHUB_OUTPUT``:
release, tag, version, prerelease, create_tag and reason.

Two ways in:
- A push to main (no ``--pushed-tag``): release ``v<version>`` unless that tag or a release for it
  already exists, or the version is lower than the highest existing ``v*`` tag (a re-run of CI on
  an old commit must not publish an old version as the latest). The workflow creates the tag
  together with the release.
- A pushed tag (``--pushed-tag vX.Y.Z``): the tag must equal ``v<version>``. Release it unless a
  release for it already exists.

Nothing here creates, moves or deletes a tag. Needs ``git`` (for the remote tag lookup) and
``gh`` with GH_TOKEN and GH_REPO set (for the release lookup).
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tomllib
from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path

# X.Y.Z, optionally followed by a PEP 440 pre-release (a1, b1, rc1, .dev1) or a "-suffix" that
# starts with a letter. Anything else, such as ".post1" or "-1" (PEP 440 post-releases), is
# rejected so a surprise version cannot publish by accident.
_VERSION = re.compile(
    r"(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)"
    r"(?P<pre>(?:a|b|rc)\d+|\.dev\d+|-[A-Za-z][0-9A-Za-z.-]*)?"
)


def _order(match: re.Match[str]) -> tuple[int, int, int, int]:
    """Sort key: X.Y.Z first, then a final release above any pre-release of the same X.Y.Z.

    Two pre-releases of one X.Y.Z compare equal, which is enough here: only a strictly lower key
    blocks a release.
    """
    core = (int(match["major"]), int(match["minor"]), int(match["patch"]))
    return (*core, 0 if match["pre"] else 1)


def _highest_tag(tags: Collection[str]) -> tuple[str, tuple[int, int, int, int]] | None:
    found = []
    for name in tags:
        match = _VERSION.fullmatch(name.removeprefix("v")) if name.startswith("v") else None
        if match is not None:
            found.append((_order(match), name))
    if not found:
        return None
    key, name = max(found)
    return name, key


@dataclass(frozen=True)
class Plan:
    release: bool
    tag: str
    version: str
    prerelease: bool
    create_tag: bool
    reason: str


def plan(
    version: str,
    *,
    pushed_tag: str | None,
    tag_exists: bool,
    release_exists: bool,
    tags: Collection[str] = (),
) -> Plan:
    match = _VERSION.fullmatch(version)
    if match is None:
        raise ValueError(f"unsupported version {version!r}: expected X.Y.Z, optional pre-release")
    tag = f"v{version}"
    prerelease = match.group("pre") is not None

    def result(release: bool, create_tag: bool, reason: str) -> Plan:
        return Plan(release, tag, version, prerelease, create_tag, reason)

    if pushed_tag is not None:
        if pushed_tag != tag:
            raise ValueError(f"tag {pushed_tag} does not match version {version} in pyproject.toml")
        if release_exists:
            return result(False, False, f"a release for {tag} already exists")
        return result(True, False, f"{tag} was pushed and has no release yet")

    if tag_exists:
        return result(False, False, f"tag {tag} already exists")
    if release_exists:
        return result(False, False, f"a release for {tag} already exists")
    # Re-running CI on an old main commit would otherwise publish an old version as the latest.
    highest = _highest_tag(tags)
    if highest is not None and _order(match) < highest[1]:
        return result(False, False, f"{tag} is older than the existing tag {highest[0]}")
    return result(True, True, f"version {version} has no tag or release yet")


def read_version(pyproject: Path) -> str:
    with pyproject.open("rb") as handle:
        return tomllib.load(handle)["project"]["version"]


def remote_tags(run=subprocess.run) -> set[str]:
    """Names of the ``v*`` tags on origin."""
    command = ["git", "ls-remote", "--tags", "origin", "refs/tags/v*"]
    proc = run(command, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"git ls-remote failed: {proc.stderr.strip()}")
    prefix = "refs/tags/"
    tags = set()
    for line in proc.stdout.splitlines():
        ref = line.split("\t")[-1].removesuffix("^{}")  # annotated tags list a peeled entry too
        name = ref.removeprefix(prefix)
        # Patterns match from the right, so insist on a plain tag name.
        if ref.startswith(prefix) and "/" not in name:
            tags.add(name)
    return tags


def release_exists(tag: str, run=subprocess.run) -> bool:
    proc = run(["gh", "release", "view", tag], capture_output=True, text=True)
    if proc.returncode == 0:
        return True
    if "release not found" in proc.stderr:
        return False
    raise RuntimeError(f"gh release view failed: {proc.stderr.strip()}")


def main(argv: list[str] | None = None, run=subprocess.run) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pyproject", type=Path, default=Path("pyproject.toml"))
    parser.add_argument("--pushed-tag", help="the tag that triggered this run, if any")
    args = parser.parse_args(argv)

    try:
        version = read_version(args.pyproject)
        tag = args.pushed_tag or f"v{version}"
        tags = set() if args.pushed_tag else remote_tags(run=run)
        result = plan(
            version,
            pushed_tag=args.pushed_tag,
            tag_exists=True if args.pushed_tag else tag in tags,
            release_exists=release_exists(tag, run=run),
            tags=tags,
        )
    except (ValueError, RuntimeError) as error:
        print(f"release_plan: {error}", file=sys.stderr)
        return 1

    for key, value in (
        ("release", str(result.release).lower()),
        ("tag", result.tag),
        ("version", result.version),
        ("prerelease", str(result.prerelease).lower()),
        ("create_tag", str(result.create_tag).lower()),
        ("reason", result.reason),
    ):
        print(f"{key}={value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
