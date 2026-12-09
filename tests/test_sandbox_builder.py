"""Builder trust: a Cube counts as a builder only with this key's labels and id."""

from __future__ import annotations

from types import SimpleNamespace

from krova.sandbox import (
    BUILDER_ID_LABEL,
    BUILDER_LABEL,
    SPEC_HASH_LABEL,
    builder_owner_id,
    is_owned_builder,
    owned_builder_hash,
)

KEY = "krova-test-key"
SPACE = "space_1"
HASH = "h1-abc"


def cube(cube_id: str = "cube_7", **labels: str) -> SimpleNamespace:
    return SimpleNamespace(id=cube_id, labels=labels)


def labels_for(cube_id: str = "cube_7", key: str = KEY, hash: str = HASH) -> dict[str, str]:
    return {
        BUILDER_LABEL: hash,
        SPEC_HASH_LABEL: hash,
        BUILDER_ID_LABEL: builder_owner_id(SPACE, hash, key, cube_id),
    }


def test_a_cube_with_this_keys_labels_and_id_is_an_owned_builder():
    builder = cube(**labels_for())

    assert is_owned_builder(builder, SPACE, HASH, KEY)
    assert owned_builder_hash(builder, SPACE, KEY) == HASH


def test_another_key_or_cube_id_is_not_owned():
    builder = cube(**labels_for())
    assert not is_owned_builder(builder, SPACE, HASH, "other-key")
    assert owned_builder_hash(builder, SPACE, "other-key") is None
    # The id is bound to the Cube: the same labels on another Cube prove nothing.
    assert owned_builder_hash(cube("cube_8", **labels_for()), SPACE, KEY) is None


def test_a_cube_without_the_builder_label_has_no_hash():
    assert owned_builder_hash(cube(), SPACE, KEY) is None
