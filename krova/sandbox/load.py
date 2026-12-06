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


def _confined_path(source: str, directory: str, at: str) -> str:
    """The real path of a ``from``, which must be inside the folder of the file that names it.

    Relative paths start in that folder, and every link is followed before the check, so neither
    ``../x``, an absolute path nor a link that leads out of the folder gets through. The real
    path is what is stored: ``read_baked_file`` checks again that it is still a real path, so a
    file swapped for a link after the load is not read. A file that does not exist yet is checked
    by where its name leads.
    """
    if "\0" in source:
        raise _fail(at, "must not contain a NUL byte")
    lexical = source if os.path.isabs(source) else os.path.join(directory, source)
    real = os.path.realpath(lexical)
    if not _inside(real, directory):
        raise _fail(
            at,
            f"must be a file inside the folder of the spec ({directory}), with links followed. "
            "Copy the file there, or send the text as content.",
        )
    return real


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
    if os.path.realpath(source) != source:
        # The loader stores the real path of the file. If it is not one now, the file was swapped
        # for a link (or the path goes through one) after the spec was checked: the link may lead
        # out of the spec's folder, so nothing is read.
        raise _fail(
            "/files",
            f"The file {source} is, or goes through, a link, so it is not read: it may lead out "
            "of the folder of the spec. Give the real path of the file.",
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
