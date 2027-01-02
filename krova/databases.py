"""First-class databases on the app platform: create and manage credentials, external access and
links to apps."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from ._app_platform import call, space_path
from ._generated.types import UNSET
from ._http import Transport, body_dict
from .app_models import (
    App,
    DatabaseCredentials,
    DatabaseExternalAccess,
    DatabaseLink,
    DatabaseLinkCreated,
    DatabasePasswordRotated,
    Deleted,
)


class Databases:
    """``client.databases``: database apps, their credentials and app links."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def _path(self, *parts: object) -> str:
        return space_path(self._space_id, "apps", *parts)

    def create(
        self,
        *,
        name: str,
        engine: str,
        engine_version: str | None = None,
        project_id: str | None = None,
        idempotency_key: str | None = None,
    ) -> App:
        """Create a database app (postgres, redis, mysql, mariadb or mongo)."""
        body = body_dict(
            name=name,
            kind="database",
            engine=engine,
            engine_version=UNSET if engine_version is None else engine_version,
            project_id=UNSET if project_id is None else project_id,
        )
        data = call(
            self._transport,
            "POST",
            space_path(self._space_id, "apps"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return App.from_dict(data)

    def credentials(self, app_id: str) -> DatabaseCredentials:
        """Reveal a database's credentials (session/OAuth bearer only)."""
        data = call(self._transport, "GET", self._path(app_id, "credentials"))
        return DatabaseCredentials.from_dict(data)

    reveal_credentials = credentials

    def rotate_password(
        self,
        app_id: str,
        *,
        confirm: bool = False,
        idempotency_key: str | None = None,
    ) -> DatabasePasswordRotated:
        """Rotate the database password (send ``confirm=True``)."""
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "rotate-password"),
            body={"confirm": confirm},
            idempotency_key=idempotency_key,
        )
        return DatabasePasswordRotated.from_dict(data)

    def enable_external_access(
        self,
        app_id: str,
        *,
        allowlist: Sequence[str],
        confirm: str,
        idempotency_key: str | None = None,
    ) -> DatabaseExternalAccess:
        """Enable external database access with an allowlist. ``confirm`` is the app name."""
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "external-access"),
            body={
                "enabled": True,
                "allowlist": list(allowlist),
                "confirm": confirm,
            },
            idempotency_key=idempotency_key,
        )
        return DatabaseExternalAccess.from_dict(data)

    def disable_external_access(
        self,
        app_id: str,
        *,
        confirm: bool = False,
        idempotency_key: str | None = None,
    ) -> DatabaseExternalAccess:
        """Disable external database access (send ``confirm=True``)."""
        data = call(
            self._transport,
            "DELETE",
            self._path(app_id, "external-access"),
            body={"confirm": confirm},
            idempotency_key=idempotency_key,
        )
        return DatabaseExternalAccess.from_dict(data)

    def set_external_access(
        self,
        app_id: str,
        *,
        enabled: bool,
        allowlist: Sequence[str] | None = None,
        confirm: bool | str | None = None,
        idempotency_key: str | None = None,
    ) -> DatabaseExternalAccess:
        """Turn external database access on or off."""
        if enabled:
            return self.enable_external_access(
                app_id,
                allowlist=allowlist or [],
                confirm=confirm if isinstance(confirm, str) else "",
                idempotency_key=idempotency_key,
            )
        return self.disable_external_access(
            app_id,
            confirm=confirm is True,
            idempotency_key=idempotency_key,
        )

    def list_links(self, app_id: str) -> list[DatabaseLink]:
        """List the apps linked to this database."""
        data = call(self._transport, "GET", self._path(app_id, "links"))
        return [
            DatabaseLink.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, Mapping)
        ]

    def create_link(
        self,
        app_id: str,
        *,
        target_app_id: str,
        env_key: str | None = None,
        redeploy: bool | None = None,
        idempotency_key: str | None = None,
    ) -> DatabaseLinkCreated:
        """Link the database to an app, setting an env var there."""
        body = body_dict(
            target_app_id=target_app_id,
            env_key=UNSET if env_key is None else env_key,
            redeploy=UNSET if redeploy is None else redeploy,
        )
        data = call(
            self._transport,
            "POST",
            self._path(app_id, "links"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return DatabaseLinkCreated.from_dict(data)

    def delete_link(
        self, app_id: str, link_id: str, *, idempotency_key: str | None = None
    ) -> Deleted:
        """Unlink a database from an app."""
        data = call(
            self._transport,
            "DELETE",
            self._path(app_id, "links", link_id),
            idempotency_key=idempotency_key,
        )
        return Deleted.from_dict(data)
