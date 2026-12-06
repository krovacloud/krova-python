"""Secrets: read by name from this machine, kept in a type that does not print itself, and
written to the Cube over SSH standard input, never anywhere else.

A secret value must never reach ``userData``, the create request, labels, logs, error text, a
``repr`` or a traceback. ``Secret`` has a redacted ``repr`` and ``str``, cannot be pickled or
copied by accident into a log line, and gives its text only through ``reveal()``.
"""

from __future__ import annotations

import os
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, NoReturn

from .types import ResolvedSecret, SpecError, SpecIssue

MAX_SECRET_BYTES = 4096
MAX_SECRETS_TOTAL_BYTES = 32 * 1024
_ENV_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\Z")
_REDACTED = "***"


class Secret:
    """A secret value. ``repr``, ``str``, ``format`` and f-strings show ``***``; the text comes
    only from ``reveal()``. It cannot be pickled, so it does not end up in a cache or a queue."""

    __slots__ = ("_value",)

    def __init__(self, value: str) -> None:
        if not isinstance(value, str):
            raise TypeError("A secret is a string.")
        object.__setattr__(self, "_value", value)

    def reveal(self) -> str:
        """The secret text. Call it only where the value must be written to the Cube."""
        return self._value  # type: ignore[no-any-return]

    def __repr__(self) -> str:
        return "Secret(***)"

    def __str__(self) -> str:
        return _REDACTED

    def __format__(self, format_spec: str) -> str:
        return _REDACTED

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Secret) and self._value == other._value

    def __hash__(self) -> int:
        return hash(("krova.sandbox.Secret", self._value))

    def __setattr__(self, name: str, value: Any) -> NoReturn:
        raise AttributeError("A Secret cannot be changed.")

    def __reduce__(self) -> NoReturn:
        raise TypeError("A Secret cannot be pickled.")

    def __copy__(self) -> Secret:
        return self

    def __deepcopy__(self, memo: dict[int, Any]) -> Secret:
        return self


class SecretsError(SpecError):
    """A secret cannot be read. The message names secrets and where they come from, never a value.

    ``missing`` lists the required secrets that have no value.
    """

    def __init__(self, message: str, missing: Sequence[str] = ()) -> None:
        super().__init__([SpecIssue("/secrets", message)])
        self.missing = list(missing)


@dataclass(frozen=True)
class ResolvedSecrets:
    """The values the spec's secrets have. ``skipped`` lists optional secrets with no value."""

    values: dict[str, Secret] = field(default_factory=dict)
    skipped: list[str] = field(default_factory=list)


def _describe_source(source: str) -> str:
    return f"file {source[5:]}" if source.startswith("file:") else f"environment variable {source}"


def resolve_secrets(
    declared: Sequence[ResolvedSecret], *, env: Mapping[str, str] | None = None
) -> ResolvedSecrets:
    """Read the values of the secrets a spec names, from this machine.

    ``from`` is an environment variable name (read from ``env``, default ``os.environ``) or
    ``file:<path>``. A missing required secret raises ``SecretsError`` listing all of them, so a
    caller can stop before any API call. A value is at most 4096 bytes with no NUL byte, and all
    together at most 32 KB. One trailing newline of a file is dropped. Variables that start with
    ``KROVA_`` are never read.
    """
    environment = os.environ if env is None else env
    values: dict[str, Secret] = {}
    skipped: list[str] = []
    missing: list[str] = []
    missing_text: list[str] = []
    total = 0

    for secret in declared:
        source = secret.from_
        text: str | None
        if source.startswith("file:"):
            path = source[5:]
            try:
                with open(path, encoding="utf-8") as handle:
                    raw = handle.read()
            except (OSError, UnicodeDecodeError):
                raise SecretsError(f"Secret {secret.name}: cannot read the file {path}.") from None
            text = raw[:-1] if raw.endswith("\n") else raw
        else:
            if not _ENV_NAME.match(source):
                raise SecretsError(
                    f'Secret {secret.name}: "from" must be an environment variable name or '
                    "file:<path>."
                )
            if source.startswith("KROVA_"):
                raise SecretsError(
                    f"Secret {secret.name}: reading the environment variable {source} is not "
                    "allowed here."
                )
            text = environment.get(source)
        if text is None or text == "":
            if secret.required:
                missing.append(secret.name)
                missing_text.append(f"{secret.name} ({_describe_source(source)})")
            else:
                skipped.append(secret.name)
            continue
        if "\0" in text:
            raise SecretsError(
                f"Secret {secret.name} contains a NUL byte, which a shell file cannot hold."
            )
        size = len(text.encode("utf-8"))
        if size > MAX_SECRET_BYTES:
            raise SecretsError(
                f"Secret {secret.name} is over the limit of {MAX_SECRET_BYTES} bytes."
            )
        total += size
        values[secret.name] = Secret(text)
    if missing:
        raise SecretsError(
            f"Required secrets have no value: {', '.join(missing_text)}. Set them, or mark them "
            "required: false in the spec. Nothing was created.",
            missing,
        )
    if total > MAX_SECRETS_TOTAL_BYTES:
        raise SecretsError("The secrets are over the limit of 32 KB in total.")
    return ResolvedSecrets(values=values, skipped=skipped)


def shell_quote(value: str) -> str:
    """Single-quote ``value`` for a POSIX shell, always: ``it's`` becomes ``'it'\\''s'``."""
    return "'" + value.replace("'", "'\\''") + "'"


class _RedactedBytes(bytes):
    """The text of a secrets file, as bytes whose ``repr`` shows nothing. It goes to the SSH
    channel as standard input; a tool that prints local variables (a debugger, an error
    reporter) sees ``<redacted>``."""

    __slots__ = ()

    def __repr__(self) -> str:
        return "<redacted>"

    __str__ = __repr__


def render_env_file(variables: Mapping[str, str | Secret]) -> bytes:
    """The text of a file of ``NAME='value'`` lines that a shell can source, as bytes.

    Values are quoted so nothing in one is interpreted. The result prints as ``<redacted>``,
    because it may hold secret values.
    """
    lines = []
    for name in sorted(variables):
        if not _ENV_NAME.match(name):
            raise ValueError(f"invalid environment variable name: {name!r}")
        value = variables[name]
        text = value.reveal() if isinstance(value, Secret) else value
        lines.append(f"{name}={shell_quote(text)}\n")
    return _RedactedBytes("".join(lines).encode("utf-8"))


def mask_secrets(values: Sequence[str | Secret]) -> Callable[[str], str]:
    """A function that replaces each secret value in a text with ``***``, as a last guard on
    output a person or a model will read.

    It is best effort: it cannot see a value that a command has changed (encoded, split, or cut).
    Values under 4 characters are left alone so that a short one does not garble the text. The
    shell-quoted spelling of a value is masked too.
    """
    forms: set[str] = set()
    for item in values:
        text = item.reveal() if isinstance(item, Secret) else item
        if len(text) < 4:
            continue
        forms.add(text)
        forms.add(text.replace("'", "'\\''"))
    ordered = sorted(forms, key=len, reverse=True)
    if not ordered:
        return lambda text: text

    def mask(text: str) -> str:
        for form in ordered:
            text = text.replace(form, _REDACTED)
        return text

    return mask
