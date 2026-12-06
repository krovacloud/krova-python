"""Types of a krova.yaml spec after it has been validated and its defaults applied.

The file format is the JSON Schema in ``krova-spec-v1.json``. These types describe what the rest
of the code works with, so no other module has to look at raw YAML again. They mirror the Node
SDK's ``SandboxSpec`` (durations are kept as whole minutes or milliseconds, as there).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, Literal

from ..errors import KrovaError

# A string runs through ``/bin/sh -c``, a list runs with no shell, a map of names runs in parallel.
Command = str | list[str] | dict[str, str | list[str]]

PhaseName = Literal["setup", "create", "start", "ready", "test"]


@dataclass(frozen=True)
class SpecIssue:
    """One thing wrong with a spec: where, and what. A message never holds a secret value.

    ``path`` is a JSON pointer such as ``/resources/vcpu``; empty for the whole document.
    """

    path: str
    message: str


class SpecError(KrovaError, ValueError):
    """A spec that cannot be read or is not valid. ``issues`` lists every problem found.

    No message repeats a value from the spec. Also a ``ValueError``.
    """

    def __init__(self, issues: Sequence[SpecIssue]) -> None:
        self.issues = list(issues)
        if self.issues:
            first = self.issues[0]
            head = f"{first.path}: {first.message}" if first.path else first.message
        else:
            head = "Invalid spec."
        more = f" (and {len(self.issues) - 1} more)" if len(self.issues) > 1 else ""
        super().__init__(head + more)


@dataclass(frozen=True)
class ResolvedSecret:
    """A secret the spec names. ``from_`` is an environment variable name or ``file:<path>``."""

    name: str
    from_: str
    required: bool


@dataclass(frozen=True)
class SpecFile:
    """A file the spec writes on the Cube. ``from_`` is a local file (absolute once loaded)."""

    path: str
    mode: str
    phase: Literal["setup", "create"]
    content: str | None = None
    from_: str | None = None


@dataclass(frozen=True)
class SpecPort:
    port: int
    label: str | None = None
    protocol: Literal["http", "tcp"] | None = None


@dataclass(frozen=True)
class ReadyCheck:
    """What ``up`` waits for. ``kind`` is ``command``, ``port`` or ``url``."""

    kind: Literal["command", "port", "url"]
    command: Command | None = None
    port: int | None = None
    url: str | None = None
    status: int | None = None


@dataclass(frozen=True)
class SpecResources:
    vcpu: int
    ram_gb: int
    disk_gb: int


@dataclass(frozen=True)
class SpecIdle:
    after_minutes: int
    action: Literal["stop", "delete"]


@dataclass(frozen=True)
class SpecServices:
    compose: list[str]
    run: list[str]


@dataclass(frozen=True)
class SpecSync:
    from_: str
    to: str
    exclude: list[str]


@dataclass(frozen=True)
class SandboxSpec:
    """A validated spec with its defaults applied.

    ``image`` is set unless the spec uses ``template``. ``ttl_minutes`` is ``None`` for no
    deadline. ``timeouts`` are in seconds. ``extensions`` holds the top-level ``x-`` keys as
    written: they are never sent anywhere and never hashed.
    """

    name: str
    resources: SpecResources
    ttl_minutes: int | None
    labels: dict[str, str]
    workdir: str
    env: dict[str, str]
    setup_env: dict[str, str]
    secrets: list[ResolvedSecret]
    files: list[SpecFile]
    timeouts: dict[str, float]
    ports: list[SpecPort]
    extensions: dict[str, Any]
    version: int = 1
    image: str | None = None
    template: str | None = None
    region: str | None = None
    idle: SpecIdle | None = None
    setup: Command | None = None
    create: Command | None = None
    start: Command | None = None
    ready: ReadyCheck | None = None
    test: Command | None = None
    services: SpecServices | None = None
    sync: SpecSync | None = None


@dataclass(frozen=True)
class ValidatedSpec:
    """A spec and the warnings that lenient mode raised (unknown keys it dropped)."""

    spec: SandboxSpec
    warnings: list[SpecIssue] = field(default_factory=list)


@dataclass(frozen=True)
class LoadedSpec(ValidatedSpec):
    """A spec read from a file. ``file`` is its absolute path."""

    file: str = ""
