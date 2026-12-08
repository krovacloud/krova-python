"""The template hash ``h1`` and the canonical JSON it is made from.

Node and Python must write the same text and the same hash for the same spec. The cases in the
shared vectors file (``tests/data/node-vectors.json``, a copy of krova-node's
``packages/sdk/spec/vectors.json``) pin it, and ``tests/test_spec_vectors.py`` asserts every one.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Callable
from typing import Any

from .types import SandboxSpec, SpecFile

# Prefix of the current hash algorithm. A new algorithm gets a new prefix.
HASH_PREFIX = "h1"

_MAX_SAFE_INTEGER = 2**53 - 1


_LONE_SURROGATE = re.compile("[\ud800-\udfff]")


def _paired(text: str) -> str:
    """Join a surrogate pair into the one character it spells; a lone surrogate stays."""
    return text.encode("utf-16", "surrogatepass").decode("utf-16", "surrogatepass")


def json_string(text: str) -> str:
    """A JSON string as ``JSON.stringify`` writes it: a lone surrogate is escaped as ``\\udXXX``
    (lowercase hex) where ``json.dumps`` would leave it raw, and the text could not be encoded."""
    quoted = json.dumps(_paired(text), ensure_ascii=False)
    return _LONE_SURROGATE.sub(lambda m: f"\\u{ord(m.group()):04x}", quoted)


def utf8_bytes(text: str) -> bytes:
    """The UTF-8 bytes of a text as Node's ``Buffer.from(text, "utf8")`` makes them: a lone
    surrogate becomes U+FFFD instead of an error."""
    return text.encode("utf-16", "surrogatepass").decode("utf-16", "replace").encode("utf-8")


def canonical_json(value: Any) -> str:
    """The canonical JSON of a value: map keys sorted by Unicode code point, no whitespace,
    strings escaped as JSON requires and no more, and integers only.

    Python sorts text by code point, which is the rule; JavaScript sorts by UTF-16 code unit, so
    the Node side sorts by code point on purpose. A float with a fraction or an exponent is
    refused (a float with no fraction, such as ``2.0``, is the integer ``2``, as in JSON).
    """
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, str):
        return json_string(value)
    if isinstance(value, int):
        if abs(value) > _MAX_SAFE_INTEGER:
            raise TypeError(f"Canonical JSON takes integers only; {value} is out of range.")
        return str(value)
    if isinstance(value, float):
        if not math.isfinite(value) or not value.is_integer() or abs(value) > _MAX_SAFE_INTEGER:
            raise TypeError(
                f"Canonical JSON takes integers only; got {value!r}, which is not an integer."
            )
        return str(int(value))
    if isinstance(value, list | tuple):
        return "[" + ",".join(canonical_json(item) for item in value) + "]"
    if isinstance(value, dict):
        for key in value:
            if not isinstance(key, str):
                raise TypeError("Canonical JSON keys must be text.")
        entries = sorted(value.items(), key=lambda entry: entry[0])
        return "{" + ",".join(f"{json_string(k)}:{canonical_json(v)}" for k, v in entries) + "}"
    raise TypeError(f"Canonical JSON cannot hold a value of type {type(value).__name__}.")


# The bytes of a baked file that is read from disk (``from``).
ReadSpecFile = Callable[[SpecFile], bytes]


def hash_inputs(spec: SandboxSpec, read_file: ReadSpecFile | None = None) -> dict[str, Any]:
    """The inputs that decide what a template holds, as the ``h1`` rule defines them.

    ``read_file`` gives the bytes of a baked file that has ``from``; a file with ``content``
    needs no reader.
    """
    if spec.image is None:
        raise TypeError(
            "A spec that uses a template has no setup hash: the template already holds its setup."
        )
    inputs: dict[str, Any] = {
        "version": spec.version,
        "image": spec.image,
        "resources": {"diskGb": spec.resources.disk_gb},
    }
    if spec.setup_env:
        inputs["setupEnv"] = dict(spec.setup_env)
    baked = [f for f in spec.files if f.phase == "setup"]
    if baked:
        entries = []
        for f in baked:
            if f.content is not None:
                data = utf8_bytes(f.content)
            elif read_file is not None:
                data = read_file(f)
            else:
                raise TypeError(
                    f"The bytes of the baked file {f.from_} are needed to hash the spec."
                )
            entries.append(
                {"path": f.path, "mode": f.mode, "sha256": hashlib.sha256(data).hexdigest()}
            )
        inputs["files"] = entries
    if spec.setup is not None:
        inputs["setup"] = spec.setup
    return inputs


def spec_hash(spec: SandboxSpec, read_file: ReadSpecFile | None = None) -> str:
    """The template hash of a spec: ``h1-`` and 32 hex digits."""
    text = canonical_json(hash_inputs(spec, read_file))
    return f"{HASH_PREFIX}-{hashlib.sha256(text.encode('utf-8')).hexdigest()[:32]}"
