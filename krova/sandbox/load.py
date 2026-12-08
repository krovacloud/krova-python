"""Read a spec file (YAML or JSON), follow ``extends`` and check it."""

from __future__ import annotations

import os
import re
from typing import Any

from .parse import MAX_SPEC_BYTES, parse_spec_text
from .types import LoadedSpec, SpecError, SpecFile, SpecIssue
from .validate import validate_spec

MAX_EXTENDS_DEPTH = 3
MAX_BAKED_FILE_BYTES = 1024 * 1024
_COMMAND_KEYS = frozenset({"setup", "create", "start", "ready", "test"})
_URL_LIKE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
_DRIVE = re.compile(r"^[A-Za-z]:[\\/]")


def _fail(path: str, message: str) -> SpecError:
    return SpecError([SpecIssue(path, message)])


def _read_text(file: str) -> str:
    try:
        size = os.stat(file).st_size
        if size > MAX_SPEC_BYTES:
            raise _fail(
                "", f"The spec file {file} is too large: the limit is {MAX_SPEC_BYTES // 1024} KB."
            )
        with open(file, "rb") as handle:
            return handle.read().decode("utf-8")
    except SpecError:
        raise
    except UnicodeDecodeError:
        raise _fail("", f"The spec file {file} is not valid UTF-8 text.") from None
    except OSError as error:
        code = f" ({os.strerror(error.errno)})" if error.errno else ""
        raise _fail("", f"Cannot read the spec file {file}{code}.") from None


def _inside(path: str, folder: str) -> bool:
    """True when ``path``, with every link followed, is ``folder`` or below it."""
    real_path, real_folder = os.path.realpath(path), os.path.realpath(folder)
    return real_path == real_folder or real_path.startswith(real_folder.rstrip(os.sep) + os.sep)


# The folder (real path) that each ``from`` path stored in a loaded spec must still stay inside when
# it is read, as in Node's loader. Keyed by the stored path.
_READ_ROOTS: dict[str, str] = {}


def _confined_path(source: str, directory: str, at: str) -> str:
    """The path a ``from`` names, made absolute, and refused unless it stays inside the folder of
    the file that names it, also after links are followed.

    A spec can come from a cloned repository, and ``from: /home/me/.ssh/id_ed25519`` would copy
    that file to the Cube. Relative paths start in that folder. A link that points to nothing is
    refused (it could be pointed anywhere before it is read). The real path is stored when the
    file exists, the written path when it does not yet, and ``read_baked_file`` checks again that
    it still leads into the folder: a path that did not exist now may be a link then.
    """
    if "\0" in source:
        raise _fail(at, "must not contain a NUL byte")
    lexical = os.path.normpath(source if os.path.isabs(source) else os.path.join(directory, source))
    real_dir = os.path.realpath(directory)
    if os.path.islink(lexical) and not os.path.exists(lexical):
        raise _fail(
            at,
            f'"{source}" is a symbolic link that points to nothing. Remove it, or put the file in '
            "the spec's folder.",
        )
    real = os.path.realpath(lexical)  # follows links as far as the path exists
    if not _inside(real, real_dir):
        raise _fail(
            at,
            f'"{source}" is outside the folder of the spec file. A file to copy must be inside '
            "that folder (a symbolic link, or a link in a folder on the way, that leads out of it "
            "does not count). Put a copy there, or send the text as content.",
        )
    stored = real if os.path.exists(lexical) else lexical
    _READ_ROOTS[stored] = real_dir
    return stored


def _absolutize_paths(raw: dict[str, Any], directory: str) -> None:
    """Paths in a file are relative to that file; make them absolute so a merge of several files
    is unambiguous. A baked file (``files[].from``) must be inside the folder of the file that
    names it, links followed (see ``_confined_path``): a spec you did not write must not be able
    to send ``~/.ssh`` or ``/etc`` to a Cube."""
    files = raw.get("files")
    if isinstance(files, list):
        for index, entry in enumerate(files):
            if isinstance(entry, dict) and isinstance(entry.get("from"), str):
                entry["from"] = _confined_path(entry["from"], directory, f"/files/{index}/from")
    secrets = raw.get("secrets")
    if isinstance(secrets, dict):
        for definition in secrets.values():
            if isinstance(definition, dict) and isinstance(definition.get("from"), str):
                if definition["from"].startswith("file:"):
                    path = definition["from"][5:]
                    if not os.path.isabs(path):
                        definition["from"] = "file:" + os.path.normpath(
                            os.path.join(directory, path)
                        )


def _merge(base: dict[str, Any], over: dict[str, Any], top: bool) -> dict[str, Any]:
    out = dict(base)
    for key, value in over.items():
        current = out.get(key)
        # Maps merge per key; lists, scalars and commands replace.
        if (
            isinstance(current, dict)
            and isinstance(value, dict)
            and not (top and key in _COMMAND_KEYS)
        ):
            out[key] = _merge(current, value, False)
        else:
            out[key] = value
    return out


def _load_raw(file: str, depth: int, seen: list[str]) -> dict[str, Any]:
    raw = parse_spec_text(_read_text(file))
    if not isinstance(raw, dict):
        raise _fail("", f"The spec file {file} must be a map of keys.")
    _absolutize_paths(raw, os.path.dirname(file))
    if "extends" not in raw:
        return raw
    extends = raw["extends"]
    if not isinstance(extends, str) or extends == "":
        raise _fail("/extends", "must be a path to a spec file")
    if _URL_LIKE.match(extends) and not _DRIVE.match(extends):
        raise _fail("/extends", "extends takes a local path, not a URL")
    if depth + 1 > MAX_EXTENDS_DEPTH:
        raise _fail("/extends", f"extends is nested more than {MAX_EXTENDS_DEPTH} levels")
    base_file = os.path.normpath(os.path.join(os.path.dirname(file), extends))
    if base_file in seen:
        raise _fail("/extends", "extends has a cycle: " + " -> ".join([*seen, base_file]))
    base = _load_raw(base_file, depth + 1, [*seen, base_file])
    own = {key: value for key, value in raw.items() if key != "extends"}
    return _merge(base, own, True)


def _folder_name(file: str) -> str:
    """A name for a spec that has none: the folder it is in, cleaned to the characters a name
    allows."""
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", os.path.basename(os.path.dirname(file)))[:63]
    return re.sub(r"^[^A-Za-z0-9]+|[^A-Za-z0-9]+$", "", cleaned)


def load_spec_file(path: str | os.PathLike[str], *, lenient: bool = False) -> LoadedSpec:
    """Read and check a spec file (YAML or JSON), following ``extends`` up to three levels.

    Strict unless ``lenient``. Paths for ``files[].from`` and ``secrets.*.from: file:`` come back
    absolute. Raises ``SpecError``.
    """
    file = os.path.abspath(os.fspath(path))
    merged = _load_raw(file, 0, [file])
    merged.pop("extends", None)
    result = validate_spec(merged, lenient=lenient, default_name=_folder_name(file))
    return LoadedSpec(spec=result.spec, warnings=result.warnings, file=file)


def read_baked_file(file: SpecFile) -> bytes:
    """The bytes of a file named by ``from``, for hashing or copying. At most 1 MB."""
    source = file.from_
    if source is None:
        raise _fail("/files", "A file has neither content nor from.")
    if "\0" in source:
        raise _fail("/files", "A file path must not contain a NUL byte.")
    if not os.path.isabs(source):
        # A spec from a file has absolute paths already. A relative one comes from a mapping, has
        # no folder to stay inside, and would be read from wherever the process happens to be.
        raise _fail(
            "/files",
            f"The file {source} is not an absolute path. Give from as an absolute path, or load "
            "the spec from a file with load_spec_file.",
        )
    root = _READ_ROOTS.get(source)
    if root is not None and not _inside(os.path.realpath(source), root):
        # A path that came out of load_spec_file must still lead into the spec's folder now,
        # after links are followed.
        raise _fail(
            "/files",
            f"The file {source} leads outside the folder of the spec file (a link was put there "
            "after the spec was loaded) and is not read.",
        )
    try:
        if os.stat(source).st_size > MAX_BAKED_FILE_BYTES:
            raise _fail("/files", f"The file {source} is over the 1 MB limit.")
        with open(source, "rb") as handle:
            return handle.read()
    except SpecError:
        raise
    except OSError:
        raise _fail("/files", f"Cannot read the file {source}.") from None
