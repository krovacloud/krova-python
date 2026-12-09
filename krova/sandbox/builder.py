"""The labels and owner id of a template builder, shared by the cache and ``prune``.

A builder is the Cube whose disk becomes a template. Its labels bind it to one setup hash and
to the SSH key that made it, so a template someone else labeled with the same hash is never
forked:

- ``sandbox-builder=<hash>``: this Cube is a builder of that setup hash.
- ``spec-hash=<hash>``: the same hash on the builder and on its template snapshot.
- ``sandbox-builder-id=<id>``: 32 hex digits only the holder of the key can work out for this
  Cube (see :func:`builder_owner_id`).

A spec may not set any of them; :func:`krova.sandbox.validate.validate_spec` refuses them.
"""

from __future__ import annotations

import hashlib
import hmac

from ..cubes import Cube
from .hash import utf8_bytes

# The label of a builder Cube: its value is the spec hash.
BUILDER_LABEL = "sandbox-builder"
# The id that binds a builder to the SSH key that made it and to that one Cube.
BUILDER_ID_LABEL = "sandbox-builder-id"
# The label of a builder Cube and of its template: the spec hash.
SPEC_HASH_LABEL = "spec-hash"

# The labels that make a Cube a builder or a template. A spec may not set them.
RESERVED_BUILDER_LABELS: tuple[str, ...] = (BUILDER_LABEL, BUILDER_ID_LABEL, SPEC_HASH_LABEL)

# Templates older than this are not used: the image may have changed under an unchanged hash.
DEFAULT_MAX_TEMPLATE_AGE_DAYS = 14


def builder_owner_id(space_id: str, hash: str, private_key: str | bytes, cube_id: str) -> str:
    """The value of the ``sandbox-builder-id`` label of one builder Cube.

    32 hex digits of HMAC-SHA256, keyed with the SSH private key as text or bytes exactly as
    given (no PEM normalization, unlike the ``sandbox-id`` label), over
    ``krova-sandbox-builder`` NUL the Space id NUL the hash NUL the Cube id. Only the holder of
    the key can work it out, and it is bound to the Cube id, so copying the label to another
    Cube proves nothing.
    """
    key = private_key if isinstance(private_key, bytes) else utf8_bytes(private_key)
    message = utf8_bytes(f"krova-sandbox-builder\0{space_id}\0{hash}\0{cube_id}")
    return hmac.new(key, message, hashlib.sha256).hexdigest()[:32]


def is_owned_builder(cube: Cube, space_id: str, hash: str, private_key: str | bytes) -> bool:
    """True when ``cube`` carries this hash's builder labels and an id this key works out."""
    labels = cube.labels
    return (
        labels.get(BUILDER_LABEL) == hash
        and labels.get(SPEC_HASH_LABEL) == hash
        and labels.get(BUILDER_ID_LABEL) == builder_owner_id(space_id, hash, private_key, cube.id)
    )


def owned_builder_hash(cube: Cube, space_id: str, private_key: str | bytes) -> str | None:
    """The hash of a Cube that carries the builder label and an id this key works out for it,
    or ``None``. A Cube labeled by another key is never treated as a builder."""
    hash = cube.labels.get(BUILDER_LABEL)
    if hash is not None and is_owned_builder(cube, space_id, hash, private_key):
        return hash
    return None
