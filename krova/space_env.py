"""Workspace-shared environment variables: names, flags, scopes and merge-only writes.

The shared map is merged under every app's own variables, and the app value wins on a shared
key. No list path or write ever returns a value.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from ._app_platform import call, env_write_body, space_path
from ._http import Transport
from .app_models import SpaceEnvResponse, SpaceEnvUpdateResult


class SpaceEnv:
    """``client.space_env``: the Space's shared environment variables."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def _path(self) -> str:
        return space_path(self._space_id, "env")

    def get(self) -> SpaceEnvResponse:
        """List the shared env key names with secret flags, scopes and timestamps (never values)."""
        data = call(self._transport, "GET", self._path())
        return SpaceEnvResponse.from_dict(data)

    env = get

    def set(
        self,
        *,
        set: Mapping[str, str] | None = None,
        unset: Sequence[str] | None = None,
        secret: bool | None = None,
        secret_flags: Mapping[str, bool] | None = None,
        scope: str | None = None,
        scope_flags: Mapping[str, str] | None = None,
        descriptions: Mapping[str, str | None] | None = None,
        idempotency_key: str | None = None,
    ) -> SpaceEnvUpdateResult:
        """Merge shared env changes: set or unset keys and edit secret, scope and description flags.

        ``descriptions`` sets or clears (``None``) a key's description. Values are never returned.
        """
        body = env_write_body(
            set=set,
            unset=unset,
            secret=secret,
            secret_flags=secret_flags,
            scope=scope,
            scope_flags=scope_flags,
            descriptions=descriptions,
        )
        data = call(
            self._transport,
            "PUT",
            self._path(),
            body=body,
            idempotency_key=idempotency_key,
        )
        return SpaceEnvUpdateResult.from_dict(data)

    update = set

    def unset(self, *keys: str, idempotency_key: str | None = None) -> SpaceEnvUpdateResult:
        """Remove one or more shared env keys."""
        return self.set(unset=list(keys), idempotency_key=idempotency_key)
