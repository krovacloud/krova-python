"""Projects group apps and databases on the app platform."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ._app_platform import call, clean_params, cursor_page, space_path, walk_cursor
from ._generated.types import UNSET
from ._http import Transport, body_dict
from .app_models import (
    App,
    AppPage,
    Deleted,
    Project,
    ProjectPage,
    TemplateDeployResult,
    TemplateRun,
    TemplateRunCancel,
    TemplateRunRetry,
)

# The most items the API returns per page for projects and project apps.
_MAX_PAGE_SIZE = 100


class Projects:
    """``client.projects``: projects, their apps and databases, and stack deployments."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def _path(self, *parts: object) -> str:
        return space_path(self._space_id, "projects", *parts)

    def list_page(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        q: str | None = None,
    ) -> ProjectPage:
        """Fetch one page of projects."""
        params = clean_params(limit=limit, cursor=cursor, q=q)
        data = call(self._transport, "GET", self._path(), params=params)
        return cursor_page(data, Project.from_dict, ProjectPage)

    def list(self, *, q: str | None = None) -> list[Project]:
        """List every project, reading each cursor page."""
        return walk_cursor(
            lambda cursor, limit: self.list_page(limit=limit, cursor=cursor, q=q),
            limit=_MAX_PAGE_SIZE,
        )

    def get(self, project_id: str) -> Project:
        """Get one project."""
        data = call(self._transport, "GET", self._path(project_id))
        return Project.from_dict(data)

    def create(
        self,
        *,
        name: str,
        description: str | None = None,
        slug: str | None = None,
        idempotency_key: str | None = None,
    ) -> Project:
        """Create a project."""
        body = body_dict(
            name=name,
            description=UNSET if description is None else description,
            slug=UNSET if slug is None else slug,
        )
        data = call(
            self._transport,
            "POST",
            self._path(),
            body=body,
            idempotency_key=idempotency_key,
        )
        raw = data.get("project") if isinstance(data, Mapping) else None
        return Project.from_dict(raw if isinstance(raw, Mapping) else data)

    def update(
        self,
        project_id: str,
        *,
        name: str | None | Any = UNSET,
        description: str | None | Any = UNSET,
        idempotency_key: str | None = None,
    ) -> Project:
        """Rename or describe a project. ``description=None`` clears it."""
        body = body_dict(name=name, description=description)
        data = call(
            self._transport,
            "PATCH",
            self._path(project_id),
            body=body,
            idempotency_key=idempotency_key,
        )
        raw = data.get("project") if isinstance(data, Mapping) else None
        return Project.from_dict(raw if isinstance(raw, Mapping) else data)

    def delete(
        self,
        project_id: str,
        *,
        confirm: str,
        idempotency_key: str | None = None,
    ) -> Deleted:
        """Delete an empty project. ``confirm`` must be the project's name."""
        data = call(
            self._transport,
            "DELETE",
            self._path(project_id),
            body={"confirm": confirm},
            idempotency_key=idempotency_key,
        )
        return Deleted.from_dict(data)

    def list_apps_page(
        self,
        project_id: str,
        *,
        kind: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> AppPage:
        """Fetch one page of a project's apps."""
        params = clean_params(kind=kind, limit=limit, cursor=cursor)
        data = call(
            self._transport,
            "GET",
            self._path(project_id, "apps"),
            params=params,
        )
        return cursor_page(data, App.from_dict, AppPage)

    def list_apps(self, project_id: str, *, kind: str | None = None) -> list[App]:
        """List the apps in a project."""
        return walk_cursor(
            lambda cursor, limit: self.list_apps_page(
                project_id, kind=kind, limit=limit, cursor=cursor
            ),
            limit=_MAX_PAGE_SIZE,
        )

    def list_databases(self, project_id: str) -> list[App]:
        """List the databases in a project."""
        data = call(self._transport, "GET", self._path(project_id, "databases"))
        return [
            App.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, Mapping)
        ]

    def deploy_template(
        self,
        project_id: str,
        slug: str,
        *,
        names: Mapping[str, str] | None = None,
        inputs: Mapping[str, Any] | None = None,
        database_only: bool | None = None,
        confirm_requires: bool | None = None,
        idempotency_key: str | None = None,
    ) -> TemplateDeployResult:
        """Deploy a stack template into a project.

        ``database_only=True`` deploys only the database services of a template that also has
        app services. ``confirm_requires=True`` confirms growing the Cube to the template's
        required resources after a ``template_requires_capacity`` refusal explained the
        shortfall; without it a template that does not fit returns 409.
        """
        body = body_dict(
            names=UNSET if names is None else dict(names),
            inputs=UNSET if inputs is None else dict(inputs),
            database_only=UNSET if database_only is None else database_only,
            confirm_requires=UNSET if confirm_requires is None else confirm_requires,
        )
        data = call(
            self._transport,
            "POST",
            self._path(project_id, "templates", slug, "deploy"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return TemplateDeployResult.from_dict(data)

    def template_run(self, run_id: str) -> TemplateRun:
        """Get the status of a template deployment run."""
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "template-runs", run_id),
        )
        return TemplateRun.from_dict(data)

    def retry_template_run(
        self, run_id: str, *, idempotency_key: str | None = None
    ) -> TemplateRunRetry:
        """Retry the failed services of a template run."""
        data = call(
            self._transport,
            "POST",
            space_path(self._space_id, "template-runs", run_id, "retry"),
            idempotency_key=idempotency_key,
        )
        return TemplateRunRetry.from_dict(data)

    def cancel_template_run(
        self,
        run_id: str,
        *,
        confirm: bool = False,
        idempotency_key: str | None = None,
    ) -> TemplateRunCancel:
        """Cancel a queued or deploying template run. Send ``confirm=True``."""
        data = call(
            self._transport,
            "POST",
            space_path(self._space_id, "template-runs", run_id, "cancel"),
            body={"confirm": confirm},
            idempotency_key=idempotency_key,
        )
        return TemplateRunCancel.from_dict(data)
