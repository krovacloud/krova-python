"""Decide whether the Release workflow should publish a release, and which version it gets.

Prints ``key=value`` lines for ``$GITHUB_OUTPUT``: release, tag, version, prerelease, create_tag and
reason and warning (empty unless something needs a person). The ``version`` in pyproject.toml is a
floor, not the released version: the workflow injects the version this script picks into the built
wheel and sdist (``scripts/set_version.py``) and never commits it back, because main only takes pull
requests.

Two ways in:
- A push to main (no ``--pushed-tag``): find the highest final ``vX.Y.Z`` tag on origin that is in
  the history of ``--main-ref`` (a stray tag on another branch is never the base). If the
  pyproject version is above it, release exactly the pyproject version (a deliberate minor or major
  bump). Otherwise, if a file that goes into the build changed between that tag's commit and the
  commit under test (``--head``, default HEAD), release the tag's version with the patch plus one.
  Otherwise release nothing. The workflow creates the tag together with the release.
- A pushed tag (``--pushed-tag vX.Y.Z``): the tag is the version. Release it unless a release for
  it already exists, or its commit is not on ``--main-ref`` (default origin/main): a tag is the base
  of every later patch bump, so a typo tag on a stray commit must not become one. It need not match
  pyproject.toml.

With ``--notes-file`` a release also writes its notes there: the wheel install line, plus the merged
pull request titles since the previous release.

Nothing here creates, moves or deletes a tag. Needs ``git`` (the remote tag lookup and the diff
against the previous release, which needs the full history and tags) and ``gh`` with GH_TOKEN and
GH_REPO set (the release lookup).
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tomllib
from collections.abc import Callable, Collection
from dataclasses import dataclass
from pathlib import Path

# X.Y.Z, optionally followed by a PEP 440 pre-release (a1, b1, rc1, .dev1) or a "-suffix" that
# starts with a letter. Anything else, such as ".post1" or "-1" (PEP 440 post-releases), is
# rejected so a surprise version cannot publish by accident.
_VERSION = re.compile(
    r"(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)"
    r"(?P<pre>(?:a|b|rc)\d+|\.dev\d+|-[A-Za-z][0-9A-Za-z.-]*)?"
)

# What ends up in the wheel or in the sdist's package metadata. The wheel holds only krova/, so a
# change under tests/, scripts/, docs or .github/ does not change what a user installs. uv.lock is
# the development environment and is not read by the build. README.md is the package readme but is
# left out on purpose: it points readers at the latest release instead of naming a version, and a
# documentation edit is not worth a release of its own.
_PACKAGE_FILES = frozenset({"pyproject.toml", "LICENSE"})
_PACKAGE_DIRS = ("krova/",)


def _order(match: re.Match[str]) -> tuple[int, int, int, int]:
    """Sort key: X.Y.Z first, then a final release above any pre-release of the same X.Y.Z."""
    core = (int(match["major"]), int(match["minor"]), int(match["patch"]))
    return (*core, 0 if match["pre"] else 1)


def _parse(version: str) -> re.Match[str]:
    match = _VERSION.fullmatch(version)
    if match is None:
        raise ValueError(f"unsupported version {version!r}: expected X.Y.Z, optional pre-release")
    return match


def version_from_tag(tag: str) -> str:
    if not tag.startswith("v") or _VERSION.fullmatch(tag[1:]) is None:
        raise ValueError(f"tag {tag!r} is not a version tag: expected vX.Y.Z, optional pre-release")
    return tag[1:]


def latest_release_tag(tags: Collection[str]) -> str | None:
    """The highest final ``vX.Y.Z`` tag. Pre-release tags and other names are ignored."""
    found = []
    for name in tags:
        match = _VERSION.fullmatch(name[1:]) if name.startswith("v") else None
        if match is not None and match["pre"] is None:
            found.append((_order(match), name))
    return max(found)[1] if found else None


def affects_package(path: str) -> bool:
    return path in _PACKAGE_FILES or path.startswith(_PACKAGE_DIRS)


def choose_version(
    floor: str, latest_tag: str | None, changed_files: Collection[str] | None
) -> tuple[str | None, str]:
    """The version to release, or None, and why. ``floor`` is the pyproject version."""
    floor_match = _parse(floor)
    if latest_tag is None:
        return floor, "no release exists yet"
    latest = _parse(latest_tag[1:])
    if _order(floor_match) > _order(latest):
        return floor, f"version {floor} in pyproject.toml is above {latest_tag}"
    if not any(affects_package(path) for path in changed_files or ()):
        return None, f"nothing that goes into the package changed since {latest_tag}"
    bumped = f"{latest['major']}.{latest['minor']}.{int(latest['patch']) + 1}"
    return bumped, f"the package changed since {latest_tag}"


@dataclass(frozen=True)
class Plan:
    release: bool
    tag: str
    version: str
    prerelease: bool
    create_tag: bool
    reason: str
    warning: str = ""


def plan_main_push(
    floor: str,
    *,
    tags: Collection[str],
    changed_files: Collection[str] | None,
    release_exists: Callable[[str], bool],
    base_tags: Collection[str] | None = None,
) -> Plan:
    """``tags`` are every tag on origin (is the version taken?). ``base_tags`` are the ones in the
    history of the commit under test (which is the latest release?), so a stray tag on another
    branch cannot become the base. Default: all of ``tags``."""
    base = tags if base_tags is None else base_tags
    version, reason = choose_version(floor, latest_release_tag(base), changed_files)
    if version is None:
        return Plan(False, "", "", False, False, reason)
    tag = f"v{version}"
    prerelease = _parse(version)["pre"] is not None

    def result(release: bool, why: str) -> Plan:
        # A pre-release above the latest final tag is released once. After that it is still above
        # that tag, so every later merge lands here and nothing releases until it is raised.
        warning = ""
        if not release and prerelease and version == floor:
            warning = (
                f"pyproject.toml has the pre-release {floor}, which is already released, so no "
                "merge releases anything until the version in pyproject.toml is raised"
            )
        return Plan(release, tag, version, prerelease, release, why, warning)

    if tag in tags:
        return result(False, f"tag {tag} already exists")
    if release_exists(tag):
        return result(False, f"a release for {tag} already exists")
    return result(True, f"{tag}: {reason}")


def plan_pushed_tag(tag: str, *, release_exists: bool, on_main: bool) -> Plan:
    version = version_from_tag(tag)
    prerelease = _parse(version)["pre"] is not None

    def result(release: bool, why: str) -> Plan:
        return Plan(release, tag, version, prerelease, False, why)

    if not on_main:
        return result(False, f"the commit of {tag} is not on main, so {tag} is not released")
    if release_exists:
        return result(False, f"a release for {tag} already exists")
    return result(True, f"{tag} was pushed and has no release yet")


_VERSION_LINE = re.compile(r'(\s*version\s*=\s*)"[^"\n]*"')


def set_version(text: str, version: str) -> str:
    """pyproject.toml text with the ``[project]`` version replaced. Nothing else changes.

    Rather than guess which ``version = "..."`` line sits in ``[project]`` from the line shapes
    (an array element can look like a table header, a string can look like a key), each candidate
    line is tried and kept only if the parsed file differs from the original in the project
    version alone. A version in any other form (single quotes, dynamic) is an error.
    """
    _parse(version)
    expected = tomllib.loads(text)
    if "version" not in expected.get("project", {}):
        raise ValueError("no version line found in the [project] table")
    expected["project"]["version"] = version
    lines = text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        match = _VERSION_LINE.match(line)
        if match is None:
            continue
        candidate = lines[:]
        candidate[index] = f'{match[1]}"{version}"{line[match.end() :]}'
        out = "".join(candidate)
        try:
            parsed = tomllib.loads(out)
        except tomllib.TOMLDecodeError:
            continue
        if parsed == expected:
            return out
    raise ValueError("no version line found in the [project] table")


def release_notes(repo: str, tag: str, previous_tag: str | None, subjects: list[str]) -> str:
    # The wheel comes first: an install from the tag's source builds from pyproject.toml, whose
    # version is only a floor, so pip would report the wrong version for it.
    version = version_from_tag(tag)
    wheel = f"https://github.com/{repo}/releases/download/{tag}/krova-{version}-py3-none-any.whl"
    install = f'Install the wheel: pip install "{wheel}". Check the files against SHA256SUMS.'
    lines = [_defuse_mentions(s.strip()) for s in subjects if s.strip()]
    if previous_tag is None or not lines:
        return f"{install}\n"
    listed = "\n".join(f"- {line}" for line in lines)
    return f"{install}\n\nChanges since {previous_tag}:\n\n{listed}\n"


def _defuse_mentions(title: str) -> str:
    """Pull request titles come from outside, and an @name in a release body can notify someone.

    A zero-width space after every "@" ends the mention wherever the "@" sits. Wrapping the name in
    backticks would not: an odd backtick or a backslash in the title can unbalance the code span.
    """
    return title.replace("@", "@" + chr(0x200B))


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


def tag_commit(tag: str, run=subprocess.run) -> str:
    command = ["git", "rev-parse", "--verify", "--quiet", f"{tag}^{{commit}}"]
    proc = run(command, capture_output=True, text=True)
    if proc.returncode != 0 or not proc.stdout.strip():
        raise RuntimeError(
            f"tag {tag} exists on origin but not in this checkout: fetch the full history and tags "
            "(actions/checkout with fetch-depth: 0)"
        )
    return proc.stdout.strip()


def merged_tags(ref: str, run=subprocess.run) -> set[str]:
    """Names of the ``v*`` tags whose commit is in the history of ``ref``."""
    proc = run(["git", "tag", "--merged", ref, "--list", "v*"], capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"git tag failed: {proc.stderr.strip()}")
    return set(proc.stdout.split())


def is_ancestor(commit: str, ref: str, run=subprocess.run) -> bool:
    """Whether ``commit`` is in the history of ``ref``. Exit 1 is no; other failures are errors."""
    proc = run(["git", "merge-base", "--is-ancestor", commit, ref], capture_output=True, text=True)
    if proc.returncode == 0:
        return True
    if proc.returncode == 1:
        return False
    raise RuntimeError(f"git merge-base failed: {proc.stderr.strip()}")


def changed_files(base: str, head: str, run=subprocess.run) -> list[str]:
    """Files changed on ``head`` since it left ``base``'s history (the merge base, so a re-run of CI
    on a commit that is older than ``base`` sees no change)."""
    command = ["git", "diff", "--name-only", "--no-renames", "-z", f"{base}...{head}"]
    proc = run(command, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"git diff failed: {proc.stderr.strip()}")
    return [name for name in proc.stdout.split("\0") if name]


def merged_subjects(base: str, head: str, run=subprocess.run) -> list[str]:
    """Subjects of the commits that reached ``head`` since ``base``. main takes squash merges, so
    each is a pull request title."""
    command = ["git", "log", "--first-parent", "--format=%s", f"{base}..{head}"]
    proc = run(command, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"git log failed: {proc.stderr.strip()}")
    return proc.stdout.splitlines()


def main(argv: list[str] | None = None, run=subprocess.run) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pyproject", type=Path, default=Path("pyproject.toml"))
    parser.add_argument("--pushed-tag", help="the tag that triggered this run, if any")
    parser.add_argument("--head", default="HEAD", help="the commit CI passed on")
    parser.add_argument("--main-ref", default="origin/main", help="what a pushed tag must be on")
    parser.add_argument("--notes-file", type=Path, help="write the release notes here on release")
    parser.add_argument("--repo", help="owner/name, for the install line (default: $GH_REPO)")
    args = parser.parse_args(argv)

    try:
        repo = args.repo or os.environ.get("GH_REPO")
        if args.notes_file is not None and not repo:
            raise ValueError("--notes-file needs the repo: pass --repo or set GH_REPO")
        previous_tag = None
        subjects: list[str] = []
        if args.pushed_tag:
            version_from_tag(args.pushed_tag)
            on_main = is_ancestor(tag_commit(args.pushed_tag, run=run), args.main_ref, run=run)
            result = plan_pushed_tag(
                args.pushed_tag,
                release_exists=on_main and release_exists(args.pushed_tag, run=run),
                on_main=on_main,
            )
        else:
            tags = remote_tags(run=run)
            # Tags in main's history, not in the history of --head: a re-run of CI on an old commit
            # must still see the newest release, so it finds nothing to release.
            base_tags = tags & merged_tags(args.main_ref, run=run)
            previous_tag = latest_release_tag(base_tags)
            changed = None
            if previous_tag is not None:
                base = tag_commit(previous_tag, run=run)
                changed = changed_files(base, args.head, run=run)
            result = plan_main_push(
                read_version(args.pyproject),
                tags=tags,
                base_tags=base_tags,
                changed_files=changed,
                release_exists=lambda tag: release_exists(tag, run=run),
            )
            if result.release and previous_tag is not None:
                subjects = merged_subjects(base, args.head, run=run)
        if result.release and args.notes_file is not None:
            args.notes_file.parent.mkdir(parents=True, exist_ok=True)
            args.notes_file.write_text(release_notes(repo, result.tag, previous_tag, subjects))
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
        ("warning", result.warning),
    ):
        print(f"{key}={value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
