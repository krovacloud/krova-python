from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

if TYPE_CHECKING:
    from ..models.pool_pending_change_type_0 import PoolPendingChangeType0
    from ..models.pool_per_cube_max import PoolPerCubeMax
    from ..models.pool_used import PoolUsed


T = TypeVar("T", bound="Pool")


@_attrs_define
class Pool:
    """A space's Sandbox Pool. It is separate from `plan`: a plan gives credit and features, never a pool and never a disk.
    Sizes are whole vCPU and whole GB of disk, and RAM is derived at exactly 2 GB per vCPU, so it is read-only.

        Example:
            {'currentPeriodEnd': '2026-02-01T00:00:00Z', 'currentPeriodStart': '2026-01-01T00:00:00Z', 'diskGb': 80,
                'monthlyPriceUsd': 26, 'pendingChange': None, 'perCubeMax': {'diskGb': 60, 'ramGb': 8, 'vcpu': 4}, 'ramGb': 8,
                'used': {'diskGb': 20, 'ramGb': 2, 'vcpu': 1}, 'vcpu': 4}

        Attributes:
            current_period_end (datetime.datetime | None): When the pool renews next. The pool has one anniversary for the
                whole space.
            current_period_start (datetime.datetime | None): When the current pool period began.
            disk_gb (int): GB of disk in the pool.
            monthly_price_usd (float | None): What the pool costs a month, in US dollars. Null unless the caller is an owner
                or holds billing.view, the same as the balance.
            pending_change (None | PoolPendingChangeType0): A decrease that takes effect at the end of the period. vcpu 0
                and diskGb 0 is a cancel of the pool. Null when none is scheduled.
            per_cube_max (PoolPerCubeMax): The largest single Sandbox this pool allows: the pool size capped at 16 vCPU, 32
                GB of RAM and 60 GB of disk, per dimension.
            ram_gb (int): RAM in the pool, always 2 GB per vCPU.
            used (PoolUsed): What the space's Sandboxes hold now: the vCPU and RAM of running Cubes, and the disk of every
                alive Cube (a stopped Cube still holds its disk). Kept backups are not counted in the disk and are billed
                separately per GB-month.
            vcpu (int): vCPU in the pool.
    """

    current_period_end: datetime.datetime | None
    current_period_start: datetime.datetime | None
    disk_gb: int
    monthly_price_usd: float | None
    pending_change: None | PoolPendingChangeType0
    per_cube_max: PoolPerCubeMax
    ram_gb: int
    used: PoolUsed
    vcpu: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.pool_pending_change_type_0 import PoolPendingChangeType0

        current_period_end: None | str
        if isinstance(self.current_period_end, datetime.datetime):
            current_period_end = self.current_period_end.isoformat()
        else:
            current_period_end = self.current_period_end

        current_period_start: None | str
        if isinstance(self.current_period_start, datetime.datetime):
            current_period_start = self.current_period_start.isoformat()
        else:
            current_period_start = self.current_period_start

        disk_gb = self.disk_gb

        monthly_price_usd: float | None
        monthly_price_usd = self.monthly_price_usd

        pending_change: dict[str, Any] | None
        if isinstance(self.pending_change, PoolPendingChangeType0):
            pending_change = self.pending_change.to_dict()
        else:
            pending_change = self.pending_change

        per_cube_max = self.per_cube_max.to_dict()

        ram_gb = self.ram_gb

        used = self.used.to_dict()

        vcpu = self.vcpu

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "currentPeriodEnd": current_period_end,
                "currentPeriodStart": current_period_start,
                "diskGb": disk_gb,
                "monthlyPriceUsd": monthly_price_usd,
                "pendingChange": pending_change,
                "perCubeMax": per_cube_max,
                "ramGb": ram_gb,
                "used": used,
                "vcpu": vcpu,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.pool_pending_change_type_0 import PoolPendingChangeType0
        from ..models.pool_per_cube_max import PoolPerCubeMax
        from ..models.pool_used import PoolUsed

        d = dict(src_dict)

        def _parse_current_period_end(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                current_period_end_type_0 = isoparse(data)

                return current_period_end_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        current_period_end = _parse_current_period_end(d.pop("currentPeriodEnd"))

        def _parse_current_period_start(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                current_period_start_type_0 = isoparse(data)

                return current_period_start_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        current_period_start = _parse_current_period_start(d.pop("currentPeriodStart"))

        disk_gb = d.pop("diskGb")

        def _parse_monthly_price_usd(data: object) -> float | None:
            if data is None:
                return data
            return cast(float | None, data)

        monthly_price_usd = _parse_monthly_price_usd(d.pop("monthlyPriceUsd"))

        def _parse_pending_change(data: object) -> None | PoolPendingChangeType0:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                pending_change_type_0 = PoolPendingChangeType0.from_dict(data)

                return pending_change_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | PoolPendingChangeType0, data)

        pending_change = _parse_pending_change(d.pop("pendingChange"))

        per_cube_max = PoolPerCubeMax.from_dict(d.pop("perCubeMax"))

        ram_gb = d.pop("ramGb")

        used = PoolUsed.from_dict(d.pop("used"))

        vcpu = d.pop("vcpu")

        pool = cls(
            current_period_end=current_period_end,
            current_period_start=current_period_start,
            disk_gb=disk_gb,
            monthly_price_usd=monthly_price_usd,
            pending_change=pending_change,
            per_cube_max=per_cube_max,
            ram_gb=ram_gb,
            used=used,
            vcpu=vcpu,
        )

        pool.additional_properties = d
        return pool

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
