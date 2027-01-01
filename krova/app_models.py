"""Models returned by the app-platform resources.

The app-platform routes answer with assorted JSON shapes that the OpenAPI document does not
describe field by field yet, so these are hand-written frozen dataclasses like ``PreviewCreated``
and ``ResizeResult``. Every field the API sends that a class does not name stays readable through
``additional_properties`` (and as a snake_case attribute), so a new server field does not break a
call. Snake_case attribute names mirror the API's camelCase names, as the generated models do.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, fields
from typing import Any, ClassVar, Generic, TypeVar

from ._http import camel

T = TypeVar("T")


def _parse(
    cls: type[T],
    data: object,
    convert: Mapping[str, Callable[[Any], Any]] | None = None,
) -> T:
    """Build ``cls`` from an API object, keeping unnamed fields in ``additional_properties``."""
    src: Mapping[str, Any] = data if isinstance(data, Mapping) else {}
    conversions = convert or {}
    aliases = getattr(cls, "_field_aliases", {})
    values: dict[str, Any] = {}
    used: set[str] = set()
    for item in fields(cls):  # type: ignore[arg-type]
        if item.name == "additional_properties":
            continue
        candidates = [aliases[item.name]] if item.name in aliases else []
        candidates.extend([item.name, camel(item.name)])
        for key in candidates:
            if key in src:
                raw = src[key]
                used.add(key)
                convert_fn = conversions.get(item.name)
                values[item.name] = convert_fn(raw) if convert_fn is not None else raw
                break
    obj = cls(**values)  # type: ignore[call-arg]
    extra = {key: value for key, value in src.items() if key not in used}
    object.__setattr__(obj, "additional_properties", extra)
    return obj


def _list_of(cls: type[T]) -> Callable[[Any], list[T]]:
    def convert(value: Any) -> list[T]:
        if not isinstance(value, list):
            return []
        return [cls.from_dict(item) if isinstance(item, Mapping) else item for item in value]  # type: ignore[attr-defined]

    return convert


def _model_of(cls: type[T]) -> Callable[[Any], T | None]:
    def convert(value: Any) -> T | None:
        if value is None:
            return None
        if isinstance(value, Mapping):
            return cls.from_dict(value)  # type: ignore[attr-defined]
        return value  # type: ignore[return-value]

    return convert


@dataclass(frozen=True)
class _Model:
    additional_properties: dict[str, Any] = field(
        default_factory=dict, init=False, repr=False, compare=False
    )

    _field_aliases: ClassVar[dict[str, str]] = {}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> Any:
        return _parse(cls, data)

    def __getattr__(self, name: str) -> Any:
        if name.startswith("__"):
            raise AttributeError(name)
        extra = object.__getattribute__(self, "additional_properties")
        if name in extra:
            return extra[name]
        key = camel(name)
        if key in extra:
            return extra[key]
        raise AttributeError(f"{type(self).__name__!r} object has no attribute {name!r}")

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for item in fields(self):  # type: ignore[arg-type]
            if item.name == "additional_properties":
                continue
            value = getattr(self, item.name)
            if isinstance(value, _Model):
                result[camel(item.name)] = value.to_dict()
            elif isinstance(value, list):
                result[camel(item.name)] = [
                    entry.to_dict() if isinstance(entry, _Model) else entry for entry in value
                ]
            elif isinstance(value, dict):
                result[camel(item.name)] = {
                    key: entry.to_dict() if isinstance(entry, _Model) else entry
                    for key, entry in value.items()
                }
            elif value is not None:
                result[camel(item.name)] = value
        result.update(self.additional_properties)
        return result


@dataclass(frozen=True)
class CursorPage(Generic[T]):
    """One page of a cursor-paginated list: the items and the cursor for the next page."""

    items: list[T]
    next_cursor: str | None = None


# ── Apps ───────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class AppDomain(_Model):
    """A hostname attached to an app. ``kind`` is ``default`` or ``custom``."""

    id: str | None = None
    hostname: str | None = None
    app_id: str | None = None
    kind: str | None = None
    is_primary: bool | None = None
    status: str | None = None
    url: str | None = None
    port: int | None = None
    container_port: int | None = None
    app_port_id: str | None = None
    service: str | None = None
    rename_count: int | None = None
    renamed_at: str | None = None
    created_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AppDomain:
        return _parse(cls, data)


@dataclass(frozen=True)
class AppPort(_Model):
    """One exposed port of an app."""

    id: str | None = None
    container_port: int | None = None
    service: str | None = None
    primary: bool | None = None
    protocol: str | None = None
    expose: bool | None = None
    host_port: int | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AppPort:
        return _parse(cls, data)


@dataclass(frozen=True)
class EnvKey(_Model):
    """One env key: its name, whether it is secret, its scope and when it changed, never a value.

    ``scope`` is ``runtime`` (serving container), ``build`` (build inputs only) or ``both``.
    """

    key: str | None = None
    secret: bool | None = None
    scope: str | None = None
    description: str | None = None
    updated_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> EnvKey:
        return _parse(cls, data)


@dataclass(frozen=True)
class Release(_Model):
    id: str | None = None
    number: int | None = None
    image_digest: str | None = None
    created_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> Release:
        return _parse(cls, data)


@dataclass(frozen=True)
class App(_Model):
    """An app, compose stack or database on the workspace Cube."""

    id: str | None = None
    name: str | None = None
    kind: str | None = None
    status: str | None = None
    health: str | None = None
    revision: int | None = None
    status_reason: str | None = None
    project_id: str | None = None
    project_name: str | None = None
    project_slug: str | None = None
    default_url: str | None = None
    hostnames: list[str] = field(default_factory=list)
    source_summary: str | None = None
    source: dict[str, Any] | None = None
    auto_deploy: bool | None = None
    trigger_tags: list[str] = field(default_factory=list)
    updated_at: str | None = None
    created_at: str | None = None
    current_release: Release | None = None
    last_deployment: dict[str, Any] | None = None
    port: int | None = None
    ports: list[AppPort] = field(default_factory=list)
    limits: dict[str, Any] | None = None
    health_check: dict[str, Any] | None = None
    restart_policy: str | None = None
    command: str | None = None
    args: list[str] = field(default_factory=list)
    pids_limit: int | None = None
    stop_grace_seconds: int | None = None
    log_max_size_mb: int | None = None
    log_max_files: int | None = None
    applied_revision: int | None = None
    env_keys: list[EnvKey] = field(default_factory=list)
    domains: list[AppDomain] = field(default_factory=list)
    labels: dict[str, str] = field(default_factory=dict)
    volumes: list[Any] = field(default_factory=list)
    in_flight_deployment: dict[str, Any] | None = None
    password_enabled: bool | None = None
    allow_terminal: bool | None = None
    applied: bool | None = None
    note: str | None = None

    _field_aliases: ClassVar[dict[str, str]] = {}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> App:
        return _parse(
            cls,
            data,
            {
                "current_release": _model_of(Release),
                "ports": _list_of(AppPort),
                "env_keys": _list_of(EnvKey),
                "domains": _list_of(AppDomain),
            },
        )


@dataclass(frozen=True)
class AppPage(CursorPage[App]):
    @property
    def apps(self) -> list[App]:
        return self.items


@dataclass(frozen=True)
class EnvResponse(_Model):
    app_id: str | None = None
    revision: int | None = None
    keys: list[EnvKey] = field(default_factory=list)
    redeploy_required: bool | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> EnvResponse:
        return _parse(cls, data, {"keys": _list_of(EnvKey)})


@dataclass(frozen=True)
class EnvExport(_Model):
    """A names-only env template export: empty values, key metadata and flags only."""

    app_id: str | None = None
    format: str | None = None
    content: str | None = None
    keys: list[EnvKey] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> EnvExport:
        return _parse(cls, data, {"keys": _list_of(EnvKey)})


@dataclass(frozen=True)
class SpaceEnvResponse(_Model):
    """Workspace-shared env key names, flags, scopes and timestamps, never values."""

    space_id: str | None = None
    keys: list[EnvKey] = field(default_factory=list)
    redeploy_required: bool | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> SpaceEnvResponse:
        return _parse(cls, data, {"keys": _list_of(EnvKey)})


@dataclass(frozen=True)
class SpaceEnvUpdateResult(_Model):
    space_id: str | None = None
    applied: dict[str, Any] | None = None
    keys: list[EnvKey] = field(default_factory=list)
    redeploy_required: bool | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> SpaceEnvUpdateResult:
        return _parse(cls, data, {"keys": _list_of(EnvKey)})


@dataclass(frozen=True)
class EnvUpdateResult(_Model):
    app_id: str | None = None
    applied: dict[str, Any] | None = None
    keys: list[EnvKey] = field(default_factory=list)
    redeploy_required: bool | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> EnvUpdateResult:
        return _parse(cls, data, {"keys": _list_of(EnvKey)})


@dataclass(frozen=True)
class AppMountBackup(_Model):
    """The backup policy attached to an app's named volume."""

    enabled: bool | None = None
    last_run_at: str | None = None
    policy_id: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AppMountBackup:
        return _parse(cls, data)


@dataclass(frozen=True)
class AppMount(_Model):
    """One app mount: a Docker named volume, a data directory or an inline file."""

    id: str | None = None
    app_id: str | None = None
    kind: str | None = None
    name: str | None = None
    mount_path: str | None = None
    host_path: str | None = None
    content: str | None = None
    read_only: bool | None = None
    size_limit_mb: int | None = None
    backup: AppMountBackup | None = None
    created_at: str | None = None
    updated_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AppMount:
        return _parse(cls, data, {"backup": _model_of(AppMountBackup)})


@dataclass(frozen=True)
class BuildEstimate(_Model):
    """Build memory estimate for an app's repository and the workspace build-cap state."""

    available_mb: int | None = None
    build_lease: dict[str, Any] | None = None
    detected: dict[str, Any] | None = None
    estimate_mb: int | None = None
    note: str | None = None
    source: str | None = None
    version: int | None = None
    cap_state: dict[str, Any] | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> BuildEstimate:
        return _parse(cls, data)


@dataclass(frozen=True)
class BuildCachePurgeResult(_Model):
    """The answer of the build-cache purge route: queued (``purging``) or nothing to clean."""

    app_id: str | None = None
    state: str | None = None
    job_id: str | None = None
    purged: bool | None = None
    reason: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> BuildCachePurgeResult:
        return _parse(cls, data)


@dataclass(frozen=True)
class AppPowerResult(_Model):
    app_id: str | None = None
    state: str | None = None
    already_running: bool | None = None
    job_id: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AppPowerResult:
        return _parse(cls, data)


@dataclass(frozen=True)
class Deleted(_Model):
    """The answer of a delete route: ``deleted`` and the id removed."""

    deleted: bool | None = None
    id: str | None = None
    backups_kept: int | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> Deleted:
        return _parse(cls, data)


@dataclass(frozen=True)
class DomainVerifyResult(_Model):
    domain_id: str | None = None
    status: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> DomainVerifyResult:
        return _parse(cls, data)


# ── Deployments ────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class DeployResult(_Model):
    """A queued deployment, for a deploy or a rollback."""

    deployment_id: str | None = None
    app_id: str | None = None
    status: str | None = None
    phase: str | None = None
    source: dict[str, Any] | None = None
    rollback_of: dict[str, Any] | None = None
    created_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> DeployResult:
        return _parse(cls, data)


@dataclass(frozen=True)
class DeploymentStep(_Model):
    key: str | None = None
    label: str | None = None
    state: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> DeploymentStep:
        return _parse(cls, data)


@dataclass(frozen=True)
class Deployment(_Model):
    id: str | None = None
    app_id: str | None = None
    app_name: str | None = None
    status: str | None = None
    phase: str | None = None
    source: dict[str, Any] | None = None
    message: str | None = None
    timings: dict[str, Any] | None = None
    steps: list[DeploymentStep] = field(default_factory=list)
    current_step: str | None = None
    failed_step: str | None = None
    duration_ms: int | None = None
    trigger: dict[str, Any] | None = None
    actor: dict[str, Any] | None = None
    source_detail: dict[str, Any] | None = None
    release: dict[str, Any] | None = None
    release_number: int | None = None
    rollback_of: dict[str, Any] | None = None
    attempt: int | None = None
    error: dict[str, Any] | None = None
    error_code: str | None = None
    error_message: str | None = None
    release_id: str | None = None
    served_probe_at: str | None = None
    started_at: str | None = None
    finished_at: str | None = None
    verify: dict[str, Any] | None = None
    verify_state: str | None = None
    verify_hostname: str | None = None
    verify_via: str | None = None
    verify_attempts: int | None = None
    verify_last_http_status: int | None = None
    verify_last_error_code: str | None = None
    created_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> Deployment:
        return _parse(cls, data, {"steps": _list_of(DeploymentStep)})


@dataclass(frozen=True)
class DeploymentPage(CursorPage[Deployment]):
    @property
    def deployments(self) -> list[Deployment]:
        return self.items


@dataclass(frozen=True)
class DeploymentLogLine(_Model):
    line: int | None = None
    at: str | None = None
    stream: str | None = None
    service: str | None = None
    text: str | None = None
    phase: str | None = None
    stage: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> DeploymentLogLine:
        return _parse(cls, data)


AppLogLine = DeploymentLogLine


@dataclass(frozen=True)
class DeploymentLogs(_Model):
    deployment_id: str | None = None
    lines: list[DeploymentLogLine] = field(default_factory=list)
    next_line: int | None = None
    oldest_line: int | None = None
    newest_line: int | None = None
    max_line: int | None = None
    reset: bool | None = None
    truncated: bool | None = None
    done: bool | None = None
    retention_hours: float | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> DeploymentLogs:
        return _parse(cls, data, {"lines": _list_of(DeploymentLogLine)})


@dataclass(frozen=True)
class AppLogs(_Model):
    app_id: str | None = None
    lines: list[DeploymentLogLine] = field(default_factory=list)
    next_line: int | None = None
    oldest_line: int | None = None
    newest_line: int | None = None
    max_line: int | None = None
    reset: bool | None = None
    truncated: bool | None = None
    done: bool | None = None
    retention_hours: float | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AppLogs:
        return _parse(cls, data, {"lines": _list_of(DeploymentLogLine)})


@dataclass(frozen=True)
class BuildLogs(_Model):
    """One page of a deployment's build log lines, numbered from the start of the build."""

    deployment_id: str | None = None
    build_id: str | None = None
    stream: str | None = None
    lines: list[DeploymentLogLine] = field(default_factory=list)
    truncated: bool | None = None
    next_after_line: int | None = None
    total_bytes: int | None = None
    complete: bool | None = None
    retention_hours: float | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> BuildLogs:
        return _parse(cls, data, {"lines": _list_of(DeploymentLogLine)})


@dataclass(frozen=True)
class CancelDeploymentResult(_Model):
    deployment_id: str | None = None
    status: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> CancelDeploymentResult:
        return _parse(cls, data)


# ── Usage, capacity and spend cap ─────────────────────────────────────────


@dataclass(frozen=True)
class UsageResource(_Model):
    hours: float | None = None
    rate: float | None = None
    amount_usd: float | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> UsageResource:
        return _parse(cls, data)


@dataclass(frozen=True)
class OverageByResource(_Model):
    vcpu: UsageResource | None = None
    ram: UsageResource | None = None
    disk: UsageResource | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> OverageByResource:
        return _parse(
            cls,
            data,
            {
                "vcpu": _model_of(UsageResource),
                "ram": _model_of(UsageResource),
                "disk": _model_of(UsageResource),
            },
        )


@dataclass(frozen=True)
class SpendCap(_Model):
    usage_based_scaling_enabled: bool | None = None
    spend_cap_usd: float | None = None
    usage_used_usd: float | None = None
    used_pct: float | None = None
    state: str | None = None
    alerts_pct: list[float] = field(default_factory=list)
    alerts_fired_pct: list[float] = field(default_factory=list)
    carry_forward_usd: float | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> SpendCap:
        return _parse(cls, data)


@dataclass(frozen=True)
class QuickTunnel(_Model):
    """An app's temporary Cloudflare Quick Tunnel."""

    id: str | None = None
    app_id: str | None = None
    state: str | None = None
    port: int | None = None
    app_port_id: str | None = None
    url: str | None = None
    started_at: str | None = None
    expires_at: str | None = None
    stopped_at: str | None = None
    last_error: str | None = None
    created_at: str | None = None
    updated_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> QuickTunnel:
        return _parse(cls, data)


@dataclass(frozen=True)
class QuickTunnelPort(_Model):
    """A port option for an app's Quick Tunnel."""

    id: str | None = None
    port: int | None = None
    protocol: str | None = None
    is_primary: bool | None = None
    name: str | None = None
    service: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> QuickTunnelPort:
        return _parse(cls, data)


@dataclass(frozen=True)
class QuickTunnelResult(_Model):
    """The current Quick Tunnel, its port options, and whether it was already active."""

    quick_tunnel: QuickTunnel | None = None
    ports: list[QuickTunnelPort] = field(default_factory=list)
    already_active: bool | None = None
    stopped: bool | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> QuickTunnelResult:
        return _parse(
            cls,
            data,
            {
                "quick_tunnel": _model_of(QuickTunnel),
                "ports": _list_of(QuickTunnelPort),
            },
        )


@dataclass(frozen=True)
class RestoreRun(_Model):
    """A backup restore run of an app."""

    id: str | None = None
    app_id: str | None = None
    app_name: str | None = None
    backup_id: str | None = None
    safety_backup_id: str | None = None
    target_kind: str | None = None
    volume_id: str | None = None
    db_service: str | None = None
    db_engine: str | None = None
    status: str | None = None
    current_step: str | None = None
    error: str | None = None
    error_code: str | None = None
    log_ref: str | None = None
    started_at: str | None = None
    finished_at: str | None = None
    created_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> RestoreRun:
        return _parse(cls, data)


@dataclass(frozen=True)
class AppUsage(_Model):
    period: str | None = None
    month: str | None = None
    hours_so_far: float | None = None
    sold: dict[str, Any] | None = None
    base: dict[str, Any] | None = None
    included: dict[str, Any] | None = None
    real_usage: dict[str, Any] | None = None
    rates_version: str | None = None
    ceilings: dict[str, Any] | None = None
    overage_by_resource: OverageByResource | None = None
    subtotal_overage_usd: float | None = None
    base_usd: float | None = None
    estimated_total_usd: float | None = None
    cap: SpendCap | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AppUsage:
        return _parse(
            cls,
            data,
            {
                "overage_by_resource": _model_of(OverageByResource),
                "cap": _model_of(SpendCap),
            },
        )


@dataclass(frozen=True)
class CubeCapacity(_Model):
    current: dict[str, Any] | None = None
    included: dict[str, Any] | None = None
    auto_scaled: dict[str, Any] | None = None
    auto_scale: dict[str, Any] | None = None
    usage: dict[str, Any] | None = None
    limits: dict[str, Any] | None = None
    estimate: dict[str, Any] | None = None
    history_href: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> CubeCapacity:
        return _parse(cls, data)


@dataclass(frozen=True)
class CubeCapacityChange(_Model):
    id: str | None = None
    at: str | None = None
    resource: str | None = None
    from_value: int | None = None
    to: int | None = None
    reason: str | None = None
    status: str | None = None
    scheduled_for: str | None = None
    effective_at: str | None = None
    restart_required: bool | None = None
    downtime_estimate_seconds: int | None = None
    error_code: str | None = None

    _field_aliases: ClassVar[dict[str, str]] = {"from_value": "from"}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> CubeCapacityChange:
        return _parse(cls, data)


@dataclass(frozen=True)
class CubeCapacityHistoryPage(CursorPage[CubeCapacityChange]):
    @property
    def changes(self) -> list[CubeCapacityChange]:
        return self.items


# ── Projects and templates ─────────────────────────────────────────────────


@dataclass(frozen=True)
class ProjectCounts(_Model):
    apps: int | None = None
    databases: int | None = None
    compose: int | None = None
    services: int | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> ProjectCounts:
        return _parse(cls, data)


@dataclass(frozen=True)
class Project(_Model):
    id: str | None = None
    name: str | None = None
    slug: str | None = None
    description: str | None = None
    is_default: bool | None = None
    counts: ProjectCounts | None = None
    created_at: str | None = None
    updated_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> Project:
        return _parse(cls, data, {"counts": _model_of(ProjectCounts)})


@dataclass(frozen=True)
class ProjectPage(CursorPage[Project]):
    @property
    def projects(self) -> list[Project]:
        return self.items


@dataclass(frozen=True)
class TemplateInput(_Model):
    """One declared input of a stack template. ``generated`` inputs are made by Krova."""

    key: str | None = None
    label: str | None = None
    default: Any = None
    required: bool | None = None
    secret: bool | None = None
    generated: bool | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> TemplateInput:
        return _parse(cls, data)


@dataclass(frozen=True)
class Template(_Model):
    """A stack template summary or detail (``detail`` is set on the detail route)."""

    slug: str | None = None
    name: str | None = None
    version: int | None = None
    category: str | None = None
    summary: str | None = None
    description: str | None = None
    icon: str | None = None
    license: str | None = None
    links: list[Any] | None = None
    screenshots: list[Any] | None = None
    source: dict[str, Any] | None = None
    tags: list[str] = field(default_factory=list)
    requires: dict[str, Any] | None = None
    heavy: bool | None = None
    cube: dict[str, Any] | None = None
    shortfall: dict[str, Any] | None = None
    kind: str | None = None
    stack: dict[str, Any] | None = None
    service_count: int | None = None
    services: list[dict[str, Any]] = field(default_factory=list)
    inputs: list[TemplateInput] = field(default_factory=list)
    fits_current_cube: bool | None = None
    ready_for_cube: dict[str, Any] | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> Template:
        return _parse(cls, data, {"inputs": _list_of(TemplateInput)})


TemplateSummary = Template
TemplateDetail = Template


@dataclass(frozen=True)
class TemplateDeployResult(_Model):
    template_run_id: str | None = None
    project_id: str | None = None
    state: str | None = None
    links: dict[str, Any] | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> TemplateDeployResult:
        return _parse(cls, data)


@dataclass(frozen=True)
class TemplateRunService(_Model):
    service_key: str | None = None
    kind: str | None = None
    name: str | None = None
    app_id: str | None = None
    status: str | None = None
    attempts: int | None = None
    error_code: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> TemplateRunService:
        return _parse(cls, data)


@dataclass(frozen=True)
class TemplateRun(_Model):
    id: str | None = None
    project_id: str | None = None
    template_slug: str | None = None
    template_version: str | None = None
    state: str | None = None
    attempt: int | None = None
    inputs: list[str] = field(default_factory=list)
    services: list[TemplateRunService] = field(default_factory=list)
    error: dict[str, Any] | None = None
    created_by: str | None = None
    started_at: str | None = None
    finished_at: str | None = None
    created_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> TemplateRun:
        return _parse(cls, data, {"services": _list_of(TemplateRunService)})


@dataclass(frozen=True)
class TemplateRunRetry(_Model):
    template_run_id: str | None = None
    state: str | None = None
    attempt: int | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> TemplateRunRetry:
        return _parse(cls, data)


@dataclass(frozen=True)
class TemplateRunCancel(_Model):
    template_run_id: str | None = None
    state: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> TemplateRunCancel:
        return _parse(cls, data)


# ── Schedules ──────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Schedule(_Model):
    id: str | None = None
    app_id: str | None = None
    name: str | None = None
    command: str | None = None
    cron: str | None = None
    timezone: str | None = None
    enabled: bool | None = None
    shell: str | None = None
    timeout_seconds: int | None = None
    next_run_at: str | None = None
    last_run_at: str | None = None
    last_status: str | None = None
    created_at: str | None = None
    updated_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> Schedule:
        return _parse(cls, data)


@dataclass(frozen=True)
class ScheduleRun(_Model):
    id: str | None = None
    status: str | None = None
    started_at: str | None = None
    finished_at: str | None = None
    exit_code: int | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> ScheduleRun:
        return _parse(cls, data)


@dataclass(frozen=True)
class ScheduleRunQueued(_Model):
    run_id: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> ScheduleRunQueued:
        return _parse(cls, data)


# ── App backups, destinations and policies ────────────────────────────────


@dataclass(frozen=True)
class AppBackup(_Model):
    id: str | None = None
    app_id: str | None = None
    app_name: str | None = None
    status: str | None = None
    target_kind: str | None = None
    policy_id: str | None = None
    destination_id: str | None = None
    size_bytes: int | None = None
    created_at: str | None = None
    started_at: str | None = None
    finished_at: str | None = None
    expires_at: str | None = None
    error: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AppBackup:
        return _parse(cls, data)


@dataclass(frozen=True)
class BackupQueued(_Model):
    id: str | None = None
    backup_id: str | None = None
    status: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> BackupQueued:
        return _parse(cls, data)


@dataclass(frozen=True)
class AppBackupDownload(_Model):
    """A short-lived download URL for a succeeded app backup."""

    url: str | None = None
    expires_at: str | None = None
    filename: str | None = None
    size_bytes: int | None = None
    destination_kind: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AppBackupDownload:
        return _parse(cls, data)


@dataclass(frozen=True)
class BackupLogLine(_Model):
    sequence: int | None = None
    level: str | None = None
    message: str | None = None
    created_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> BackupLogLine:
        return _parse(cls, data)


@dataclass(frozen=True)
class AppBackupLog(_Model):
    """Run log lines for an app backup job."""

    backup_id: str | None = None
    lines: list[BackupLogLine] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AppBackupLog:
        return _parse(cls, data, {"lines": _list_of(BackupLogLine)})


@dataclass(frozen=True)
class BackupRestoreResult(_Model):
    restore_id: str | None = None
    status: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> BackupRestoreResult:
        return _parse(cls, data)


@dataclass(frozen=True)
class BackupDestination(_Model):
    id: str | None = None
    name: str | None = None
    provider: str | None = None
    bucket: str | None = None
    region: str | None = None
    endpoint: str | None = None
    path_prefix: str | None = None
    encryption: str | None = None
    status: str | None = None
    last_checked_at: str | None = None
    created_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> BackupDestination:
        return _parse(cls, data)


@dataclass(frozen=True)
class BackupDestinationTestResult(_Model):
    ok: bool | None = None
    status: str | None = None
    last_checked_at: str | None = None
    error: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> BackupDestinationTestResult:
        return _parse(cls, data)


@dataclass(frozen=True)
class BackupPolicy(_Model):
    id: str | None = None
    app_id: str | None = None
    destination_id: str | None = None
    target_kind: str | None = None
    target_volume_id: str | None = None
    db_service: str | None = None
    db_engine: str | None = None
    cron: str | None = None
    timezone: str | None = None
    keep_latest_count: int | None = None
    keep_daily: int | None = None
    keep_weekly: int | None = None
    keep_monthly: int | None = None
    enabled: bool | None = None
    next_run_at: str | None = None
    last_run_at: str | None = None
    created_at: str | None = None
    updated_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> BackupPolicy:
        return _parse(cls, data)


# ── Previews ───────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class AppPreviewLink(_Model):
    id: str | None = None
    state: str | None = None
    expires_at: str | None = None
    updated_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AppPreviewLink:
        return _parse(cls, data)


@dataclass(frozen=True)
class AppPreview(_Model):
    id: str | None = None
    base_app_id: str | None = None
    ref: str | None = None
    ref_type: str | None = None
    status: str | None = None
    hostname: str | None = None
    link: AppPreviewLink | None = None
    expires_at: str | None = None
    created_at: str | None = None
    ready_at: str | None = None
    commit_sha: str | None = None
    pull_request_number: int | None = None
    pull_request_url: str | None = None
    title: str | None = None
    deployment: dict[str, Any] | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AppPreview:
        return _parse(cls, data, {"link": _model_of(AppPreviewLink)})


@dataclass(frozen=True)
class AppPreviewCreated(_Model):
    """A new preview and its private link, shown once (kept out of ``repr``)."""

    preview: AppPreview | None = None
    link: str | None = field(default=None, repr=False)
    link_shown_once: bool | None = None
    updated: bool | None = None
    deployment_id: str | None = None
    env_keys: list[EnvKey] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AppPreviewCreated:
        return _parse(
            cls,
            data,
            {"preview": _model_of(AppPreview), "env_keys": _list_of(EnvKey)},
        )


@dataclass(frozen=True)
class PreviewLinkResult(_Model):
    """A rotated or revoked preview link. A new link is a credential and is kept out of ``repr``."""

    link: str | None = field(default=None, repr=False)
    hostname: str | None = None
    revoking: bool | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> PreviewLinkResult:
        return _parse(cls, data)


# ── Databases ──────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class DatabaseCredentials(_Model):
    """Database credentials. The password and connection URLs are kept out of ``repr``."""

    engine: str | None = None
    engine_version: str | None = None
    credential_version: int | None = None
    password: str | None = field(default=None, repr=False)
    url: str | None = field(default=None, repr=False)
    connection_string: str | None = field(default=None, repr=False)
    internal: dict[str, Any] | None = None
    external: dict[str, Any] | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> DatabaseCredentials:
        return _parse(cls, data)


@dataclass(frozen=True)
class DatabasePasswordRotated(_Model):
    job_id: str | None = None
    credential_version: int | None = None
    linked_apps_updated: int | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> DatabasePasswordRotated:
        return _parse(cls, data)


@dataclass(frozen=True)
class DatabaseExternalAccess(_Model):
    enabled: bool | None = None
    allowlist: list[str] = field(default_factory=list)
    external: dict[str, Any] | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> DatabaseExternalAccess:
        return _parse(cls, data)


@dataclass(frozen=True)
class DatabaseLink(_Model):
    id: str | None = None
    database_app_id: str | None = None
    target_app_id: str | None = None
    target_app_name: str | None = None
    env_key: str | None = None
    credential_version: int | None = None
    created_at: str | None = None
    updated_at: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> DatabaseLink:
        return _parse(cls, data)


@dataclass(frozen=True)
class DatabaseLinkCreated(_Model):
    link: DatabaseLink | None = None
    applies_on: str | None = None
    redeploy_job_id: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> DatabaseLinkCreated:
        return _parse(cls, data, {"link": _model_of(DatabaseLink)})


# ── Terminal / files access token ─────────────────────────────────────────


@dataclass(frozen=True)
class AccessToken(_Model):
    """A short-lived app gateway token. The token is a credential and is kept out of ``repr``."""

    token: str | None = field(default=None, repr=False)
    url: str | None = None
    expires_at: str | None = None
    jti: str | None = None
    session_id: str | None = None
    container: dict[str, Any] | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> AccessToken:
        return _parse(cls, data)
