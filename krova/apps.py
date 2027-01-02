"""Apps on the app platform: create, inspect, update and run them, with their env, domains,
backups, previews, schedules and database helpers."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from ._app_platform import (
    call,
    clean_params,
    cursor_page,
    env_write_body,
    space_path,
    walk_cursor,
)
from ._generated.types import UNSET, Unset
from ._http import Transport, body_dict
from .app_models import (
    AccessToken,
    App,
    AppBackup,
    AppDomain,
    AppLogs,
    AppMount,
    AppPage,
    AppPort,
    AppPowerResult,
    AppPreview,
    AppPreviewCreated,
    AppUsage,
    BackupPolicy,
    BackupQueued,
    BackupRestoreResult,
    BuildCachePurgeResult,
    BuildEstimate,
    DatabaseCredentials,
    DatabaseExternalAccess,
    DatabaseLink,
    DatabaseLinkCreated,
    DatabasePasswordRotated,
    Deleted,
    DeploymentPage,
    DeployResult,
    DomainVerifyResult,
    EnvExport,
    EnvResponse,
    EnvUpdateResult,
    QuickTunnelResult,
    RestoreRun,
)
from .deployments import Deployments
from .previews import Previews
from .schedules import Schedules

# The most items the API returns per page for the app list.
_MAX_PAGE_SIZE = 100


def _env_keys_body(env_keys: Sequence[Any] | Mapping[str, Any]) -> list[dict[str, Any]]:
    """Normalize env-key entries to the API's ``[{key, secret?}]`` list."""
    entries: list[dict[str, Any]] = []
    if isinstance(env_keys, Mapping):
        for key, secret in env_keys.items():
            entries.append({"key": key, "secret": bool(secret)})
        return entries
    for entry in env_keys:
        if isinstance(entry, str):
            entries.append({"key": entry})
        elif isinstance(entry, Mapping):
            item = {key: value for key, value in entry.items() if value is not None}
            entries.append(item)
        elif isinstance(entry, tuple | list) and len(entry) == 2:
            entries.append({"key": entry[0], "secret": bool(entry[1])})
        else:
            entries.append({"key": entry})
    return entries


def _restore_confirm(confirm: bool | str) -> bool | str:
    if confirm is True or confirm == "restore":
        return "restore"
    return confirm


def _dict_or_unset(value: Any) -> Any:
    if isinstance(value, Unset):
        return UNSET
    if value is None:
        return None
    return dict(value)


def _compose_or_unset(value: Any) -> Any:
    if isinstance(value, Unset):
        return UNSET
    if value is None or isinstance(value, str):
        return value
    return dict(value)


def _list_or_unset(value: Any) -> Any:
    if isinstance(value, Unset):
        return UNSET
    if value is None:
        return None
    return list(value)


class Apps:
    """``client.apps``: the apps, compose stacks and databases on the workspace Cube."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def _path(self, *parts: object) -> str:
        return space_path(self._space_id, "apps", *parts)

    # ── Crud ──────────────────────────────────────────────────────────────

    def list_page(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        kind: str | None = None,
        status: str | None = None,
        project_id: str | None = None,
        name: str | None = None,
    ) -> AppPage:
        """Fetch one page of apps, newest first, with its cursor for the next page."""
        params = clean_params(
            limit=limit,
            cursor=cursor,
            kind=kind,
            status=status,
            projectId=project_id,
            name=name,
        )
        data = call(self._transport, "GET", self._path(), params=params)
        return cursor_page(data, App.from_dict, AppPage)

    def list(
        self,
        *,
        kind: str | None = None,
        status: str | None = None,
        project_id: str | None = None,
        name: str | None = None,
    ) -> list[App]:
        """List every matching app, reading each cursor page."""
        return walk_cursor(
            lambda cursor, limit: self.list_page(
                limit=limit,
                cursor=cursor,
                kind=kind,
                status=status,
                project_id=project_id,
                name=name,
            ),
            limit=_MAX_PAGE_SIZE,
        )

    def create(
        self,
        *,
        name: str,
        kind: str | None = None,
        source: Mapping[str, Any] | None = None,
        project_id: str | None = None,
        engine: str | None = None,
        engine_version: str | None = None,
        port: int | None = None,
        limits: Mapping[str, Any] | None = None,
        health_check: Mapping[str, Any] | None = None,
        restart_policy: str | None = None,
        labels: Mapping[str, str] | None = None,
        env_keys: Sequence[Any] | Mapping[str, Any] | None = None,
        compose: str | Mapping[str, Any] | None = None,
        auto_deploy: bool | None = None,
        trigger_tags: Sequence[str] | None = None,
        idempotency_key: str | None = None,
    ) -> App:
        """Create a draft app, compose stack or database. It starts stopped until deployed."""
        body = body_dict(
            name=name,
            kind=UNSET if kind is None else kind,
            source=UNSET if source is None else dict(source),
            project_id=UNSET if project_id is None else project_id,
            engine=UNSET if engine is None else engine,
            engine_version=UNSET if engine_version is None else engine_version,
            port=UNSET if port is None else port,
            limits=UNSET if limits is None else dict(limits),
            health_check=UNSET if health_check is None else dict(health_check),
            restart_policy=UNSET if restart_policy is None else restart_policy,
            labels=UNSET if labels is None else dict(labels),
            env_keys=UNSET if env_keys is None else _env_keys_body(env_keys),
            compose=(
                UNSET
                if compose is None
                else (compose if isinstance(compose, str) else dict(compose))
            ),
            auto_deploy=UNSET if auto_deploy is None else auto_deploy,
            trigger_tags=_list_or_unset(UNSET if trigger_tags is None else trigger_tags),
        )
        data = call(
            self._transport,
            "POST",
            self._path(),
            body=body,
            idempotency_key=idempotency_key,
        )
        return App.from_dict(data)

    def get(self, app_id: str) -> App:
        """Get one app with its full spec."""
        data = call(self._transport, "GET", self._path(app_id))
        return App.from_dict(data)

    def update(
        self,
        app_id: str,
        *,
        revision: int,
        name: str | None | Any = UNSET,
        source: Mapping[str, Any] | None | Any = UNSET,
        port: int | None | Any = UNSET,
        limits: Mapping[str, Any] | None | Any = UNSET,
        health_check: Mapping[str, Any] | None | Any = UNSET,
        restart_policy: str | None | Any = UNSET,
        command: str | None | Any = UNSET,
        args: Sequence[str] | None | Any = UNSET,
        pids_limit: int | None | Any = UNSET,
        stop_grace_seconds: int | None | Any = UNSET,
        log_max_size_mb: int | None | Any = UNSET,
        log_max_files: int | None | Any = UNSET,
        labels: Mapping[str, str] | None | Any = UNSET,
        auto_deploy: bool | None | Any = UNSET,
        trigger_tags: Sequence[str] | None | Any = UNSET,
        preview: Mapping[str, Any] | None | Any = UNSET,
        project_id: str | None | Any = UNSET,
        build: Mapping[str, Any] | None | Any = UNSET,
        build_secrets: Mapping[str, str] | None | Any = UNSET,
        compose: str | Mapping[str, Any] | None | Any = UNSET,
        git_token: str | None | Any = UNSET,
        idempotency_key: str | None = None,
    ) -> App:
        """Update spec fields. ``revision`` is required and must match the current revision."""
        body = body_dict(
            revision=revision,
            name=name,
            source=_dict_or_unset(source),
            port=port,
            limits=_dict_or_unset(limits),
            health_check=_dict_or_unset(health_check),
            restart_policy=restart_policy,
            command=command,
            args=_list_or_unset(args),
            pids_limit=pids_limit,
            stop_grace_seconds=stop_grace_seconds,
            log_max_size_mb=log_max_size_mb,
            log_max_files=log_max_files,
            labels=_dict_or_unset(labels),
            auto_deploy=auto_deploy,
            trigger_tags=_list_or_unset(trigger_tags),
            preview=_dict_or_unset(preview),
            project_id=project_id,
            build=_dict_or_unset(build),
            build_secrets=_dict_or_unset(build_secrets),
            compose=_compose_or_unset(compose),
            git_token=git_token,
        )
        data = call(
            self._transport,
            "PATCH",
            self._path(app_id),
            body=body,
            idempotency_key=idempotency_key,
        )
        return App.from_dict(data)

    def delete(
        self,
        app_id: str,
        *,
        confirm: str,
        force: bool = False,
        idempotency_key: str | None = None,
    ) -> Deleted:
        """Delete an app. ``confirm`` must be the app's name; ``force`` stops it first."""
        params = clean_params(force=True) if force else None
        data = call(
            self._transport,
            "DELETE",
            self._path(app_id),
            params=params,
            body={"confirm": confirm},
            idempotency_key=idempotency_key,
        )
        return Deleted.from_dict(data)

    # ── Power and deployment ──────────────────────────────────────────────

    def start(self, app_id: str, *, idempotency_key: str | None = None) -> AppPowerResult:
        """Start the app's containers."""
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "start"),
            idempotency_key=idempotency_key,
        )
        return AppPowerResult.from_dict(data)

    def stop(
        self,
        app_id: str,
        *,
        confirm: bool = False,
        idempotency_key: str | None = None,
    ) -> AppPowerResult:
        """Stop the app's containers. Send ``confirm=True`` to confirm the outage."""
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "stop"),
            body={"confirm": confirm},
            idempotency_key=idempotency_key,
        )
        return AppPowerResult.from_dict(data)

    def restart(self, app_id: str, *, idempotency_key: str | None = None) -> AppPowerResult:
        """Restart the app's containers."""
        data = call(
            self._transport, "POST", self._path(app_id, "restart"), idempotency_key=idempotency_key
        )
        return AppPowerResult.from_dict(data)

    def rollback(
        self,
        app_id: str,
        *,
        deployment_id: str,
        confirm: bool = False,
        idempotency_key: str | None = None,
    ) -> DeployResult:
        """Redeploy a prior succeeded deployment as a new deployment."""
        body = {"deploymentId": deployment_id, "confirm": confirm}
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "rollback"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return DeployResult.from_dict(data)

    def deploy(
        self,
        app_id: str,
        *,
        source: Mapping[str, Any] | None = None,
        message: str | None = None,
        idempotency_key: str | None = None,
    ) -> DeployResult:
        """Deploy or redeploy the app: POST /apps/{app}/deployments."""
        return Deployments(self._transport, self._space_id).deploy(
            app_id, source=source, message=message, idempotency_key=idempotency_key
        )

    def list_deployments(
        self, app_id: str, *, limit: int | None = None, cursor: str | None = None
    ) -> DeploymentPage:
        return Deployments(self._transport, self._space_id).list_for_app_page(
            app_id, limit=limit, cursor=cursor
        )

    # ── Env ───────────────────────────────────────────────────────────────

    def env(self, app_id: str) -> EnvResponse:
        """List an app's env key names (never values)."""
        data = call(self._transport, "GET", self._path(app_id, "env"))
        return EnvResponse.from_dict(data)

    get_env = env

    def export_env(self, app_id: str, *, format: str | None = None) -> EnvExport:
        """Export variable names and flags as an empty-value template (dotenv or json)."""
        params = clean_params(format=format)
        data = call(self._transport, "GET", self._path(app_id, "env", "export"), params=params)
        return EnvExport.from_dict(data)

    def set_env(
        self,
        app_id: str,
        *,
        set: Mapping[str, str] | None = None,
        unset: Sequence[str] | None = None,
        secret: bool | None = None,
        secret_flags: Mapping[str, bool] | None = None,
        scope: str | None = None,
        scope_flags: Mapping[str, str] | None = None,
        idempotency_key: str | None = None,
    ) -> EnvUpdateResult:
        """Merge env changes: set/unset keys and edit secret/scope flags; values are never returned.

        ``secret=True`` marks every key in ``set`` secret; ``scope`` (``runtime``, ``build`` or
        ``both``) sets the scope for every key in ``set`` unless ``scope_flags`` overrides it per
        key. ``secret_flags`` and ``scope_flags`` edit existing keys without sending a value.
        """
        body = env_write_body(
            set=set,
            unset=unset,
            secret=secret,
            secret_flags=secret_flags,
            scope=scope,
            scope_flags=scope_flags,
        )
        data = call(
            self._transport,
            "PUT",
            self._path(app_id, "env"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return EnvUpdateResult.from_dict(data)

    update_env = set_env

    def unset_env(
        self, app_id: str, *keys: str, idempotency_key: str | None = None
    ) -> EnvUpdateResult:
        """Remove one or more env keys."""
        return self.set_env(app_id, unset=list(keys), idempotency_key=idempotency_key)

    # ── Mounts, volumes and build ────────────────────────────────────────

    def list_mounts(self, app_id: str) -> list[AppMount]:
        """List an app's mounts: named volumes, data directories and inline files."""
        data = call(self._transport, "GET", self._path(app_id, "mounts"))
        return [
            AppMount.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, Mapping)
        ]

    get_mounts = list_mounts

    def add_mount(
        self,
        app_id: str,
        *,
        kind: str,
        mount_path: str,
        name: str | None = None,
        path: str | None = None,
        host_path: str | None = None,
        content: str | None = None,
        read_only: bool | None = None,
        size_limit_mb: int | None = None,
        revision: int | None = None,
        idempotency_key: str | None = None,
    ) -> AppMount:
        """Add a mount (``volume``, ``bind`` directory or ``file``); it applies on the next deploy.

        A volume takes ``name``; a directory takes ``path`` (or ``host_path``) under the app's
        data area; a file takes ``path`` (or ``name``) and ``content``.
        """
        body = body_dict(
            kind=kind,
            mount_path=mount_path,
            name=UNSET if name is None else name,
            path=UNSET if path is None else path,
            host_path=UNSET if host_path is None else host_path,
            content=UNSET if content is None else content,
            read_only=UNSET if read_only is None else read_only,
            size_limit_mb=UNSET if size_limit_mb is None else size_limit_mb,
            revision=UNSET if revision is None else revision,
        )
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "mounts"),
            body=body,
            idempotency_key=idempotency_key,
        )
        raw = data.get("mount") if isinstance(data, Mapping) else None
        return AppMount.from_dict(raw if isinstance(raw, Mapping) else data)

    def update_mount(
        self,
        app_id: str,
        mount_id: str,
        *,
        kind: str | None | Any = UNSET,
        mount_path: str | None | Any = UNSET,
        name: str | None | Any = UNSET,
        path: str | None | Any = UNSET,
        host_path: str | None | Any = UNSET,
        content: str | None | Any = UNSET,
        read_only: bool | None | Any = UNSET,
        size_limit_mb: int | None | Any = UNSET,
        revision: int | None | Any = UNSET,
        idempotency_key: str | None = None,
    ) -> AppMount:
        """Update a mount; omitted fields keep their value and ``kind`` is immutable."""
        body = body_dict(
            kind=kind,
            mount_path=mount_path,
            name=name,
            path=path,
            host_path=host_path,
            content=content,
            read_only=read_only,
            size_limit_mb=size_limit_mb,
            revision=revision,
        )
        data = call(
            self._transport,
            "PATCH",
            self._path(app_id, "mounts", mount_id),
            body=body,
            idempotency_key=idempotency_key,
        )
        raw = data.get("mount") if isinstance(data, Mapping) else None
        return AppMount.from_dict(raw if isinstance(raw, Mapping) else data)

    def delete_mount(
        self,
        app_id: str,
        mount_id: str,
        *,
        confirm: bool = False,
        revision: int | None = None,
        idempotency_key: str | None = None,
    ) -> Deleted:
        """Remove a mount and its data. Send ``confirm=True`` to confirm the deletion."""
        body = body_dict(
            confirm=confirm,
            revision=UNSET if revision is None else revision,
        )
        data = call(
            self._transport,
            "DELETE",
            self._path(app_id, "mounts", mount_id),
            body=body,
            idempotency_key=idempotency_key,
        )
        return Deleted.from_dict(data)

    remove_mount = delete_mount

    def list_volumes(self, app_id: str) -> list[AppMount]:
        """List the app's named volumes with their backup-policy pointers."""
        data = call(self._transport, "GET", self._path(app_id, "volumes"))
        return [
            AppMount.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, Mapping)
        ]

    def build_estimate(self, app_id: str) -> BuildEstimate:
        """Build memory estimate for the app's repository and the workspace build-cap state."""
        data = call(self._transport, "GET", self._path(app_id, "build-estimate"))
        return BuildEstimate.from_dict(data)

    def purge_build_cache(
        self, app_id: str, *, idempotency_key: str | None = None
    ) -> BuildCachePurgeResult:
        """Clean the app's saved build cache on every app-platform host."""
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "build-cache", "purge"),
            idempotency_key=idempotency_key,
        )
        return BuildCachePurgeResult.from_dict(data)

    # ── Logs, ports, restores and quick tunnel ───────────────────────────

    def logs(
        self,
        app_id: str,
        *,
        tail: int | None = None,
        after_line: int | None = None,
        before_line: int | None = None,
        max_chars: int | None = None,
        since: str | None = None,
        until: str | None = None,
        service: str | None = None,
    ) -> AppLogs:
        """Read one page of the app's runtime logs as structured lines.

        Poll with ``after_line=page.next_line``. ``before_line`` loads older lines and is
        mutually exclusive with ``after_line``; ``tail`` is the number of recent lines
        (default 200, max 500); ``max_chars`` caps the page's total line text (default and
        max 100000). ``since`` is ``15m``, ``1h``, ``6h``, ``24h`` or an ISO 8601 time, and
        ``until`` is an ISO 8601 time. ``service`` picks one Compose service.
        """
        params = clean_params(
            tail=tail,
            afterLine=after_line,
            beforeLine=before_line,
            maxChars=max_chars,
            since=since,
            until=until,
            service=service,
        )
        data = call(self._transport, "GET", self._path(app_id, "logs"), params=params)
        return AppLogs.from_dict(data)

    get_logs = logs

    def ports(self, app_id: str) -> list[AppPort]:
        """List the app's exposed ports, primary first."""
        data = call(self._transport, "GET", self._path(app_id, "ports"))
        return [
            AppPort.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, Mapping)
        ]

    def list_restores(self, app_id: str) -> list[RestoreRun]:
        """List an app's backup restore runs, newest first."""
        data = call(self._transport, "GET", self._path(app_id, "restores"))
        return [
            RestoreRun.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, Mapping)
        ]

    def get_restore(self, app_id: str, restore_id: str) -> RestoreRun:
        """Get one backup restore run."""
        data = call(self._transport, "GET", self._path(app_id, "restores", restore_id))
        raw = data.get("restore") if isinstance(data, Mapping) else None
        return RestoreRun.from_dict(raw if isinstance(raw, Mapping) else data)

    def get_quick_tunnel(self, app_id: str) -> QuickTunnelResult:
        """Read the app's current temporary public link and its port options."""
        data = call(self._transport, "GET", self._path(app_id, "quick-tunnel"))
        return QuickTunnelResult.from_dict(data)

    def start_quick_tunnel(
        self,
        app_id: str,
        *,
        ttl_seconds: int | None = None,
        port: int | None = None,
        app_port_id: str | None = None,
        idempotency_key: str | None = None,
    ) -> QuickTunnelResult:
        """Start a temporary public link on 2sc.dev for testing via the platform wildcard host."""
        body = body_dict(
            ttlSeconds=UNSET if ttl_seconds is None else ttl_seconds,
            port=UNSET if port is None else port,
            appPortId=UNSET if app_port_id is None else app_port_id,
        )
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "quick-tunnel"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return QuickTunnelResult.from_dict(data)

    def stop_quick_tunnel(
        self, app_id: str, *, idempotency_key: str | None = None
    ) -> QuickTunnelResult:
        """Stop the app's temporary public link."""
        data = call(
            self._transport,
            "DELETE",
            self._path(app_id, "quick-tunnel"),
            idempotency_key=idempotency_key,
        )
        return QuickTunnelResult.from_dict(data)

    def restart_quick_tunnel(
        self,
        app_id: str,
        *,
        ttl_seconds: int | None = None,
        port: int | None = None,
        app_port_id: str | None = None,
        idempotency_key: str | None = None,
    ) -> QuickTunnelResult:
        """Replace the app's temporary public link with a new one and URL."""
        body = body_dict(
            ttlSeconds=UNSET if ttl_seconds is None else ttl_seconds,
            port=UNSET if port is None else port,
            appPortId=UNSET if app_port_id is None else app_port_id,
        )
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "quick-tunnel", "restart"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return QuickTunnelResult.from_dict(data)

    # ── Domains ───────────────────────────────────────────────────────────

    def list_domains(self, app_id: str) -> list[AppDomain]:
        """List the hostnames attached to an app."""
        data = call(self._transport, "GET", self._path(app_id, "domains"))
        return [
            AppDomain.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, Mapping)
        ]

    def add_domain(
        self,
        app_id: str,
        *,
        hostname: str,
        port: int | None = None,
        app_port_id: str | None = None,
        idempotency_key: str | None = None,
    ) -> AppDomain:
        """Attach a custom hostname to an app, on ``port`` or ``app_port_id`` (default primary)."""
        body = body_dict(
            hostname=hostname,
            port=UNSET if port is None else port,
            appPortId=UNSET if app_port_id is None else app_port_id,
        )
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "domains"),
            body=body,
            idempotency_key=idempotency_key,
        )
        raw = data.get("domain") if isinstance(data, Mapping) else None
        return AppDomain.from_dict(raw if isinstance(raw, Mapping) else data)

    def remove_domain(
        self, app_id: str, domain_id: str, *, idempotency_key: str | None = None
    ) -> Deleted:
        """Detach a custom domain from an app."""
        data = call(
            self._transport,
            "DELETE",
            self._path(app_id, "domains", domain_id),
            idempotency_key=idempotency_key,
        )
        return Deleted.from_dict(data)

    def verify_domain(
        self, app_id: str, domain_id: str, *, idempotency_key: str | None = None
    ) -> DomainVerifyResult:
        """Re-check a custom domain's DNS and routing."""
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "domains", domain_id, "verify"),
            idempotency_key=idempotency_key,
        )
        return DomainVerifyResult.from_dict(data)

    # ── Usage ─────────────────────────────────────────────────────────────

    def usage(self, app_id: str, *, month: str | None = None) -> AppUsage:
        """Workspace usage for the app's Cube."""
        params = clean_params(month=month)
        data = call(self._transport, "GET", self._path(app_id, "usage"), params=params)
        return AppUsage.from_dict(data)

    # ── Backups ───────────────────────────────────────────────────────────

    def list_backups(self, app_id: str) -> list[AppBackup]:
        data = call(self._transport, "GET", self._path(app_id, "backups"))
        return [
            AppBackup.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, Mapping)
        ]

    def create_backup(
        self,
        app_id: str,
        *,
        destination_id: str | None = None,
        target_kind: str | None = None,
        target: Mapping[str, Any] | None = None,
        volume_id: str | None = None,
        db_service: str | None = None,
        db_engine: str | None = None,
        idempotency_key: str | None = None,
    ) -> BackupQueued:
        target_data: dict[str, Any] = dict(target) if target is not None else {}
        if volume_id is not None:
            target_data["volumeId"] = volume_id
        if db_service is not None:
            target_data["dbService"] = db_service
        if db_engine is not None:
            target_data["dbEngine"] = db_engine
        body = body_dict(
            destination_id=UNSET if destination_id is None else destination_id,
            target_kind=UNSET if target_kind is None else target_kind,
            target=target_data or UNSET,
        )
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "backups"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return BackupQueued.from_dict(data)

    def get_backup(self, app_id: str, backup_id: str) -> AppBackup:
        data = call(self._transport, "GET", self._path(app_id, "backups", backup_id))
        return AppBackup.from_dict(data)

    def delete_backup(
        self,
        app_id: str,
        backup_id: str,
        *,
        confirm: bool = False,
        idempotency_key: str | None = None,
    ) -> Deleted:
        data = call(
            self._transport,
            "DELETE",
            self._path(app_id, "backups", backup_id),
            body={"confirm": confirm},
            idempotency_key=idempotency_key,
        )
        return Deleted.from_dict(data)

    def restore_backup(
        self,
        app_id: str,
        backup_id: str,
        *,
        confirm: bool | str = False,
        idempotency_key: str | None = None,
    ) -> BackupRestoreResult:
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "backups", backup_id, "restore"),
            body={"confirm": _restore_confirm(confirm)},
            idempotency_key=idempotency_key,
        )
        return BackupRestoreResult.from_dict(data)

    # ── Backup policies ──────────────────────────────────────────────────

    def list_backup_policies(self, app_id: str) -> list[BackupPolicy]:
        data = call(self._transport, "GET", self._path(app_id, "backup-policies"))
        return [
            BackupPolicy.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, Mapping)
        ]

    def create_backup_policy(
        self,
        app_id: str,
        *,
        destination_id: str,
        target_kind: str,
        cron: str,
        timezone: str | None = None,
        volume_id: str | None = None,
        db_service: str | None = None,
        db_engine: str | None = None,
        keep_latest_count: int | None = None,
        keep_daily: int | None = None,
        keep_weekly: int | None = None,
        keep_monthly: int | None = None,
        enabled: bool | None = None,
        idempotency_key: str | None = None,
    ) -> BackupPolicy:
        body = body_dict(
            destination_id=destination_id,
            target_kind=target_kind,
            cron=cron,
            timezone=UNSET if timezone is None else timezone,
            volume_id=UNSET if volume_id is None else volume_id,
            db_service=UNSET if db_service is None else db_service,
            db_engine=UNSET if db_engine is None else db_engine,
            keep_latest_count=UNSET if keep_latest_count is None else keep_latest_count,
            keep_daily=UNSET if keep_daily is None else keep_daily,
            keep_weekly=UNSET if keep_weekly is None else keep_weekly,
            keep_monthly=UNSET if keep_monthly is None else keep_monthly,
            enabled=UNSET if enabled is None else enabled,
        )
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "backup-policies"),
            body=body,
            idempotency_key=idempotency_key,
        )
        raw = data.get("policy") if isinstance(data, Mapping) else None
        return BackupPolicy.from_dict(raw if isinstance(raw, Mapping) else data)

    def update_backup_policy(
        self,
        app_id: str,
        policy_id: str,
        *,
        cron: str | None | Any = UNSET,
        enabled: bool | None | Any = UNSET,
        keep_latest_count: int | None | Any = UNSET,
        keep_daily: int | None | Any = UNSET,
        keep_weekly: int | None | Any = UNSET,
        keep_monthly: int | None | Any = UNSET,
        idempotency_key: str | None = None,
    ) -> BackupPolicy:
        body = body_dict(
            cron=cron,
            enabled=enabled,
            keep_latest_count=keep_latest_count,
            keep_daily=keep_daily,
            keep_weekly=keep_weekly,
            keep_monthly=keep_monthly,
        )
        data = call(
            self._transport,
            "PATCH",
            self._path(app_id, "backup-policies", policy_id),
            body=body,
            idempotency_key=idempotency_key,
        )
        raw = data.get("policy") if isinstance(data, Mapping) else None
        return BackupPolicy.from_dict(raw if isinstance(raw, Mapping) else data)

    def delete_backup_policy(
        self, app_id: str, policy_id: str, *, idempotency_key: str | None = None
    ) -> Deleted:
        data = call(
            self._transport,
            "DELETE",
            self._path(app_id, "backup-policies", policy_id),
            idempotency_key=idempotency_key,
        )
        return Deleted.from_dict(data)

    def run_backup_policy(
        self, app_id: str, policy_id: str, *, idempotency_key: str | None = None
    ) -> BackupQueued:
        """Queue a backup from a backup policy now; its schedule is unchanged."""
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "backup-policies", policy_id, "run"),
            idempotency_key=idempotency_key,
        )
        return BackupQueued.from_dict(data)

    # ── Previews ──────────────────────────────────────────────────────────

    def list_previews(self, app_id: str) -> list[AppPreview]:
        return Previews(self._transport, self._space_id).list_app(app_id)

    def create_preview(
        self,
        app_id: str,
        *,
        ref: str,
        ref_type: str | None = None,
        port: int | None = None,
        ttl_seconds: int | None = None,
        deploy: bool | None = None,
        commit_sha: str | None = None,
        env: Mapping[str, Any] | None = None,
        idempotency_key: str | None = None,
    ) -> AppPreviewCreated:
        return Previews(self._transport, self._space_id).create_app(
            app_id,
            ref=ref,
            ref_type=ref_type,
            port=port,
            ttl_seconds=ttl_seconds,
            deploy=deploy,
            commit_sha=commit_sha,
            env=env,
            idempotency_key=idempotency_key,
        )

    def get_preview(self, preview_id: str) -> AppPreview:
        return Previews(self._transport, self._space_id).get_app(preview_id)

    def delete_preview(
        self, preview_id: str, *, confirm: bool = False, idempotency_key: str | None = None
    ) -> Deleted:
        return Previews(self._transport, self._space_id).delete_app(
            preview_id, confirm=confirm, idempotency_key=idempotency_key
        )

    # ── Schedules ─────────────────────────────────────────────────────────

    def list_schedules(self, app_id: str) -> Any:
        return Schedules(self._transport, self._space_id).list(app_id)

    def create_schedule(
        self,
        app_id: str,
        *,
        name: str,
        command: str,
        cron: str,
        timezone: str | None = None,
        enabled: bool | None = None,
        timeout_seconds: int | None = None,
        idempotency_key: str | None = None,
    ) -> Any:
        return Schedules(self._transport, self._space_id).create(
            app_id,
            name=name,
            command=command,
            cron=cron,
            timezone=timezone,
            enabled=enabled,
            timeout_seconds=timeout_seconds,
            idempotency_key=idempotency_key,
        )

    # ── Database helpers ─────────────────────────────────────────────────

    def credentials(self, app_id: str) -> DatabaseCredentials:
        """Reveal a database's credentials (session/OAuth bearer only; never an API key)."""
        from .databases import Databases

        return Databases(self._transport, self._space_id).credentials(app_id)

    def rotate_password(
        self,
        app_id: str,
        *,
        confirm: bool = False,
        idempotency_key: str | None = None,
    ) -> DatabasePasswordRotated:
        from .databases import Databases

        return Databases(self._transport, self._space_id).rotate_password(
            app_id, confirm=confirm, idempotency_key=idempotency_key
        )

    def enable_external_access(
        self,
        app_id: str,
        *,
        allowlist: Sequence[str],
        confirm: str,
        idempotency_key: str | None = None,
    ) -> DatabaseExternalAccess:
        from .databases import Databases

        return Databases(self._transport, self._space_id).enable_external_access(
            app_id, allowlist=allowlist, confirm=confirm, idempotency_key=idempotency_key
        )

    set_external_access = enable_external_access

    def disable_external_access(
        self,
        app_id: str,
        *,
        confirm: bool = False,
        idempotency_key: str | None = None,
    ) -> DatabaseExternalAccess:
        from .databases import Databases

        return Databases(self._transport, self._space_id).disable_external_access(
            app_id, confirm=confirm, idempotency_key=idempotency_key
        )

    def list_links(self, app_id: str) -> list[DatabaseLink]:
        from .databases import Databases

        return Databases(self._transport, self._space_id).list_links(app_id)

    def create_link(
        self,
        app_id: str,
        *,
        target_app_id: str,
        env_key: str | None = None,
        redeploy: bool | None = None,
        idempotency_key: str | None = None,
    ) -> DatabaseLinkCreated:
        from .databases import Databases

        return Databases(self._transport, self._space_id).create_link(
            app_id,
            target_app_id=target_app_id,
            env_key=env_key,
            redeploy=redeploy,
            idempotency_key=idempotency_key,
        )

    def delete_link(
        self, app_id: str, link_id: str, *, idempotency_key: str | None = None
    ) -> Deleted:
        from .databases import Databases

        return Databases(self._transport, self._space_id).delete_link(
            app_id, link_id, idempotency_key=idempotency_key
        )

    # ── Terminal / files access token ─────────────────────────────────────

    def access_token(
        self,
        app_id: str,
        *,
        ops: Sequence[str],
        service: str | None = None,
        shell: str | None = None,
        purpose: str | None = None,
        idempotency_key: str | None = None,
    ) -> AccessToken:
        """Mint a short-lived terminal/files app token. Requires the matching key scope."""
        body = body_dict(
            ops=list(ops),
            service=service,
            shell=shell,
            purpose=purpose,
        )
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "access-token"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return AccessToken.from_dict(data)
