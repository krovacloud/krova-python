"""Find the Cubes that belong to a sandbox, by the label ``sandbox=<name>``."""

from __future__ import annotations

import hashlib
import hmac
import re
from datetime import UTC, datetime
from typing import Any

from ..cubes import Cube
from .errors import SandboxError
from .hash import utf8_bytes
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
    message = utf8_bytes(f"krova-sandbox-id\0{space_id}\0{name}\0{cube_id}")
    return hmac.new(owner_key_bytes(private_key), message, hashlib.sha256).hexdigest()[:32]


# What JavaScript's ``\s`` matches (Python's differs: it has U+001C to U+001F and U+0085, and lacks
# U+FEFF), so the PEM test below reads the same text the same way Node does.
_JS_SPACE = (
    "\\t\\n\\v\\f\\r \\u00a0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000\\ufeff"
)
_PEM_START = re.compile(f"^[{_JS_SPACE}]*-----BEGIN ")


def owner_key_bytes(private_key: str | bytes) -> bytes:
    """The bytes that key the HMAC of ``sandbox_owner_id``, as Node's ``ownerKeyBytes`` makes them.

    A key that is PEM text (it starts with ``-----BEGIN `` after leading white space) is made
    independent of how the file was saved: CRLF and CR become LF, spaces, tabs, form feeds and
    vertical tabs at the end of each line are removed, spaces and tabs at the start of the first
    line are removed, and blank lines before the first and after the last line are removed (no
    final newline). The key is not decoded or re-encoded, so a key re-encrypted with
    ``ssh-keygen -p`` has another id. Anything else is used as its bytes, unchanged.
    """
    raw = private_key if isinstance(private_key, bytes) else utf8_bytes(private_key)
    text = raw.decode("utf-8", "replace")
    if not _PEM_START.match(text):
        return raw
    lines = [line.rstrip(" \t\f\v") for line in re.sub(r"\r\n?", "\n", text).split("\n")]
    while lines and lines[0] == "":
        lines.pop(0)
    while lines and lines[-1] == "":
        lines.pop()
    if lines:
        lines[0] = lines[0].lstrip(" \t\f\v")
    return "\n".join(lines).encode("utf-8")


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


def bound_labels(current: dict[str, str], name: str, owner_id: str) -> dict[str, str]:
    """The labels ``sandbox_up`` writes when it binds a Cube: the labels the Cube has now (so a
    label another tool added since the create is kept), without ``sandbox-run``, plus
    ``sandbox=<name>`` and ``sandbox-id=<id>``."""
    labels = {k: v for k, v in current.items() if k != SANDBOX_RUN_LABEL}
    labels[SANDBOX_LABEL] = name
    labels[SANDBOX_ID_LABEL] = owner_id
    return labels


# How old a Cube with ``sandbox-run`` and no ``sandbox-id`` must be before ``sandbox_down`` treats
# it as the leftover of an ``up`` that never bound it, as in Node.
UNBOUND_LEFTOVER_SECONDS = 15 * 60


def is_unbound_leftover(cube: Cube, now: datetime | None = None) -> bool:
    """A Cube that ``sandbox_up`` made and never bound (the read-back or the bind failed, or it
    was kept after a failure): it has the run label and no id, and is old enough that no ``up``
    is still binding it."""
    if SANDBOX_RUN_LABEL not in cube.labels or SANDBOX_ID_LABEL in cube.labels:
        return False
    made = cube.data.created_at
    if made.tzinfo is None:
        made = made.replace(tzinfo=UTC)
    return ((now or datetime.now(UTC)) - made).total_seconds() > UNBOUND_LEFTOVER_SECONDS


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
