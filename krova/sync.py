"""Copy a local folder to a Cube, sending only what changed, or copy result files back.

This is ``shell.files.sync``. The file rules are the same as in the Node SDK (``@krovacloud/sdk``),
so a project syncs the same way from either language.

- Push (the default): the file list is ``git ls-files --cached --others --exclude-standard`` run in
  ``local_dir``, or a directory walk when that is not possible. ``.git`` and ``node_modules`` are
  never sent, at any depth. Symlinks are skipped, not followed.
- A file is sent when the Cube has no regular file at that path or its SHA-256 differs. Size and
  modification time are not compared. A sent file gets the local permission bits; a file whose
  content already matches is left alone, mode included.
- ``delete`` removes regular files and symlinks on the Cube that are not in the local list, except
  anything under ``.git`` or ``node_modules``, anything an ``exclude`` pattern matches, and (in a
  git repo) anything the local ignore rules ignore. Empty directories stay. ``/``, the home
  directory and the top-level system folders are refused as the target. It also refuses when no
  local file would be sent, and when it would remove more than ``max_delete`` files (``math.inf``
  turns that limit off).
- Pull (``pull=[paths]``): copies those files or folders, named relative to the remote folder, into
  the same-named place under ``local_dir``. A pull sends nothing and deletes nothing, cannot be
  combined with ``delete``, never goes into a ``.git`` folder and never writes through a local link
  that leads out of ``local_dir``.

The bytes travel over the SSH connection you already have: ``cat`` over exec channels, so the Cube
needs only a POSIX shell plus ``sha256sum``, ``xargs`` and ``find``. Nothing is written to your disk
besides the files themselves, and the private key is never involved. Every path and file name
reaches the Cube's shell quoted. Nothing here is a REST call.
"""

from __future__ import annotations

import errno
import hashlib
import json
import math
import os
import posixpath
import re
import secrets
import shlex
import stat
import subprocess
from collections.abc import Callable, Iterable, Iterator, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal, Protocol

from .errors import SyncError, safe_text

if TYPE_CHECKING:
    from .shell import CubeShell, RunResult

_HASH_WORKERS = 8
_TRANSFER_WORKERS = 4

# Folders under which nothing is ever sent, and nothing is ever deleted.
ALWAYS_SKIPPED = frozenset({".git", "node_modules"})
# Folders and files a pull never writes into. A pull puts what the Cube sends onto this machine,
# and each of these is something a tool on this machine runs later: a git hook, a package
# folder, an editor task, or a shell that loads ``.envrc``.
PULL_FORBIDDEN = frozenset({".git", "node_modules", ".husky", ".vscode", ".envrc"})
# How many files one ``delete`` may remove unless ``max_delete`` says otherwise.
DEFAULT_MAX_DELETE = 200
# An 8.3 short name: up to six characters of the long name, ``~`` and a number.
_SHORT_NAME = re.compile(r"([^~]+)~[0-9]+")
# Characters some file systems drop from a name (zero-width and bidirectional marks), so a name
# with one in it can be the same folder as ``.git`` there.
_IGNORABLE_RANGES = (
    (0x200B, 0x200F),
    (0x202A, 0x202E),
    (0x2060, 0x2064),
    (0x206A, 0x206F),
    (0xFEFF, 0xFEFF),
)


def _drop_ignorable(name: str) -> str:
    return "".join(c for c in name if not any(lo <= ord(c) <= hi for lo, hi in _IGNORABLE_RANGES))


# Refused as the folder itself: a project inside one of these (/usr/src/app, /var/www/app, /srv/app)
# is fine.
_SYSTEM_FOLDERS = frozenset(
    (
        "bin boot dev etc home lib lib32 lib64 libx32 lost+found media mnt proc root run sbin "
        "snap sys tmp usr var "
        "usr/include usr/local usr/share usr/src usr/local/bin usr/local/etc usr/local/include "
        "usr/local/lib usr/local/sbin usr/local/share usr/local/src "
        "run/lock var/cache var/lib var/lock var/log var/run var/spool var/tmp"
    ).split()
)
# Refused with everything inside them. /bin, /sbin, /lib and /lib64 are links into /usr on Ubuntu
# and Debian, so ``pwd -P`` answers with these.
_SYSTEM_TREE = re.compile(
    r"(?:boot|proc|sys|(?:usr/)?(?:bin|sbin|lib|lib32|lib64|libx32)|usr/(?:libexec|games))(?:/|$)"
)
_HOME_FORMS = re.compile(r"(?:~|\$HOME|\$\{HOME\})(?:/|$)")
_CONTROL = re.compile(r"[\x00-\x1f\x7f]")


@dataclass(frozen=True)
class SyncResult:
    """What a sync did. Paths are relative to the sync root, with ``/``.

    ``direction`` is ``"push"`` or ``"pull"``. ``transferred`` holds the files sent or pulled.
    Push only: ``unchanged`` counts files whose content already matched, ``deleted`` lists what
    ``delete`` removed on the Cube, ``skipped`` lists the files that were left out on purpose and
    ``source`` says how the local list was built (``"git"`` or ``"walk"``). For a pull, ``source``
    is ``None``.

    ``skipped`` and ``skipped_reasons`` apply to both directions. A push skips local symlinks and
    names with a backslash. A pull leaves behind what the Cube listed under a requested path but
    this machine must not receive: a ``.git``, ``node_modules``, ``.husky``, ``.vscode`` or
    ``.envrc`` folder, a name with a colon, a short name of one of those, a name with a backslash.
    ``skipped_reasons`` maps each skipped path to the reason, in words.

    ``transferred``, ``deleted`` and ``skipped`` hold the names exactly as they are, and a name
    that came from a Cube can hold control characters such as terminal escape sequences: do not
    print them to a terminal as they are (``krova.errors.safe_text`` writes them out). The error
    messages of this SDK already do.
    """

    direction: Literal["push", "pull"]
    transferred: list[str] = field(default_factory=list)
    unchanged: int = 0
    deleted: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    source: Literal["git", "walk"] | None = None
    skipped_reasons: dict[str, str] = field(default_factory=dict)


class SyncTransport(Protocol):
    """What the engine needs from a connection to a Cube."""

    def exec(
        self, command: str, *, cwd: str | None = None, stdin: str | bytes | None = None
    ) -> RunResult:
        """Run a shell command line on the Cube, in ``cwd`` when given."""
        ...

    def push(self, remote_root: str, local_root: str, files: Sequence[str]) -> None:
        """Copy local files (relative to ``local_root``, ``/``-separated) to the same relative
        paths under ``remote_root``, which exists."""
        ...

    def pull(self, remote_root: str, local_root: str, files: Sequence[str]) -> None:
        """Copy remote files (relative to ``remote_root``) to the same relative paths under
        ``local_root``."""
        ...


def _q(arg: str) -> str:
    if "\x00" in arg:
        raise SyncError("A shell argument cannot contain a NUL byte.")
    return shlex.quote(arg)


# ---------------------------------------------------------------------------- exclude patterns


# What a caller may hand in. A pattern list comes from a person or an agent, so it is bounded.
MAX_EXCLUDE_PATTERNS = 64
MAX_EXCLUDE_DOUBLE_STARS = 8
MAX_EXCLUDE_TOTAL = 4096
MAX_EXCLUDE_LENGTH = 256
# A pattern with more variable-length parts than this is matched by ``_dp_match``, which is
# bounded by pattern length times text length, instead of by a regular expression, which can take
# time that grows with a power of the text length.
_REGEX_MAX_STARS = 2
# ...and so does a text longer than this, whatever the pattern.
_REGEX_MAX_TEXT = 512

_Token = tuple[str, str]


def _glob_tokens(glob: str) -> list[_Token]:
    """``lit`` (one character), ``one`` (``?``), ``star`` (``*``), ``dstar`` (``**``) and
    ``dslash`` (``**/``: nothing, or anything that ends in a slash)."""
    tokens: list[_Token] = []
    i = 0
    while i < len(glob):
        c = glob[i]
        if c == "*":
            if glob[i + 1 : i + 2] == "*":
                if glob[i + 2 : i + 3] == "/":
                    tokens.append(("dslash", ""))
                    i += 2
                else:
                    tokens.append(("dstar", ""))
                    i += 1
            else:
                tokens.append(("star", ""))
        elif c == "?":
            tokens.append(("one", ""))
        else:
            tokens.append(("lit", c))
        i += 1
    return tokens


def _tokens_to_regex(tokens: Sequence[_Token]) -> re.Pattern[str]:
    pieces = {"star": "[^/]*", "dstar": ".*", "dslash": "(?:.*/)?", "one": "[^/]"}
    parts = (re.escape(char) if kind == "lit" else pieces[kind] for kind, char in tokens)
    # DOTALL: a file name can hold a newline, and ``.`` must match it like any other character.
    return re.compile("".join(parts), re.DOTALL)


def _dp_match(tokens: Sequence[_Token], text: str) -> bool:
    """Match ``text`` against ``tokens`` in time proportional to len(tokens) * len(text)."""
    n = len(text)
    after = [j == n for j in range(n + 1)]  # after[j]: the rest of the tokens match text[j:]
    for kind, char in reversed(tokens):
        now = [False] * (n + 1)
        if kind in ("lit", "one"):
            for j in range(n):
                fits = text[j] == char if kind == "lit" else text[j] != "/"
                now[j] = fits and after[j + 1]
        else:
            now[n] = after[n]
            ends_in_slash = False  # some k >= j has text[k] == "/" and the rest matches after k
            for j in range(n - 1, -1, -1):
                if kind == "star":
                    now[j] = after[j] or (text[j] != "/" and now[j + 1])
                elif kind == "dstar":
                    now[j] = after[j] or now[j + 1]
                else:
                    ends_in_slash = ends_in_slash or (text[j] == "/" and after[j + 1])
                    now[j] = after[j] or ends_in_slash
        after = now
    return after[0]


def _matcher(tokens: list[_Token]) -> Callable[[str], bool]:
    stars = sum(1 for kind, _ in tokens if kind in ("star", "dstar", "dslash"))
    if stars > _REGEX_MAX_STARS:
        return lambda text: _dp_match(tokens, text)
    regex = _tokens_to_regex(tokens)

    def matches(text: str) -> bool:
        # A regular expression with two variable parts takes time that grows with the square of
        # the text. That is nothing for a normal path and a lot for a hostile one, so a long text
        # goes to the matcher whose time grows with its length.
        if len(text) > _REGEX_MAX_TEXT:
            return _dp_match(tokens, text)
        return regex.fullmatch(text) is not None

    return matches


def compile_excludes(patterns: Iterable[str]) -> Callable[[str], bool]:
    """Compile ``exclude`` patterns into a test on a sync-root-relative path (``/``-separated).

    A pattern without a slash matches that name at any depth (``*.log``, ``tmp``); one with a
    slash is anchored to the sync root (``build/out``, ``/dist``, ``docs/**/*.md``); a trailing
    slash means directories only. ``*`` stops at a slash, ``**`` does not, ``?`` is one
    character. ``!`` negation is not supported. A path is excluded when a pattern matches it or
    any directory above it. Raises ``ValueError`` for a pattern that is empty, has a NUL byte or
    starts with ``!``, for a pattern longer than 256 characters and for more than 64 patterns.
    """
    listed = list(patterns)
    if len(listed) > MAX_EXCLUDE_PATTERNS:
        raise ValueError(f"At most {MAX_EXCLUDE_PATTERNS} exclude patterns are allowed.")
    if sum(len(p) for p in listed if isinstance(p, str)) > MAX_EXCLUDE_TOTAL:
        raise ValueError(
            f"The exclude patterns can have at most {MAX_EXCLUDE_TOTAL} characters in all."
        )
    rules: list[tuple[bool, bool, Callable[[str], bool]]] = []
    for raw in listed:
        if not isinstance(raw, str) or raw.strip() == "":
            raise ValueError("An exclude pattern cannot be empty.")
        if len(raw) > MAX_EXCLUDE_LENGTH:
            raise ValueError(
                f"An exclude pattern can have at most {MAX_EXCLUDE_LENGTH} characters."
            )
        if "\x00" in raw:
            raise ValueError("An exclude pattern cannot contain a NUL byte.")
        if raw.startswith("!"):
            raise ValueError(f'Exclude patterns cannot be negated with "!": {json.dumps(raw)}.')
        text = raw
        dir_only = text.endswith("/")
        if dir_only:
            text = text.rstrip("/")
        leading_slash = text.startswith("/")
        if leading_slash:
            text = text.lstrip("/")
        if text == "":
            raise ValueError("An exclude pattern cannot be empty.")
        anchored = leading_slash or "/" in text
        tokens = _glob_tokens(text)
        if sum(1 for kind, _ in tokens if kind in ("dstar", "dslash")) > MAX_EXCLUDE_DOUBLE_STARS:
            raise ValueError(
                f"An exclude pattern can have at most {MAX_EXCLUDE_DOUBLE_STARS} ** parts."
            )
        rules.append((dir_only, anchored, _matcher(tokens)))

    def excluded(rel_path: str) -> bool:
        segments = rel_path.split("/")
        for dir_only, anchored, matches in rules:
            # A directory-only rule can match any segment but the last: the last is the file.
            last = len(segments) - 1 if dir_only else len(segments)
            if anchored:
                if any(matches("/".join(segments[:n])) for n in range(1, last + 1)):
                    return True
            elif any(matches(segments[n]) for n in range(last)):
                return True
        return False

    return excluded


# ---------------------------------------------------------------------------- path rules


def _normalize(path: str) -> str:
    cleaned = posixpath.normpath(path)
    # normpath keeps exactly two leading slashes ("//"), which still mean the root.
    return "/" + cleaned.lstrip("/") if cleaned.startswith("//") else cleaned


def _has_skipped_segment(rel_path: str) -> bool:
    return any(segment in ALWAYS_SKIPPED for segment in rel_path.split("/"))


def _is_clean_relative(path: str) -> bool:
    """True for a clean relative ``/``-separated path with no ``.``, ``..`` or empty segment and
    no backslash, which some systems read as a separator."""
    if path == "" or path.startswith("/") or "\x00" in path or "\\" in path:
        return False
    return all(segment not in ("", ".", "..") for segment in path.split("/"))


def _pull_block(path: str) -> tuple[str, str] | None:
    """The first segment of ``path`` that a pull never writes into, as ``(name, reason)``."""
    for segment in re.split(r"[\\/]", path):
        # A colon names an alternate data stream on Windows (``.git::$INDEX_ALLOCATION`` is the
        # ``.git`` folder), and nothing a pull brings back needs one.
        if ":" in segment:
            return segment, "a name with a colon (an alternate data stream on Windows)"
        # Case-insensitive file systems, trailing dots and spaces (Windows), zero-width marks and
        # the 8.3 short names (``GIT~1``, ``GIT~2``, ``NODE_M~1``) all reach the same folder.
        name = _drop_ignorable(segment).lower().rstrip(". ")
        if name in PULL_FORBIDDEN:
            return name, f"inside {name}, which a pull never writes into"
        short = _SHORT_NAME.fullmatch(name)
        if short is not None:
            base = short.group(1).lstrip(".")
            for blocked in sorted(PULL_FORBIDDEN):
                if base and blocked.lstrip(".")[:6].startswith(base):
                    return blocked, f"a short name that can be the folder {blocked}"
    return None


def _pull_forbidden(path: str) -> str | None:
    """The first segment of ``path`` that a pull never writes into, if any."""
    block = _pull_block(path)
    return None if block is None else block[0]


def assert_remote_root(remote_path: str) -> str:
    """Check the folder on the Cube and return it cleaned up (no trailing slash, no ``a/..``)."""
    if not isinstance(remote_path, str) or remote_path.strip() == "":
        raise SyncError(
            "The remote path is empty. Give a folder on the Cube, such as /srv/app or app."
        )
    if "\x00" in remote_path:
        raise SyncError("The remote path cannot contain a NUL byte.")
    if "\\" in remote_path:
        raise SyncError(
            f"The remote path cannot contain a backslash: {json.dumps(remote_path)}. "
            "Write it with / as the separator."
        )
    if remote_path.startswith("~"):
        raise SyncError(
            "The remote path cannot start with ~: it is not expanded. Use an absolute path, "
            "or a path relative to the login directory."
        )
    return _normalize(remote_path)


def assert_delete_target(remote_path: str) -> None:
    """``delete`` removes files, so it refuses the targets where that would hurt most: ``/``, the
    login (home) directory in any spelling, a home directory such as ``/home/<user>`` or
    ``/root``, and the system folders. The path is checked after cleaning it up."""

    def refuse() -> None:
        raise SyncError(
            f"Refusing to delete files in {json.dumps(remote_path)}: delete needs a project "
            "folder, not the root, a home directory or a system folder."
        )

    raw = remote_path.strip() if isinstance(remote_path, str) else ""
    if raw == "" or _HOME_FORMS.match(raw):
        refuse()
    cleaned = _normalize(raw)
    # "//" and "/./" clean up to "/"; "." is the login directory, which is the home directory.
    if cleaned in ("/", ".", "..") or cleaned.startswith("../"):
        refuse()
    segments = [s for s in cleaned.split("/") if s]
    if cleaned.startswith("/"):
        joined = "/".join(segments)
        if joined in _SYSTEM_FOLDERS or _SYSTEM_TREE.match(joined):
            refuse()
        if segments[0] == "home" and len(segments) == 2:
            refuse()


def assert_pull_path(path: str) -> str:
    """Check one ``pull`` path: relative to the remote folder, no ``..``, no control characters,
    no backslash and none of ``.git``, ``node_modules``, ``.husky``, ``.vscode`` or ``.envrc``.
    Returns it cleaned up."""
    if not isinstance(path, str) or path.strip() == "":
        raise SyncError("A pull path is empty.")
    if _CONTROL.search(path):
        raise SyncError("A pull path cannot contain control characters.")
    if "\\" in path:
        raise SyncError(
            f"A pull path cannot contain a backslash: {json.dumps(path)}. Use / as the separator."
        )
    if path.startswith("/"):
        raise SyncError(f"A pull path must be relative to the remote folder: {json.dumps(path)}.")
    clean = _normalize(path)
    if clean == ".." or clean.startswith("../"):
        raise SyncError(f"A pull path cannot go outside the remote folder: {json.dumps(path)}.")
    if clean == ".":
        raise SyncError(
            "A pull path cannot be the whole remote folder. Name the files or folders to copy back."
        )
    forbidden = _pull_forbidden(clean)
    if forbidden is not None:
        raise SyncError(
            f"A pull path cannot go into {safe_text(forbidden)}: {safe_text(json.dumps(path))}."
        )
    return clean


# ---------------------------------------------------------------------------- local file list


@dataclass(frozen=True)
class LocalFiles:
    files: list[str]
    skipped: list[str]
    source: Literal["git", "walk"]
    skipped_reasons: dict[str, str] = field(default_factory=dict)


# Every git call here runs in a folder whose ``.git/config`` the caller may not have written. The
# options that name a program to run are set to nothing or to a harmless value on the command
# line, which beats the repository's own config: ``core.fsmonitor`` would otherwise run a program
# of the repository's choice. These are the same options the Node SDK sets. This is a defense
# beyond what is known to be needed, not proof that no git setting can run a program: ``git``
# is still run in a folder you chose, and you should not sync a folder you do not trust.
_GIT = [
    "git",
    *("-c", "core.fsmonitor=false"),
    *("-c", "core.hooksPath=/dev/null"),
    *("-c", "core.sshCommand="),
    *("-c", "core.pager=cat"),
    *("-c", "core.askPass="),
    *("-c", "core.editor=true"),
    *("-c", "diff.external="),
    *("-c", "protocol.allow=never"),
    *("-c", "gc.auto=0"),
]

# Variables that name a program, which the caller's environment may carry.
_GIT_DROPPED_ENV = (
    "GIT_EXTERNAL_DIFF",
    "GIT_SSH",
    "GIT_SSH_COMMAND",
    "GIT_ASKPASS",
    "SSH_ASKPASS",
    "GIT_EDITOR",
    "GIT_PROXY_COMMAND",
    "GIT_CONFIG_PARAMETERS",
)
# What git says when the folder simply is not a repository, in the C locale.
_NOT_A_REPOSITORY = ("not a git repository", "must be run in a work tree")


def _git_env() -> dict[str, str]:
    env = dict(os.environ)
    for name in _GIT_DROPPED_ENV:
        env.pop(name, None)
    env.update(
        GIT_TERMINAL_PROMPT="0", GIT_PAGER="cat", GIT_OPTIONAL_LOCKS="0", LC_ALL="C", LANG="C"
    )
    return env


def _git_file_list(folder: str) -> list[str] | None:
    """The files git lists, or ``None`` when there is no git or the folder is not a repository.

    Any other git failure is an error: a walk would ignore ``.gitignore`` and could send files
    that git was told to leave out, such as ``.env``."""
    try:
        proc = subprocess.run(
            [*_GIT, "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=folder,
            capture_output=True,
            env=_git_env(),
        )
    except OSError:
        return None  # no git on this machine
    if proc.returncode != 0:
        said = proc.stderr.decode(errors="replace").strip()
        if any(text in said for text in _NOT_A_REPOSITORY):
            return None
        raise SyncError(
            f"git could not list the files in {safe_text(json.dumps(folder))}, and a plain walk "
            "would ignore .gitignore, so nothing was sent: "
            f"{safe_text(said, keep_lines=True) or f'exit code {proc.returncode}'}"
        )
    return [os.fsdecode(p) for p in proc.stdout.split(b"\0") if p]


def _walk(root: str, excluded: Callable[[str], bool]) -> list[str]:
    found: list[str] = []

    def visit(rel: str) -> None:
        with os.scandir(os.path.join(root, rel) if rel else root) as entries:
            listing = sorted(entries, key=lambda e: e.name)
        for entry in listing:
            nxt = f"{rel}/{entry.name}" if rel else entry.name
            if entry.name in ALWAYS_SKIPPED:
                continue
            if entry.is_dir(follow_symlinks=False):
                # ``nxt/_`` asks "is anything under this directory excluded", which prunes it.
                if not excluded(f"{nxt}/_"):
                    visit(nxt)
            else:
                found.append(nxt)

    visit("")
    return found


def list_local_files(
    local_dir: str | os.PathLike[str], excluded: Callable[[str], bool]
) -> LocalFiles:
    """Build the list of files to send from ``local_dir``. See the module header for the rules."""
    folder = os.fspath(local_dir)
    if not os.path.exists(folder):
        raise SyncError(f"The local folder {json.dumps(folder)} does not exist.")
    if not os.path.isdir(folder):
        raise SyncError(f"{json.dumps(folder)} is not a directory.")

    from_git = _git_file_list(folder)
    source: Literal["git", "walk"] = "git" if from_git is not None else "walk"
    candidates = from_git if from_git is not None else _walk(folder, excluded)

    files: list[str] = []
    skipped: list[str] = []
    reasons: dict[str, str] = {}
    for rel in dict.fromkeys(candidates):
        if _has_skipped_segment(rel) or excluded(rel):
            continue
        if "\\" in rel:
            # Some systems read a backslash as a path separator, so such a name is never sent.
            # It is reported in ``skipped``, like a symlink, and not dropped without a word.
            skipped.append(rel)
            reasons[rel] = "a name with a backslash, which some systems read as a separator"
            continue
        if not _is_clean_relative(rel):
            continue
        path = os.path.join(folder, *rel.split("/"))
        try:
            info = os.lstat(path)
        except OSError:
            continue  # tracked, then deleted from disk
        mode = info.st_mode
        if (mode & 0o170000) == 0o120000:
            skipped.append(rel)
            reasons[rel] = "a symlink: links are skipped, not followed"
        elif (mode & 0o170000) == 0o100000:
            try:
                rel.encode("utf-8")
            except UnicodeEncodeError:
                raise SyncError(
                    f"The local file name {ascii(rel)} is not valid UTF-8 and cannot be sent to "
                    "the Cube. Rename it, or leave it out with exclude."
                ) from None
            files.append(rel)
        # Anything else (a directory, a submodule, a socket) is not a file to send.
    return LocalFiles(sorted(files), sorted(skipped), source, reasons)


def _local_ignored(folder: str, paths: Sequence[str]) -> set[str]:
    if not paths:
        return set()
    proc = subprocess.run(
        [*_GIT, "check-ignore", "-z", "--stdin", "--no-index"],
        cwd=folder,
        input=b"".join(os.fsencode(p) + b"\0" for p in paths),
        capture_output=True,
        env=_git_env(),
    )
    if proc.returncode == 1:
        return set()  # none of them is ignored
    if proc.returncode != 0:
        why = safe_text(proc.stderr.decode(errors="replace").strip(), keep_lines=True)
        raise SyncError(
            f"Could not check the local ignore rules: {why or f'exit code {proc.returncode}'}"
        )
    return {os.fsdecode(p) for p in proc.stdout.split(b"\0") if p}


# ---------------------------------------------------------------------------- the engine

# Prints `<hash> NUL <path> NUL` for each listed path that is a regular file (not a symlink).
_REMOTE_HASH_COMMAND = (
    r"""xargs -0 -r sh -c 'for f; do if [ -f "$f" ] && [ ! -L "$f" ]; then """
    r"""h=$(sha256sum < "$f") || exit 1; printf "%s\0%s\0" "${h%% *}" "$f"; fi; done' sh"""
)
_REMOTE_LIST_COMMAND = (
    r"find . \( -name node_modules -o -name .git \) -prune -o \( -type f -o -type l \) -print0"
)


def _must(result: RunResult, what: str) -> str:
    if result.exit_code != 0:
        # The error text comes from the Cube: no terminal escapes get through.
        why = safe_text(result.stderr.strip(), keep_lines=True) or f"exit code {result.exit_code}"
        raise SyncError(f"Could not {safe_text(what)}: {why}")
    return result.stdout


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _remote_hashes(transport: SyncTransport, root: str, paths: Sequence[str]) -> dict[str, str]:
    if not paths:
        return {}
    out = _must(
        transport.exec(_REMOTE_HASH_COMMAND, cwd=root, stdin="".join(f"{p}\0" for p in paths)),
        "read the files already on the Cube (it needs sha256sum, xargs and sh)",
    )
    parts = out.split("\0")
    return {parts[i + 1]: parts[i] for i in range(0, len(parts) - 1, 2)}


def _delete_candidates(
    transport: SyncTransport,
    root: str,
    local_dir: str,
    local: LocalFiles,
    excluded: Callable[[str], bool],
) -> list[str]:
    out = _must(transport.exec(_REMOTE_LIST_COMMAND, cwd=root), "list the files on the Cube")
    keep = {*local.files, *local.skipped}
    candidates = []
    for listed in out.split("\0"):
        if not listed:
            continue
        rel = listed.removeprefix("./")
        if _is_clean_relative(rel) and rel not in keep and not _has_skipped_segment(rel):
            if not excluded(rel):
                candidates.append(rel)
    if local.source != "git":
        return sorted(candidates)
    ignored = _local_ignored(local_dir, candidates)
    return sorted(p for p in candidates if p not in ignored)


def _assert_real_delete_target(transport: SyncTransport, root: str, remote_path: str) -> None:
    """The spelling check of ``assert_delete_target`` is only a preflight: the list and the
    removals run with ``cwd=root``, and ``cd`` follows a link, so check where it really lands."""
    real = _must(transport.exec("pwd -P", cwd=root), f"resolve {root} on the Cube").strip()
    home = _must(
        transport.exec('cd -- "${HOME:-/}" && pwd -P'), "find the login directory on the Cube"
    ).strip()
    assert_delete_target(real)
    if home and real == home:
        raise SyncError(
            f"Refusing to delete files in {safe_text(json.dumps(remote_path))}: it is (or leads "
            f"to) the login directory, {safe_text(json.dumps(real))}."
        )


def _push_directory(
    transport: SyncTransport,
    local_dir: str,
    remote_path: str,
    exclude: Sequence[str],
    delete: bool,
    max_delete: float,
) -> SyncResult:
    root = assert_remote_root(remote_path)
    if delete:
        assert_delete_target(root)
    excluded = compile_excludes(exclude)
    local = list_local_files(local_dir, excluded)
    local_root = os.path.abspath(local_dir)
    if delete and not local.files:
        # An empty list is what a wrong folder, a bad exclude or a failed checkout looks like, and
        # delete would then remove every file on the Cube.
        raise SyncError(
            f"Refusing to delete: no local files would be sent from {json.dumps(str(local_dir))}, "
            "so every file in the remote folder would be removed. Check the local folder and "
            "exclude, or leave out delete."
        )

    deleted: list[str] = []
    if delete:
        # Decided before anything is sent or made, so a refused delete changes nothing on the Cube,
        # not even by creating the folder. A folder that is not there has nothing to delete.
        probe = root if root.startswith("/") else f"./{root}"
        if transport.exec(f"test -d {_q(probe)}").exit_code == 0:
            _assert_real_delete_target(transport, root, remote_path)
            deleted = _delete_candidates(transport, root, local_root, local, excluded)
        if len(deleted) > max_delete:
            raise SyncError(
                f"Refusing to delete {len(deleted)} files in {root}: more than max_delete "
                f"({max_delete}). Nothing was sent or removed. Check that the local folder and "
                "the Cube folder are the ones you mean, then raise max_delete."
            )

    _must(transport.exec(f"mkdir -p -- {_q(root)}"), f"create {root} on the Cube")

    remote = _remote_hashes(transport, root, local.files)
    with ThreadPoolExecutor(_HASH_WORKERS) as pool:
        hashes = list(
            pool.map(lambda rel: _sha256(os.path.join(local_root, *rel.split("/"))), local.files)
        )
    changed = [
        rel for rel, digest in zip(local.files, hashes, strict=True) if remote.get(rel) != digest
    ]

    if changed:
        transport.push(root, local_root, changed)

    if deleted:
        _must(
            transport.exec(
                "xargs -0 -r rm -f --", cwd=root, stdin="".join(f"{p}\0" for p in deleted)
            ),
            "delete the extra files on the Cube",
        )

    return SyncResult(
        direction="push",
        transferred=changed,
        unchanged=len(local.files) - len(changed),
        deleted=deleted,
        skipped=local.skipped,
        source=local.source,
        skipped_reasons=local.skipped_reasons,
    )


def _check_no_links(local_root: str, files: Sequence[str]) -> None:
    """Refuse a pull that would write through a link. Each part of every path below
    ``local_root`` that already exists must be a real folder (a real file, for the last part).
    The root itself may be a link: it is the folder you named."""
    for rel in files:
        current = local_root
        parts = rel.split("/")
        for index, part in enumerate(parts):
            current = os.path.join(current, part)
            try:
                info = os.lstat(current)
            except FileNotFoundError:
                break  # nothing here yet, so nothing below it can be a link either
            last = index == len(parts) - 1
            if stat.S_ISLNK(info.st_mode):
                link = json.dumps("/".join(parts[: index + 1]))
                raise SyncError(
                    f"Refusing to write {json.dumps(rel)}: {link} is a link in the local folder, "
                    "and a pull never writes through a link."
                )
            if last and stat.S_ISDIR(info.st_mode):
                raise SyncError(
                    f"Refusing to write {json.dumps(rel)}: a folder of that name is in the way."
                )
            if not last and not stat.S_ISDIR(info.st_mode):
                raise SyncError(
                    f"Refusing to write {json.dumps(rel)}: "
                    f"{json.dumps('/'.join(parts[: index + 1]))} is a file, not a folder."
                )


def _write_atomically(path: str, chunks: Iterable[bytes]) -> None:
    """Write ``chunks`` to ``path`` through a new temporary file in the same folder (created
    exclusively, and never through a link) that replaces ``path`` only when complete. Whatever
    was at ``path`` is untouched if anything fails, and the temporary file never outlives it.
    The mode is the default for a new file: nothing the Cube set (setuid, execute) comes along."""
    folder, name = os.path.split(path)
    tmp = os.path.join(folder, f".{name}.krova-pull-{secrets.token_hex(6)}.tmp")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(tmp, flags, 0o666)
    try:
        with os.fdopen(fd, "wb") as out:
            for chunk in chunks:
                out.write(chunk)
        # The destination was checked before the transfer began, which can take a while. Look
        # again just before the file goes in, and never replace a link someone put there since.
        try:
            now = os.lstat(path)
        except FileNotFoundError:
            now = None
        if now is not None and stat.S_ISLNK(now.st_mode):
            raise SyncError(
                f"Refusing to write {json.dumps(os.path.basename(path))}: it became a link while "
                "the file was being copied, and a pull never writes through a link."
            )
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


_HAS_DIR_FD = (
    all(
        function in os.supports_dir_fd
        # ``os.replace`` takes ``src_dir_fd`` and ``dst_dir_fd`` as ``os.rename`` does, and only
        # ``os.rename`` is listed.
        for function in (os.open, os.mkdir, os.rename, os.unlink, os.stat)
    )
    and hasattr(os, "O_NOFOLLOW")
    and hasattr(os, "O_DIRECTORY")
)


def _link_or_file_error(rel: str, parent_fd: int, name: str, shown: str) -> SyncError:
    """Say what is at ``name`` when it could not be opened as a folder without following links."""
    try:
        info = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
    except OSError:
        return SyncError(
            f"Refusing to write {safe_text(json.dumps(rel))}: {safe_text(shown)} is in the way."
        )
    what = (
        "is a link in the local folder, and a pull never writes through a link"
        if stat.S_ISLNK(info.st_mode)
        else "is a file, not a folder"
    )
    return SyncError(f"Refusing to write {safe_text(json.dumps(rel))}: {safe_text(shown)} {what}.")


def _open_folder(parent_fd: int, name: str, rel: str, shown: str) -> int:
    """Open the folder ``name`` inside ``parent_fd``, creating it if it is missing, and never
    following a link: whatever is at ``name`` is looked at once, through the descriptor, so it
    cannot be swapped for a link between a check and the use."""
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    try:
        try:
            return os.open(name, flags, dir_fd=parent_fd)
        except FileNotFoundError:
            try:
                os.mkdir(name, 0o777, dir_fd=parent_fd)
            except FileExistsError:
                pass
            return os.open(name, flags, dir_fd=parent_fd)
    except OSError as err:
        if err.errno in (errno.ELOOP, errno.ENOTDIR, errno.EMLINK):
            raise _link_or_file_error(rel, parent_fd, name, shown) from None
        raise


def _write_below(local_root: str, rel: str, chunks: Iterable[bytes]) -> None:
    """Write ``chunks`` to ``rel`` below ``local_root`` and never through a link.

    The folders are opened one at a time from ``local_root`` with ``O_NOFOLLOW`` and
    ``O_DIRECTORY``, each from the descriptor of the one before, and the temporary file is created
    and renamed through the last descriptor. A folder swapped for a link after it was opened is no
    longer on the path being used: the write still lands in the folder that was opened. A link
    that is already there is refused. ``local_root`` itself may be a link: it is the folder you
    named. Without ``dir_fd`` support (Windows) this falls back to path-based calls, which check
    the links beforehand but leave a short window.
    """
    parts = rel.split("/")
    if not _HAS_DIR_FD:
        path = os.path.join(local_root, *parts)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        _write_atomically(path, chunks)
        return
    held: list[int] = []
    try:
        current = os.open(local_root, os.O_RDONLY | os.O_DIRECTORY)
        held.append(current)
        for index, folder in enumerate(parts[:-1]):
            shown = "/".join(parts[: index + 1])
            current = _open_folder(current, folder, rel, shown)
            held.append(current)
        _write_in_folder(current, parts[-1], rel, chunks)
    finally:
        for descriptor in held:
            os.close(descriptor)


def _write_in_folder(folder_fd: int, name: str, rel: str, chunks: Iterable[bytes]) -> None:
    tmp = f".{name}.krova-pull-{secrets.token_hex(6)}.tmp"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    fd = os.open(tmp, flags, 0o666, dir_fd=folder_fd)
    try:
        with os.fdopen(fd, "wb") as out:
            for chunk in chunks:
                out.write(chunk)
        try:
            now = os.stat(name, dir_fd=folder_fd, follow_symlinks=False)
        except FileNotFoundError:
            now = None
        if now is not None and stat.S_ISLNK(now.st_mode):
            raise SyncError(
                f"Refusing to write {safe_text(json.dumps(rel))}: it became a link while the file "
                "was being copied, and a pull never writes through a link."
            )
        if now is not None and stat.S_ISDIR(now.st_mode):
            raise SyncError(
                f"Refusing to write {safe_text(json.dumps(rel))}: "
                "a folder of that name is in the way."
            )
        os.replace(tmp, name, src_dir_fd=folder_fd, dst_dir_fd=folder_fd)
    except BaseException:
        try:
            os.unlink(tmp, dir_fd=folder_fd)
        except OSError:
            pass
        raise


def _accepted_listing(find_output: str, wanted: Sequence[str]) -> tuple[list[str], dict[str, str]]:
    """The files of a ``find`` listing that a pull may copy, and the ones left behind with why.

    The Cube wrote the listing, so it is not trusted. It is compared with the paths that were
    asked for, not with itself: every entry must be one of them or sit cleanly under one, and any
    other entry (``package.json`` when only ``out`` was asked for, a ``..`` path, an absolute path)
    is an error that names it, with nothing copied. Entries that are fine but not wanted on this
    machine are left behind and reported with the reason: a forbidden folder nested in a pulled
    folder (a ``.git`` with hooks, a ``.vscode``), a name with a colon, a short name of a
    forbidden folder, and a name with a backslash.
    """
    files: set[str] = set()
    left: dict[str, str] = {}
    for item in find_output.split("\0"):
        if not item:
            continue
        entry = item.removeprefix("./")
        shown = safe_text(json.dumps(entry))
        if not any(entry == w or entry.startswith(f"{w}/") for w in wanted):
            raise SyncError(
                f"The Cube listed {shown}, which is not under any path you asked for "
                f"({', '.join(safe_text(w) for w in wanted)}). Nothing was copied."
            )
        if any(part in ("", ".", "..") for part in entry.split("/")) or "\x00" in entry:
            raise SyncError(
                f"The Cube listed {shown}, which is not a clean path. Nothing was copied."
            )
        if "\\" in entry:
            left[entry] = "a name with a backslash, which some systems read as a path separator"
            continue
        block = _pull_block(entry)
        if block is not None:
            left[entry] = block[1]
            continue
        files.add(entry)
    return sorted(files), left


def _pull_paths(
    transport: SyncTransport, local_dir: str, remote_path: str, paths: Sequence[str]
) -> SyncResult:
    root = assert_remote_root(remote_path)
    wanted = list(dict.fromkeys(assert_pull_path(p) for p in paths))
    if not wanted:
        raise SyncError("pull needs at least one path.")
    out = _must(
        transport.exec(
            "find " + " ".join(_q(f"./{p}") for p in wanted) + " -type f -print0", cwd=root
        ),
        f"find {', '.join(wanted)} on the Cube",
    )
    files, left = _accepted_listing(out, wanted)
    local_root = os.path.abspath(local_dir)
    os.makedirs(local_root, exist_ok=True)
    _check_no_links(local_root, files)
    if files:
        transport.pull(root, local_root, files)
    return SyncResult(
        direction="pull", transferred=files, skipped=sorted(left), skipped_reasons=left
    )


def sync_directory(
    transport: SyncTransport,
    local_dir: str | os.PathLike[str],
    remote_path: str,
    *,
    exclude: Sequence[str] | None = None,
    delete: bool = False,
    pull: Sequence[str] | None = None,
    max_delete: float = DEFAULT_MAX_DELETE,
) -> SyncResult:
    """Run a sync over ``transport``. See the module header for what it does."""
    folder = os.fspath(local_dir)
    if isinstance(pull, str):
        raise TypeError("pull is a list of paths, not one string")
    if isinstance(exclude, str):
        raise TypeError("exclude is a list of patterns, not one string")
    if not (
        max_delete == math.inf
        or (isinstance(max_delete, int) and not isinstance(max_delete, bool) and max_delete >= 0)
    ):
        raise ValueError("max_delete must be a whole number of 0 or more, or math.inf")
    if pull:
        if delete:
            raise SyncError("pull and delete cannot be combined: a pull never deletes anything.")
        return _pull_paths(transport, folder, remote_path, pull)
    return _push_directory(transport, folder, remote_path, exclude or (), delete, max_delete)


# ---------------------------------------------------------------------------- transport


class ShellSyncTransport:
    """A ``SyncTransport`` over a ``CubeShell``. Files move with ``cat`` over exec channels, so
    the Cube needs nothing beyond a POSIX shell."""

    def __init__(self, shell: CubeShell) -> None:
        self._shell = shell

    def exec(
        self, command: str, *, cwd: str | None = None, stdin: str | bytes | None = None
    ) -> RunResult:
        return self._shell.run(command, cwd=cwd, stdin=stdin)

    def push(self, remote_root: str, local_root: str, files: Sequence[str]) -> None:
        def send(rel: str) -> None:
            path = os.path.join(local_root, *rel.split("/"))
            mode = format(os.stat(path).st_mode & 0o777, "o")
            with open(path, "rb") as handle:
                data = handle.read()
            dest = f"./{rel}"
            tmp = f"./{rel}.krova-sync.tmp"
            line = (
                f"mkdir -p -- {_q(posixpath.dirname(dest))} && cat > {_q(tmp)} "
                f"&& chmod {mode} -- {_q(tmp)} && mv -f -- {_q(tmp)} {_q(dest)} "
                f"|| {{ rm -f -- {_q(tmp)}; exit 1; }}"
            )
            result = self._shell.run(line, cwd=remote_root, stdin=data)
            if result.exit_code != 0:
                why = safe_text(result.stderr.strip(), keep_lines=True)
                raise SyncError(
                    f"Could not send {safe_text(rel)}: {why or f'exit code {result.exit_code}'}"
                )

        with ThreadPoolExecutor(_TRANSFER_WORKERS) as pool:
            list(pool.map(send, files))

    def pull(self, remote_root: str, local_root: str, files: Sequence[str]) -> None:
        def fetch(rel: str) -> None:
            with self._shell.spawn(["cat", "--", f"./{rel}"], cwd=remote_root) as proc:

                def chunks() -> Iterator[bytes]:
                    yield from proc.stdout.iter_bytes()
                    # The file is complete only if cat ended well: raising here stops the write
                    # before the temporary file replaces anything.
                    status = proc.wait()
                    if status.exit_code != 0:
                        said = b"".join(proc.stderr.iter_bytes()).decode(errors="replace").strip()
                        said = safe_text(said, keep_lines=True)
                        raise SyncError(
                            f"Could not copy {safe_text(rel)} back: "
                            f"{said or f'exit code {status.exit_code}'}"
                        )

                _write_below(local_root, rel, chunks())

        with ThreadPoolExecutor(_TRANSFER_WORKERS) as pool:
            list(pool.map(fetch, files))
