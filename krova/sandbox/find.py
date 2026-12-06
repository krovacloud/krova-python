"""Find the Cubes that belong to a sandbox, by the label ``sandbox=<name>``."""

from __future__ import annotations

from typing import Any

from ..cubes import Cube
from .errors import SandboxError
from .types import SpecError, SpecIssue
from .validate import NAME_PATTERN, NAME_RULE

# The label every sandbox Cube carries; its value is the sandbox name.
SANDBOX_LABEL = "sandbox"


def check_name(name: str) -> str:
    """The sandbox name as a label value: 1 to 63 letters, digits, dots, underscores and hyphens,
    starting and ending with a letter or digit. Raises ``SpecError`` before any API call."""
    if not isinstance(name, str) or not NAME_PATTERN.match(name):
        raise SpecError([SpecIssue("/name", f"{NAME_RULE}.")])
    return name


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
