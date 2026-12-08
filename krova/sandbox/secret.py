"""Secrets: read by name from this machine, kept in a type that does not print itself, and
written to the Cube over SSH standard input, never anywhere else.

A secret value must never reach ``userData``, the create request, labels, logs, error text, a
``repr`` or a traceback. ``Secret`` has a redacted ``repr`` and ``str``, cannot be pickled or
copied by accident into a log line, and gives its text only through ``reveal()``.
"""

from __future__ import annotations

import base64
import os
import re
import shlex
import unicodedata
import urllib.parse
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, NoReturn

from .hash import utf8_bytes
from .types import ResolvedSecret, SpecError, SpecIssue

MAX_SECRET_BYTES = 4096
MAX_SECRETS_TOTAL_BYTES = 32 * 1024
MIN_SECRET_CHARS = 4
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


def check_secret_length(name: str, text: str) -> None:
    """Refuse a value the output mask cannot protect: it would garble ordinary output, so it is
    not masked, and so it must not be sent."""
    if len(text) < MIN_SECRET_CHARS:
        raise SecretsError(
            f"Secret {name} is shorter than {MIN_SECRET_CHARS} characters. A secret must be at "
            f"least {MIN_SECRET_CHARS} characters, because the output mask cannot tell a shorter "
            "one from ordinary text."
        )


_CONTROL = re.compile("[\\x00-\\x1f\\x7f-\\x9f\\u2028\\u2029]")


def plain(text: str) -> str:
    """Text for a terminal or a log: every control character (ESC, line breaks, the C1 range), the
    line and paragraph separators, and every Unicode format character (category Cf: bidi
    overrides, zero-width characters, the byte order mark, the soft hyphen) become ``?``. A file
    path can hold escape sequences, line breaks or text-direction marks that would rewrite what a
    person is asked to approve."""
    return "".join(
        "?" if unicodedata.category(ch) == "Cf" else ch for ch in _CONTROL.sub("?", text)
    )


def _describe_source(source: str) -> str:
    where = f"file {source[5:]}" if source.startswith("file:") else f"environment variable {source}"
    return plain(where)


def secret_sources(declared: Sequence[ResolvedSecret]) -> list[str]:
    """Where the spec says each secret is read on this machine: names and places, never values.
    For example ``API_TOKEN (environment variable MY_TOKEN)``."""
    return [f"{s.name} ({_describe_source(s.from_)})" for s in declared]


def _inside(path: str, folder: str) -> bool:
    real_path, real_folder = os.path.realpath(path), os.path.realpath(folder)
    return real_path == real_folder or real_path.startswith(real_folder.rstrip(os.sep) + os.sep)


def resolve_secrets(
    declared: Sequence[ResolvedSecret],
    *,
    env: Mapping[str, str] | None = None,
    spec_dir: str | os.PathLike[str] | None = None,
    allow_env: Sequence[str] | str = (),
    allow_files: Sequence[str | os.PathLike[str]] | str | os.PathLike[str] = (),
) -> ResolvedSecrets:
    """Read the values of the secrets a spec names, from this machine.

    ``from`` is an environment variable name (read from ``env``, default ``os.environ``) or
    ``file:<path>``. A spec can come from somewhere you do not control, and naming a source is
    all it takes to send that source to a Cube, so nothing is read without your say-so: an
    environment variable must be in ``allow_env``, and a file must be inside ``spec_dir`` (the
    folder of the spec file, after links are resolved) or inside a folder or be a file listed in
    ``allow_files``. The error lists the sources (names and places, never values).

    A missing required secret raises ``SecretsError`` listing all of them, so a caller can stop
    before any API call. A value is at most 4096 bytes, at least 4 characters (the output mask
    cannot protect a shorter one), with no NUL byte, and all together at most 32 KB. One trailing
    newline of a file is dropped. Variables that start with ``KROVA_`` are never read.
    """
    environment = os.environ if env is None else env
    values: dict[str, Secret] = {}
    skipped: list[str] = []
    missing: list[str] = []
    missing_text: list[str] = []
    total = 0
    # A bare string is one name or one path: it must not turn into a substring test or a list of
    # characters.
    allowed_env = [allow_env] if isinstance(allow_env, str) else list(allow_env)
    allowed_files = (
        [allow_files] if isinstance(allow_files, str | os.PathLike) else list(allow_files)
    )

    for secret in declared:
        if secret.from_.startswith("file:") and "\0" in secret.from_:
            raise SecretsError(
                f"Secret {secret.name}: the file path contains a NUL byte, which no path can hold."
            )
    not_allowed = [
        s
        for s in declared
        if (
            s.from_ not in allowed_env
            if not s.from_.startswith("file:")
            else not (
                (spec_dir is not None and _inside(s.from_[5:], os.fspath(spec_dir)))
                or any(_inside(s.from_[5:], os.fspath(a)) for a in allowed_files)
            )
        )
    ]
    if not_allowed:
        raise SecretsError(
            "The spec reads secrets from this machine, and these sources are not allowed: "
            f"{', '.join(secret_sources(not_allowed))}. Pass allow_env=[...] for environment "
            "variables and allow_files=[...] for files outside the spec's folder (through "
            "Sandbox.create: allow_secret_env and allow_secret_files) to say they are yours. "
            "Nothing was created."
        )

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
        check_secret_length(secret.name, text)
        size = len(utf8_bytes(text))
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
    return _RedactedBytes(utf8_bytes("".join(lines)))


def parse_env_file(text: str) -> list[str]:
    """The values in a file of ``NAME='value'`` lines, as ``render_env_file`` writes it. Used to
    learn what a Cube's ``secrets.env`` holds, so output can be masked. A value may span lines;
    anything that is not an assignment is skipped."""
    values: list[str] = []
    for match in re.finditer(r"^[A-Za-z_][A-Za-z0-9_]*=((?:'[^']*'|\\'|[^\s'])+)", text, re.M):
        try:
            parts = shlex.split(match.group(1))
        except ValueError:
            continue
        if parts:
            values.append(parts[0])
    return values


def _spellings(text: str) -> set[str]:
    """The ways a command is likely to print a value: as it is, shell-quoted, base64 (standard
    and URL-safe, with and without padding, and the whole three-byte groups on their own, which is
    all that is left of it when more data follows) and percent-encoded."""
    forms = {text, text.replace("'", "'\\''")}
    raw = text.encode("utf-8")
    for encode in (base64.b64encode, base64.urlsafe_b64encode):
        whole = encode(raw).decode("ascii")
        forms.update({whole, whole.rstrip("=")})
        forms.add(encode(raw[: len(raw) - len(raw) % 3]).decode("ascii"))
    for encoded in (urllib.parse.quote(text, safe=""), urllib.parse.quote_plus(text)):
        # Percent escapes come in both cases (%2F and %2f); the value's own letters stay as is.
        lowered = re.sub(r"%[0-9A-F]{2}", lambda m: m.group().lower(), encoded)
        forms.update({encoded, lowered})
    return {form for form in forms if len(form) >= MIN_SECRET_CHARS}


class SecretMasker:
    """Replaces each secret value, in the spellings ``_spellings`` lists, with ``***``. Call it on a
    whole text, or call ``stream()`` for output that arrives in chunks.

    It is best effort: it cannot see a value that a command has changed in another way (split
    over lines, reversed, encrypted, cut). Values under 4 characters are left alone so that a
    short one does not garble the text; ``resolve_secrets`` refuses them.
    """

    def __init__(self, values: Sequence[str | Secret]) -> None:
        forms: set[str] = set()
        for item in values:
            text = item.reveal() if isinstance(item, Secret) else item
            if len(text) >= MIN_SECRET_CHARS:
                forms |= _spellings(text)
        ordered = sorted(forms, key=len, reverse=True)
        self._pattern = re.compile("|".join(re.escape(f) for f in ordered)) if ordered else None
        # A value that straddles two chunks starts at most this far from the end of the first.
        self.hold = max((len(f) for f in ordered), default=1) - 1

    def __call__(self, text: str) -> str:
        return text if self._pattern is None else self._pattern.sub(_REDACTED, text)

    def stream(self) -> StreamMask:
        """A fresh state for one stream of output."""
        return StreamMask(self)

    def __repr__(self) -> str:
        return "SecretMasker(***)"


class StreamMask:
    """Masks output that arrives in pieces. It holds back the last ``hold`` characters (the
    longest spelling minus one) until more arrives, so a value split between two chunks is still
    found; ``flush()`` gives the rest at the end. One per stream, not shared between threads."""

    def __init__(self, masker: SecretMasker) -> None:
        self._masker = masker
        self._buffer = ""

    def feed(self, text: str) -> str:
        """Add a chunk and return the text that can no longer start a secret, masked."""
        self._buffer += text
        pattern = self._masker._pattern  # noqa: SLF001
        if pattern is None:
            out, self._buffer = self._buffer, ""
            return out
        cut = len(self._buffer) - self._masker.hold
        if cut <= 0:
            return ""
        for match in pattern.finditer(self._buffer):
            if match.start() >= cut:
                break
            cut = max(cut, match.end())
        out, self._buffer = self._buffer[:cut], self._buffer[cut:]
        return pattern.sub(_REDACTED, out)

    def flush(self) -> str:
        """The held-back text, masked. The stream is empty afterwards."""
        out, self._buffer = self._buffer, ""
        return self._masker(out)


def mask_secrets(values: Sequence[str | Secret]) -> SecretMasker:
    """A masker for these secret values: ``mask_secrets(values)(text)`` replaces each value in
    ``text`` with ``***``, as a last guard on output a person or a model will read. See
    ``SecretMasker``."""
    return SecretMasker(values)
