"""Cron-style schedules on app-platform apps: list, create, update, delete, run and runs."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ._app_platform import call, space_path
from ._generated.types import UNSET
from ._http import Transport, body_dict
from .app_models import Deleted, Schedule, ScheduleRun, ScheduleRunQueued


class Schedules:
    """``client.schedules``: scheduled commands of an app."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def _path(self, app_id: str, *parts: object) -> str:
        return space_path(self._space_id, "apps", app_id, "schedules", *parts)

    def list(self, app_id: str) -> list[Schedule]:
        """List an app's schedules."""
        data = call(self._transport, "GET", self._path(app_id))
        return [
            Schedule.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, Mapping)
        ]

    def create(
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
    ) -> Schedule:
        """Create a schedule on an app."""
        body = body_dict(
            name=name,
            command=command,
            cron=cron,
            timezone=UNSET if timezone is None else timezone,
            enabled=UNSET if enabled is None else enabled,
            timeout_seconds=UNSET if timeout_seconds is None else timeout_seconds,
        )
        data = call(
            self._transport,
            "POST",
            self._path(app_id),
            body=body,
            idempotency_key=idempotency_key,
        )
        raw = data.get("schedule") if isinstance(data, Mapping) else None
        return Schedule.from_dict(raw if isinstance(raw, Mapping) else data)

    def update(
        self,
        app_id: str,
        schedule_id: str,
        *,
        name: str | None | Any = UNSET,
        command: str | None | Any = UNSET,
        cron: str | None | Any = UNSET,
        timezone: str | None | Any = UNSET,
        enabled: bool | None | Any = UNSET,
        idempotency_key: str | None = None,
    ) -> Schedule:
        """Update fields of a schedule."""
        body = body_dict(
            name=name,
            command=command,
            cron=cron,
            timezone=timezone,
            enabled=enabled,
        )
        data = call(
            self._transport,
            "PATCH",
            self._path(app_id, schedule_id),
            body=body,
            idempotency_key=idempotency_key,
        )
        raw = data.get("schedule") if isinstance(data, Mapping) else None
        return Schedule.from_dict(raw if isinstance(raw, Mapping) else data)

    def delete(
        self, app_id: str, schedule_id: str, *, idempotency_key: str | None = None
    ) -> Deleted:
        """Delete a schedule."""
        data = call(
            self._transport,
            "DELETE",
            self._path(app_id, schedule_id),
            idempotency_key=idempotency_key,
        )
        return Deleted.from_dict(data)

    def run(
        self, app_id: str, schedule_id: str, *, idempotency_key: str | None = None
    ) -> ScheduleRunQueued:
        """Run a schedule now."""
        data = call(
            self._transport,
            "POST",
            self._path(app_id, schedule_id, "run"),
            idempotency_key=idempotency_key,
        )
        return ScheduleRunQueued.from_dict(data)

    def runs(self, app_id: str, schedule_id: str) -> list[ScheduleRun]:
        """List recent runs of a schedule."""
        data = call(
            self._transport,
            "GET",
            self._path(app_id, schedule_id, "runs"),
        )
        return [
            ScheduleRun.from_dict(entry)
            for entry in (data.get("items") or [])
            if isinstance(entry, Mapping)
        ]
