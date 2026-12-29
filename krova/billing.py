"""Usage, capacity and billing settings on the app platform.

Read-only capacity and history, the meter for apps, and the usage-based scaling switch and spend
cap. The spend-cap and usage-scaling writes, and some money fields, are dashboard/OAuth only; an
API key gets 403 ``forbidden_key_scope`` (``KrovaError``).
"""

from __future__ import annotations

from typing import Any

from ._app_platform import call, clean_params, cursor_page, space_path, walk_cursor
from ._http import Transport
from .app_models import (
    AppUsage,
    CubeCapacity,
    CubeCapacityChange,
    CubeCapacityHistoryPage,
    SpendCap,
)

# The most items the API returns per page for the capacity history.
_MAX_HISTORY_PAGE = 200


class Usage:
    """``client.usage`` (also available as ``client.billing``)."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def get(self, *, month: str | None = None) -> AppUsage:
        """Workspace usage for ``month`` (``YYYY-MM``, default the current month)."""
        params = clean_params(month=month)
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "apps", "usage"),
            params=params,
        )
        return AppUsage.from_dict(data)

    def for_app(self, app_id: str, *, month: str | None = None) -> AppUsage:
        """Workspace usage for the Cube behind one app."""
        params = clean_params(month=month)
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "apps", app_id, "usage"),
            params=params,
        )
        return AppUsage.from_dict(data)

    def capacity(self) -> CubeCapacity:
        """Read-only current size, auto-scale state, usage, limits and estimate."""
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "cube", "capacity"),
        )
        return CubeCapacity.from_dict(data)

    def capacity_history_page(
        self, *, limit: int | None = None, cursor: str | None = None
    ) -> CubeCapacityHistoryPage:
        """Fetch one page of read-only size changes, newest first."""
        params = clean_params(limit=limit, cursor=cursor)
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "cube", "capacity", "history"),
            params=params,
        )
        return cursor_page(data, CubeCapacityChange.from_dict, CubeCapacityHistoryPage)

    def capacity_history(self) -> list[CubeCapacityChange]:
        """List every read-only size change, reading each cursor page."""
        return walk_cursor(
            lambda cursor, limit: self.capacity_history_page(limit=limit, cursor=cursor),
            limit=_MAX_HISTORY_PAGE,
        )

    def spend_cap(self) -> SpendCap:
        """Read the usage-based scaling switch and spend cap."""
        data = call(
            self._transport,
            "GET",
            space_path(self._space_id, "cube", "spend-cap"),
        )
        return SpendCap.from_dict(data)

    def set_spend_cap(
        self,
        *,
        spend_cap_usd: float | None = None,
        cap_usd: float | None = None,
        usage_based_scaling_enabled: bool | None = None,
        enabled: bool | None = None,
        alerts_pct: list[float] | None = None,
        idempotency_key: str | None = None,
    ) -> SpendCap:
        """Set the spend cap and/or the usage-based scaling switch.

        ``cap_usd`` and ``enabled`` are accepted as aliases of the API's older field names.
        """
        cap = spend_cap_usd if spend_cap_usd is not None else cap_usd
        switch = usage_based_scaling_enabled if usage_based_scaling_enabled is not None else enabled
        body: dict[str, Any] = {}
        if cap is not None:
            body["spendCapUsd"] = cap
        if switch is not None:
            body["usageBasedScalingEnabled"] = switch
        if alerts_pct is not None:
            body["alertsPct"] = list(alerts_pct)
        data = call(
            self._transport,
            "PUT",
            space_path(self._space_id, "cube", "spend-cap"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return SpendCap.from_dict(data)

    def set_usage_scaling(
        self,
        *,
        enabled: bool,
        spend_cap_usd: float | None = None,
        alerts_pct: list[float] | None = None,
        idempotency_key: str | None = None,
    ) -> SpendCap:
        """Turn usage-based scaling on or off, optionally changing the spend cap too."""
        body: dict[str, Any] = {"usageBasedScalingEnabled": enabled}
        if spend_cap_usd is not None:
            body["spendCapUsd"] = spend_cap_usd
        if alerts_pct is not None:
            body["alertsPct"] = list(alerts_pct)
        data = call(
            self._transport,
            "PATCH",
            space_path(self._space_id, "cube", "usage-scaling"),
            body=body,
            idempotency_key=idempotency_key,
        )
        return SpendCap.from_dict(data)


Billing = Usage
