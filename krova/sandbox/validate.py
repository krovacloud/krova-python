"""Check a spec against the v1 JSON Schema and the rules the schema cannot express.

The schema is the file ``krova-spec-v1.json`` shipped in this package, the same file the Node SDK
ships and krova.cloud publishes. ``validate_spec`` runs it with ``jsonschema`` (draft 2020-12),
turns each failure into one plain sentence that names the path and never repeats a value, and then
applies the rules the schema cannot say: duration ranges, an image with a template, a secret that
is also an env name, size totals and the label key ``sandbox``.
"""

from __future__ import annotations

import copy
import functools
import json
import math
import re
from collections.abc import Mapping
from importlib import resources
from typing import Any

from .builder import RESERVED_BUILDER_LABELS
from .parse import MAX_NODES
from .types import (
    Command,
    ReadyCheck,
    ResolvedSecret,
    SandboxSpec,
    SpecError,
    SpecFile,
    SpecIdle,
    SpecIssue,
    SpecPort,
    SpecResources,
    SpecServices,
    SpecSync,
    ValidatedSpec,
)

# Where the schema is published. Krova Cloud hosts it, so the URL can be ahead of the deploy.
SCHEMA_URL = "https://krova.cloud/schemas/krova-spec/v1.json"
# The highest ``version`` this reader knows.
SPEC_VERSION = 1

DEFAULT_IMAGE = "ubuntu-24.04"
DEFAULT_RESOURCES = {"vcpu": 2, "ramGb": 4, "diskGb": 20}
DEFAULT_TTL_MINUTES = 1440
DEFAULT_WORKDIR = "~/work"
DEFAULT_TIMEOUTS = {"setup": "10m", "create": "5m", "start": "5m", "ready": "2m", "test": "30m"}

_MIN_TTL_MINUTES = 5
_MAX_TTL_MINUTES = 43_200
_MIN_IDLE_MINUTES = 10
_MAX_IDLE_MINUTES = 10_080
_MAX_ENV_VALUE_BYTES = 4096
_MAX_ENV_TOTAL_BYTES = 32 * 1024
_MAX_DEPTH = 64
_RESERVED_KEYS = ("user", "network", "source", "volumes", "gpu", "dockerfile")
NAME_PATTERN = re.compile(r"^[A-Za-z0-9]([A-Za-z0-9._-]{0,61}[A-Za-z0-9])?\Z")

_UNIT_SECONDS = {"s": 1, "m": 60, "h": 3600, "d": 86400}
_DURATION = re.compile(r"^[1-9][0-9]*[smhd]\Z")
# The largest whole number a JavaScript number holds exactly: a duration in milliseconds above
# it has no value in Node (``durationMs`` gives undefined), so a wait on it would never end.
_MAX_TIMER_MS = 2**53 - 1


def duration_seconds(text: object) -> int | None:
    """``"90m"`` to ``5400``. Anything that is not a whole number and a unit gives ``None``."""
    if not isinstance(text, str) or not _DURATION.match(text):
        return None
    return int(text[:-1]) * _UNIT_SECONDS[text[-1]]


@functools.cache
def spec_schema() -> dict[str, Any]:
    """The v1 JSON Schema as shipped in this package. Treat it as read-only."""
    text = resources.files(__package__).joinpath("krova-spec-v1.json").read_text(encoding="utf-8")
    return json.loads(text)


def _anchor(pattern: str) -> str:
    # JSON Schema patterns follow ECMAScript, where ``$`` ends the text. In Python ``$`` also
    # matches before a final newline, so "demo\n" would pass a name check that Node refuses.
    return (
        pattern[:-1] + r"\Z" if pattern.endswith("$") and not pattern.endswith("\\$") else pattern
    )


def _ecma_patterns(node: Any) -> Any:
    if isinstance(node, dict):
        out: dict[str, Any] = {}
        for key, value in node.items():
            if key == "pattern" and isinstance(value, str):
                out[key] = _anchor(value)
            elif key == "patternProperties" and isinstance(value, dict):
                out[key] = {_anchor(p): _ecma_patterns(v) for p, v in value.items()}
            else:
                out[key] = _ecma_patterns(value)
        return out
    if isinstance(node, list):
        return [_ecma_patterns(item) for item in node]
    return node


@functools.cache
def _validator() -> Any:
    from jsonschema import Draft202012Validator

    schema = _ecma_patterns(spec_schema())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def _escape(key: str) -> str:
    return key.replace("~", "~0").replace("/", "~1")


def _pointer(parts: Any) -> str:
    return "".join("/" + _escape(str(p)) for p in parts)


def _is_map(value: Any) -> bool:
    return isinstance(value, dict)


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


_DURATION_PATH = re.compile(r"^/(ttl|idle/after|timeouts/[A-Za-z]+)$")
_DURATION_HELP = (
    "must be a duration string such as 30m, 24h or 7d (a whole number and a unit: s, m, h or d). "
    "A bare number is refused, because tools disagree on whether it means seconds or milliseconds."
)
NAME_RULE = (
    "name must be 1 to 63 letters, digits, dots, underscores or hyphens, starting and ending "
    "with a letter or digit"
)
_LABEL_KEY_RULE = (
    "Label keys use lowercase letters, digits, dots, underscores and hyphens, 1 to 63 "
    "characters, and start and end with a letter or digit"
)
_LABEL_VALUE_RULE = (
    "Label values use letters, digits, dots, underscores and hyphens, up to 63 characters, and "
    "start and end with a letter or digit"
)
_ENVNAME_RULE = (
    "Names use letters, digits and underscores, do not start with a digit, and do not start "
    "with KROVA_"
)
_COMMAND_RULE = "must be a command: a string, a list of strings, or a map of names to commands"

_TYPE_WORDS = {
    "integer": "a whole number",
    "string": "a string",
    "boolean": "true or false",
    "object": "a map",
    "array": "a list",
    "null": "null",
}


def _describe(error: Any, reported: set[tuple[str, str]]) -> list[SpecIssue]:
    """The plain sentences for one schema failure; a failure can name more than one key."""
    path = _pointer(error.absolute_path)
    keyword = error.validator
    value = error.validator_value

    def issue(message: str, at: str | None = None) -> list[SpecIssue]:
        return [SpecIssue(path if at is None else at, message)]

    if keyword == "additionalProperties":
        schema = error.schema
        known = schema.get("properties", {})
        patterns = [re.compile(p) for p in schema.get("patternProperties", {})]
        unknown = [
            key
            for key in error.instance
            if key not in known and not any(p.search(key) for p in patterns)
        ]
        return [
            SpecIssue(
                f"{path}/{_escape(key)}",
                f'unknown key "{key}". Use a key that starts with x- for your own data, or '
                "upgrade the Krova tool if this key is newer than the tool.",
            )
            for key in unknown
        ]
    if keyword == "required":
        out: list[SpecIssue] = []
        for name in value:
            if name not in error.instance and (path, name) not in reported:
                reported.add((path, name))
                out.append(SpecIssue(path, f"{name} is required"))
        return out
    if keyword in ("type", "pattern") and _DURATION_PATH.match(path):
        return issue(_DURATION_HELP)
    if "propertyNames" in error.schema_path:
        key = str(error.instance)
        at = f"{path}/{_escape(key)}"
        if path == "/labels":
            return issue(f'"{key}" is not a valid label key. {_LABEL_KEY_RULE}.', at)
        return issue(f'"{key}" is not a valid name. {_ENVNAME_RULE}.', at)
    if keyword == "type":
        types = [value] if isinstance(value, str) else list(value)
        if re.match(r"^/files/\d+/mode$", path):
            return issue(
                'must be a string such as "0644" (a bare 0644 in YAML is read as the number 644)'
            )
        return issue("must be " + " or ".join(_TYPE_WORDS.get(t, t) for t in types))
    if keyword == "enum":
        return issue("must be one of: " + ", ".join(str(v) for v in value))
    if keyword == "minimum":
        return issue(f"must be at least {value}")
    if keyword == "maximum":
        return issue(f"must be at most {value}")
    if keyword == "multipleOf":
        return issue(f"must be a multiple of {value}")
    if keyword == "minLength":
        return issue("must not be empty" if value == 1 else f"must be at least {value} characters")
    if keyword == "maxLength":
        return issue(f"must be at most {value} characters")
    if keyword in ("minItems", "minProperties"):
        return issue("must not be empty")
    if keyword in ("maxItems", "maxProperties"):
        return issue(f"must have at most {value} entries")
    if keyword == "uniqueItems":
        return issue("must not have duplicate names")
    if keyword == "pattern":
        if path == "/name":
            return issue(NAME_RULE)
        if re.match(r"^/labels/[^/]+$", path):
            return issue(f"{_LABEL_VALUE_RULE}.")
        if re.match(r"^/secrets/\d+$", path):
            return issue(f"is not a valid secret name. {_ENVNAME_RULE}.")
        if re.match(r"^/files/\d+/mode$", path):
            return issue('must be octal digits such as "0644"')
        if path.endswith("/url"):
            return issue("must start with http:// or https://")
        return issue("is not in the required format")
    if keyword in ("oneOf", "anyOf"):
        if path == "/ready":
            return issue("must be a command, {port}, {url, status} or {run}")
        if re.match(r"^/files/\d+$", path):
            return issue("must have content or from, and not both")
        if re.match(r"^/(setup|create|start|test)(/|$)", path) or path.startswith("/ready/"):
            return issue(_COMMAND_RULE)
        return issue("does not match any allowed form")
    # The library's own text repeats the value, so this says only where it is wrong.
    return issue("is not valid")


def _clone(value: Any, state: dict[str, int], depth: int = 0) -> Any:
    """A deep copy that holds only plain data, with whole-number floats as ints (as in JSON,
    where ``1.0`` and ``1`` are one number). Refuses cycles, runaway size and anything that is
    not data."""
    state["nodes"] += 1
    if state["nodes"] > MAX_NODES or depth > _MAX_DEPTH:
        raise SpecError([SpecIssue("", "The spec is nested too deeply or holds too many values.")])
    if value is None or isinstance(value, bool | str):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if math.isfinite(value) and value.is_integer() and abs(value) < 2**53:
            return int(value)
        return value
    if isinstance(value, Mapping):
        out: dict[str, Any] = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise SpecError([SpecIssue("", "Every key in a spec must be text.")])
            out[key] = _clone(item, state, depth + 1)
        return out
    if isinstance(value, list | tuple):
        return [_clone(item, state, depth + 1) for item in value]
    raise SpecError(
        [
            SpecIssue(
                "", "The spec holds a value that is not plain data (text, number, list or map)."
            )
        ]
    )


def _check_version(raw: Any) -> list[SpecIssue]:
    if not _is_map(raw):
        return [SpecIssue("", "The spec must be a map of keys, such as version: 1.")]
    if "version" not in raw:
        return [SpecIssue("/version", "version is required. Start the file with version: 1.")]
    version = raw["version"]
    if _is_int(version) and version > SPEC_VERSION:
        return [
            SpecIssue(
                "/version",
                f"version {version} needs a newer Krova tool. This one reads version "
                f"{SPEC_VERSION}. Upgrade the tool; it will not guess.",
            )
        ]
    if not _is_int(version) or version != SPEC_VERSION:
        return [SpecIssue("/version", f"version must be the number {SPEC_VERSION}.")]
    return []


def _delete_at(root: Any, parts: list[Any], key: str) -> None:
    node = root
    for part in parts:
        node = node[part]
    if isinstance(node, dict):
        node.pop(key, None)


def validate_spec(
    spec_input: Any, *, lenient: bool = False, default_name: str | None = None
) -> ValidatedSpec:
    """Check a spec (already read from YAML or JSON) and return it with its defaults applied.

    Strict by default: an unknown key is an error that names the key. With ``lenient``, unknown
    keys are dropped with a warning; every other error still stops. ``x-`` keys are allowed in
    structural maps, are kept in ``spec.extensions`` (top level only) and are never sent or
    hashed. The input is not changed. Raises ``SpecError``, whose ``issues`` lists every problem;
    no message repeats a value from the spec.

    ``default_name`` is the name to use when the spec has none, such as the name of its folder.
    """
    raw = _clone(spec_input, {"nodes": 0}) if isinstance(spec_input, Mapping) else spec_input
    version_issues = _check_version(raw)
    if version_issues:
        raise SpecError(version_issues)

    validator = _validator()
    reserved = [
        SpecIssue(f"/{_escape(key)}", f'"{key}" is reserved, not supported yet. Remove it.')
        for key in raw
        if key in _RESERVED_KEYS
    ]
    warnings: list[SpecIssue] = []
    issues: list[SpecIssue] = []
    for _ in range(8):
        errors = [e for e in validator.iter_errors(raw) if e.validator is not None]
        reported: set[tuple[str, str]] = set()
        issues = [i for e in errors for i in _describe(e, reported)]
        if not lenient:
            break
        unknown = [e for e in errors if e.validator == "additionalProperties"]
        if not unknown:
            break
        for e in unknown:
            for found in _describe(e, reported):
                key = found.path.rsplit("/", 1)[-1].replace("~1", "/").replace("~0", "~")
                _delete_at(raw, list(e.absolute_path), key)
                warnings.append(found)
        # Validate again without those keys.
    issues = reserved + issues
    if issues:
        raise SpecError(issues)

    semantic: list[SpecIssue] = []
    spec = _resolve(raw, default_name, semantic)
    if semantic:
        raise SpecError(semantic)
    return ValidatedSpec(spec=spec, warnings=warnings)


def _byte_len(text: str) -> int:
    return len(text.encode("utf-8"))


def _check_env(mapping: dict[str, str] | None, where: str, out: list[SpecIssue]) -> dict[str, str]:
    env = dict(mapping or {})
    total = 0
    for name, value in env.items():
        if "\0" in value:
            out.append(SpecIssue(f"/{where}/{name}", "must not contain a NUL byte"))
        if _byte_len(value) > _MAX_ENV_VALUE_BYTES:
            out.append(
                SpecIssue(f"/{where}/{name}", f"must be at most {_MAX_ENV_VALUE_BYTES} bytes")
            )
        total += _byte_len(name) + _byte_len(value)
    if total > _MAX_ENV_TOTAL_BYTES:
        out.append(
            SpecIssue(
                f"/{where}", "is over the limit of 32 KB in total (names and values together)"
            )
        )
    return env


def _command(value: Any) -> Command | None:
    return None if value is None else copy.deepcopy(value)


def _resolve(raw: dict[str, Any], default_name: str | None, out: list[SpecIssue]) -> SandboxSpec:
    # name
    name = raw.get("name")
    if name is None:
        if default_name is not None and NAME_PATTERN.match(default_name):
            name = default_name
        else:
            if default_name is not None:
                message = (
                    f'name is required: the spec has none, and "{default_name}" is not a valid '
                    f"name. {NAME_RULE}."
                )
            else:
                message = f"name is required: the spec has none. {NAME_RULE}."
            out.append(SpecIssue("/name", message))
            name = ""

    # image or template
    image = raw.get("image")
    template = raw.get("template")
    if image is not None and template is not None:
        out.append(
            SpecIssue(
                "/template",
                "set image or template, not both: a Cube made from a template takes the "
                "template's image",
            )
        )

    # ttl and idle
    ttl_minutes: int | None = DEFAULT_TTL_MINUTES
    if "ttl" in raw and raw["ttl"] is None:
        ttl_minutes = None
    elif "ttl" in raw:
        seconds = duration_seconds(raw["ttl"]) or 0
        ttl_minutes = seconds // 60
        if seconds % 60 != 0 or not _MIN_TTL_MINUTES <= ttl_minutes <= _MAX_TTL_MINUTES:
            out.append(
                SpecIssue(
                    "/ttl",
                    "must be 5m to 30d, in whole minutes (null keeps the sandbox until you "
                    "delete it)",
                )
            )
    idle: SpecIdle | None = None
    raw_idle = raw.get("idle")
    if raw_idle:
        seconds = duration_seconds(raw_idle["after"]) or 0
        after = seconds // 60
        if seconds % 60 != 0 or not _MIN_IDLE_MINUTES <= after <= _MAX_IDLE_MINUTES:
            out.append(SpecIssue("/idle/after", "must be 10m to 7d, in whole minutes"))
        idle = SpecIdle(after_minutes=after, action=raw_idle.get("action", "stop"))

    # labels
    labels = dict(raw.get("labels") or {})
    for key in labels:
        if key == "sandbox":
            out.append(
                SpecIssue(
                    "/labels/sandbox",
                    "is reserved: Krova sets the label sandbox from the name of the sandbox",
                )
            )
        elif key in ("sandbox-id", "sandbox-run"):
            out.append(
                SpecIssue(
                    f"/labels/{key}",
                    f"is reserved: Krova sets the label {key}, which marks the Cubes this tool "
                    "made",
                )
            )
        elif key in RESERVED_BUILDER_LABELS:
            out.append(
                SpecIssue(
                    f"/labels/{key}",
                    f"is reserved: Krova sets the label {key}, which marks the template "
                    "builders and templates this tool makes",
                )
            )
        elif key.startswith("krova."):
            out.append(
                SpecIssue(
                    f"/labels/{_escape(key)}",
                    'is reserved: label keys starting with "krova." belong to Krova',
                )
            )

    # env and secrets
    env = _check_env(raw.get("env"), "env", out)
    setup_env = _check_env(raw.get("setupEnv"), "setupEnv", out)
    raw_secrets = raw.get("secrets")
    secrets: list[ResolvedSecret] = []
    if isinstance(raw_secrets, list):
        secrets = [ResolvedSecret(name=n, from_=n, required=True) for n in raw_secrets]
    elif isinstance(raw_secrets, dict):
        for n, definition in raw_secrets.items():
            definition = definition or {}
            secrets.append(
                ResolvedSecret(
                    name=n,
                    from_=definition.get("from", n),
                    required=definition.get("required", True),
                )
            )
    for secret in secrets:
        if secret.name in env:
            out.append(
                SpecIssue(
                    f"/secrets/{secret.name}",
                    "is also in env: a name is either a literal value or a secret, not both",
                )
            )

    # files
    for index, entry in enumerate(raw.get("files") or []):
        if isinstance(entry.get("from"), str) and "\0" in entry["from"]:
            out.append(SpecIssue(f"/files/{index}/from", "must not contain a NUL byte"))
    files = [
        SpecFile(
            path=f["path"],
            content=f.get("content"),
            from_=f.get("from"),
            mode=f.get("mode", "0644"),
            phase=f.get("phase", "create"),
        )
        for f in raw.get("files") or []
    ]

    # timeouts
    raw_timeouts = raw.get("timeouts") or {}
    timeouts: dict[str, float] = {}
    for phase, default in DEFAULT_TIMEOUTS.items():
        seconds = duration_seconds(raw_timeouts.get(phase, default))
        # The schema takes any run of digits, but a duration too large for a safe integer has no
        # milliseconds value in Node, and a wait on it would never end. Refuse it, as Node does.
        if seconds is None or seconds * 1000 > _MAX_TIMER_MS:
            out.append(
                SpecIssue(
                    f"/timeouts/{phase}",
                    "must be a duration that fits the tool's timer (a smaller number with s, m, "
                    "h or d)",
                )
            )
        timeouts[phase] = float(seconds or 0)

    # ready
    ready: ReadyCheck | None = None
    raw_ready = raw.get("ready")
    if raw_ready is not None:
        if _is_map(raw_ready) and _is_int(raw_ready.get("port")):
            ready = ReadyCheck(kind="port", port=raw_ready["port"])
        elif _is_map(raw_ready) and isinstance(raw_ready.get("url"), str):
            status = raw_ready.get("status")
            ready = ReadyCheck(
                kind="url", url=raw_ready["url"], status=status if _is_int(status) else 200
            )
        elif _is_map(raw_ready) and len(raw_ready) == 1 and raw_ready.get("run") is not None:
            ready = ReadyCheck(kind="command", command=_command(raw_ready["run"]))
        else:
            ready = ReadyCheck(kind="command", command=_command(raw_ready))

    # services, ports, sync
    raw_services = raw.get("services")
    services = None
    if raw_services:
        compose = raw_services["compose"]
        services = SpecServices(
            compose=[compose] if isinstance(compose, str) else list(compose),
            run=list(raw_services.get("run", [])),
        )
    ports = [
        SpecPort(port=p)
        if _is_int(p)
        else SpecPort(port=p["port"], label=p.get("label"), protocol=p.get("protocol"))
        for p in raw.get("ports") or []
    ]
    raw_sync = raw.get("sync")
    sync = (
        SpecSync(
            from_=raw_sync["from"], to=raw_sync["to"], exclude=list(raw_sync.get("exclude", []))
        )
        if raw_sync
        else None
    )

    resources = {**DEFAULT_RESOURCES, **(raw.get("resources") or {})}
    # Defense in depth: the schema already refuses these.
    out.extend(
        SpecIssue(f"/{key}", f'"{key}" is reserved, not supported yet. Remove it.')
        for key in raw
        if key in _RESERVED_KEYS
    )

    return SandboxSpec(
        name=name,
        image=None if template is not None else (image or DEFAULT_IMAGE),
        template=template,
        resources=SpecResources(
            vcpu=resources["vcpu"], ram_gb=resources["ramGb"], disk_gb=resources["diskGb"]
        ),
        region=raw.get("region"),
        ttl_minutes=ttl_minutes,
        idle=idle,
        labels=labels,
        workdir=raw.get("workdir", DEFAULT_WORKDIR),
        env=env,
        setup_env=setup_env,
        secrets=secrets,
        files=files,
        setup=_command(raw.get("setup")),
        create=_command(raw.get("create")),
        start=_command(raw.get("start")),
        ready=ready,
        test=_command(raw.get("test")),
        timeouts=timeouts,
        services=services,
        ports=ports,
        sync=sync,
        extensions={k: copy.deepcopy(v) for k, v in raw.items() if k.startswith("x-")},
    )
