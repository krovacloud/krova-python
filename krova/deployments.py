"""Deployments of app-platform apps: list, inspect, read logs, deploy and cancel."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ._app_platform import call, clean_params, cursor_page, space_path, walk_cursor
from ._generated.types import UNSET
from ._http import Transport, body_dict
from .app_models import (
    BuildLogs,
    CancelDeploymentResult,
    Deployment,
    DeploymentLogs,
    DeploymentPage,
    DeployResult,
)

# The most items the API returns per page for deployments.
_MAX_PAGE_SIZE = 50


class Deployments:
    """``client.deployments``: deployments across a Space's apps."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list_page(
        self,
        *,
        app: str | None = None,
        status: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> DeploymentPage:
        """Fetch one page of deployments, newest first."""
        params = clean_params(limit=limit, cursor=cursor, app=app, status=status)
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "deployments"),
            params=params,
        )
        return cursor_page(data, Deployment.from_dict, DeploymentPage)

    def list(self, *, app: str | None = None, status: str | None = None) -> list[Deployment]:
        """List every matching deployment, reading each cursor page."""
        return walk_cursor(
            lambda cursor, limit: self.list_page(
                app=app, status=status, limit=limit, cursor=cursor
            ),
            limit=_MAX_PAGE_SIZE,
        )

    def list_for_app_page(
        self,
        app_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> DeploymentPage:
        """Fetch one page of one app's deployments, newest first."""
        params = clean_params(limit=limit, cursor=cursor)
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "apps", app_id, "deployments"),
            params=params,
        )
        return cursor_page(data, Deployment.from_dict, DeploymentPage)

    def list_for_app(self, app_id: str) -> list[Deployment]:
        """List every deployment of one app."""
        return walk_cursor(
            lambda cursor, limit: self.list_for_app_page(app_id, limit=limit, cursor=cursor),
            limit=_MAX_PAGE_SIZE,
        )

    def deploy(
        self,
        app_id: str,
        *,
        source: Mapping[str, Any] | None = None,
        message: str | None = None,
        idempotency_key: str | None = None,
    ) -> DeployResult:
        """Queue a deploy or redeploy of an app."""
        body = body_dict(
            source=UNSET if source is None else dict(source),
            message=UNSET if message is None else message,
        )
        data = call(
            self._transport,
            "POST",
            space_path(self._space_id, "apps", app_id, "deployments"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return DeployResult.from_dict(data)

    def get(self, deployment_id: str) -> Deployment:
        """Get one deployment."""
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "deployments", deployment_id),
        )
        return Deployment.from_dict(data)

    def logs(
        self,
        deployment_id: str,
        *,
        limit: int | None = None,
        tail: int | None = None,
        after_line: int | None = None,
        before_line: int | None = None,
        max_chars: int | None = None,
        since: str | None = None,
        until: str | None = None,
    ) -> DeploymentLogs:
        """Read one page of the deployment's build and deploy logs.

        Poll with ``after_line=page.next_line`` until ``page.done``. ``tail`` is the number of
        recent lines (default 200, max 500) and takes precedence over ``limit``. ``before_line``
        loads older lines and is mutually exclusive with ``after_line``; ``max_chars`` caps the
        page's total line text (default and max 100000). ``since`` is ``15m``, ``1h``, ``6h``,
        ``24h`` or an ISO 8601 time, and ``until`` is an ISO 8601 time.
        """
        params = clean_params(
            limit=limit,
            tail=tail,
            afterLine=after_line,
            beforeLine=before_line,
            maxChars=max_chars,
            since=since,
            until=until,
        )
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "deployments", deployment_id, "logs"),
            params=params,
        )
        return DeploymentLogs.from_dict(data)

    def build_logs(
        self,
        deployment_id: str,
        *,
        tail: int | None = None,
        after_line: int | None = None,
    ) -> BuildLogs:
        """Read one page of the deployment's build log lines.

        Poll with ``after_line=page.next_after_line`` until ``page.complete``. ``tail`` is the
        number of recent lines (default 200, max 500) and ``after_line`` starts after that line.
        A build whose logs are absent or pruned answers 409 ``build_logs_unavailable``.
        """
        params = clean_params(tail=tail, afterLine=after_line)
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "deployments", deployment_id, "build-logs"),
            params=params,
        )
        return BuildLogs.from_dict(data)

    def cancel(
        self, deployment_id: str, *, idempotency_key: str | None = None
    ) -> CancelDeploymentResult:
        """Cancel a queued or running deployment."""
        data = call(
            self._transport,
            "POST",
            space_path(self._space_id, "deployments", deployment_id, "cancel"),
            idempotency_key=idempotency_key,
        )
        return CancelDeploymentResult.from_dict(data)
