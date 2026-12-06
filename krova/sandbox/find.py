"""Find the Cubes that belong to a sandbox, by the label ``sandbox=<name>``."""

from __future__ import annotations

import hashlib
import hmac
from typing import Any

from ..cubes import Cube
from .errors import SandboxError
from .types import SpecError, SpecIssue
from .validate import NAME_PATTERN, NAME_RULE

# The label every sandbox Cube carries; its value is the sandbox name.
SANDBOX_LABEL = "sandbox"
# The second label of a sandbox Cube: an id only the owner of the SSH key can work out.
SANDBOX_ID_LABEL = "sandbox-id"
# The label a Cube carries only between its creation and the moment ``sandbox_up`` binds it to its
# owner: a random value that belongs to one run. A run that finds its own value on the Cube the
# API answered knows that this call made that Cube (and not an earlier call whose answer the API
# repeated). It is replaced by ``sandbox-id`` at once, so the Cube keeps 32 labels at most.
SANDBOX_RUN_LABEL = "sandbox-run"


def sandbox_owner_id(space_id: str, name: str, private_key: str | bytes, cube_id: str) -> str:
    """The value of the ``sandbox-id`` label of one Cube: 32 hex digits of an HMAC-SHA256, keyed
    with the SSH private key, over the Space, the sandbox name and the id of the Cube.

    The label ``sandbox=<name>`` can be set by hand by anyone who may manage Cubes. This one
    cannot be worked out without the key, so a Cube that carries it was labeled by a run that
    held that key. It is bound to the Cube id, so copying the label from one Cube to another
    proves nothing: the value is wrong for the other Cube. It does not reveal the key.
    """
    key = private_key if isinstance(private_key, bytes) else private_key.encode("utf-8")
    message = f"krova-sandbox-id\0{space_id}\0{name}\0{cube_id}".encode()
    return hmac.new(key, message, hashlib.sha256).hexdigest()[:32]


def check_name(name: str) -> str:
    """The sandbox name as a label value: 1 to 63 letters, digits, dots, underscores and hyphens,
    starting and ending with a letter or digit. Raises ``SpecError`` before any API call."""
    if not isinstance(name, str) or not NAME_PATTERN.match(name):
        raise SpecError([SpecIssue("/name", f"{NAME_RULE}.")])
    return name


def is_owned_cube(cube: Cube, space_id: str, name: str, private_key: str | bytes) -> bool:
    """True when the Cube carries the ``sandbox-id`` that this key works out for it."""
    return cube.labels.get(SANDBOX_ID_LABEL) == sandbox_owner_id(
        space_id, name, private_key, cube.id
    )


def final_labels(spec_labels: dict[str, str], name: str, owner_id: str) -> dict[str, str]:
    """The labels a finished sandbox Cube carries: the spec's own, the name, and the id bound to
    this Cube. Setting them replaces the create-time ``sandbox-run`` label."""
    return {**spec_labels, SANDBOX_LABEL: name, SANDBOX_ID_LABEL: owner_id}


def _operation(cube: Cube) -> str | None:
    operation: Any = cube.data.operation
    return None if operation is None else str(getattr(operation, "value", operation))


def is_gone(cube: Cube) -> bool:
    """True for a Cube that is deleted or is being deleted."""
    return cube.state == "deleted" or _operation(cube) == "deleting"


def list_live_cubes(client: Any, name: str) -> list[Cube]:
    """What the API returns for the label filter ``sandbox=<name>``, without a Cube that is
    deleted or being deleted. It does not check the labels: see ``find_sandbox_cubes``."""
    check_name(name)
    cubes = client.cubes.list(labels={SANDBOX_LABEL: name})
    return [cube for cube in cubes if not is_gone(cube)]


def protected_cube_ids(cubes: list[Cube]) -> list[str]:
    """The ids of the Cubes that have termination protection."""
    return [cube.id for cube in cubes if cube.data.termination_protection]


def find_sandbox_cubes(client: Any, name: str) -> list[Cube]:
    """The live Cubes that carry the label ``sandbox=<name>``.

    The API filters by label, and this checks its answer: a Cube without exactly that label raises
    ``SandboxError`` instead of being used, because ``up`` writes secrets to the Cube it finds.
    """
    cubes = list_live_cubes(client, name)
    foreign = [cube.id for cube in cubes if cube.labels.get(SANDBOX_LABEL) != name]
    if foreign:
        raise SandboxError(
            f"The API returned Cubes that do not carry the label sandbox={name} "
            f"({', '.join(foreign)}). Nothing was changed."
        )
    return cubes
