from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.put_spaces_space_id_pool_response_200_pool_type_0_pending_change_type_0 import (
        PutSpacesSpaceIdPoolResponse200PoolType0PendingChangeType0,
    )
    from ..models.put_spaces_space_id_pool_response_200_pool_type_0_per_cube_max import (
        PutSpacesSpaceIdPoolResponse200PoolType0PerCubeMax,
    )


T = TypeVar("T", bound="PutSpacesSpaceIdPoolResponse200PoolType0")


@_attrs_define
class PutSpacesSpaceIdPoolResponse200PoolType0:
    """
    Attributes:
        current_period_end (None | str):  Example: 2026-02-15T00:00:00Z.
        current_period_start (None | str):  Example: 2026-01-15T00:00:00Z.
        disk_gb (int):  Example: 40.
        monthly_price_usd (float):  Example: 13.
        pending_change (None | PutSpacesSpaceIdPoolResponse200PoolType0PendingChangeType0):
        per_cube_max (PutSpacesSpaceIdPoolResponse200PoolType0PerCubeMax):
        ram_gb (int):  Example: 4.
        vcpu (int):  Example: 2.
    """

    current_period_end: None | str
    current_period_start: None | str
    disk_gb: int
    monthly_price_usd: float
    pending_change: None | PutSpacesSpaceIdPoolResponse200PoolType0PendingChangeType0
    per_cube_max: PutSpacesSpaceIdPoolResponse200PoolType0PerCubeMax
    ram_gb: int
    vcpu: int

    def to_dict(self) -> dict[str, Any]:
        from ..models.put_spaces_space_id_pool_response_200_pool_type_0_pending_change_type_0 import (
            PutSpacesSpaceIdPoolResponse200PoolType0PendingChangeType0,
        )

        current_period_end: None | str
        current_period_end = self.current_period_end

        current_period_start: None | str
        current_period_start = self.current_period_start

        disk_gb = self.disk_gb

        monthly_price_usd = self.monthly_price_usd

        pending_change: dict[str, Any] | None
        if isinstance(
            self.pending_change,
            PutSpacesSpaceIdPoolResponse200PoolType0PendingChangeType0,
        ):
            pending_change = self.pending_change.to_dict()
        else:
            pending_change = self.pending_change

        per_cube_max = self.per_cube_max.to_dict()

        ram_gb = self.ram_gb

        vcpu = self.vcpu

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "currentPeriodEnd": current_period_end,
                "currentPeriodStart": current_period_start,
                "diskGb": disk_gb,
                "monthlyPriceUsd": monthly_price_usd,
                "pendingChange": pending_change,
                "perCubeMax": per_cube_max,
                "ramGb": ram_gb,
                "vcpu": vcpu,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.put_spaces_space_id_pool_response_200_pool_type_0_pending_change_type_0 import (
            PutSpacesSpaceIdPoolResponse200PoolType0PendingChangeType0,
        )
        from ..models.put_spaces_space_id_pool_response_200_pool_type_0_per_cube_max import (
            PutSpacesSpaceIdPoolResponse200PoolType0PerCubeMax,
        )

        d = dict(src_dict)

        def _parse_current_period_end(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        current_period_end = _parse_current_period_end(d.pop("currentPeriodEnd"))

        def _parse_current_period_start(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        current_period_start = _parse_current_period_start(d.pop("currentPeriodStart"))

        disk_gb = d.pop("diskGb")

        monthly_price_usd = d.pop("monthlyPriceUsd")

        def _parse_pending_change(
            data: object,
        ) -> None | PutSpacesSpaceIdPoolResponse200PoolType0PendingChangeType0:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                pending_change_type_0 = PutSpacesSpaceIdPoolResponse200PoolType0PendingChangeType0.from_dict(
                    data
                )

                return pending_change_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                None | PutSpacesSpaceIdPoolResponse200PoolType0PendingChangeType0, data
            )

        pending_change = _parse_pending_change(d.pop("pendingChange"))

        per_cube_max = PutSpacesSpaceIdPoolResponse200PoolType0PerCubeMax.from_dict(
            d.pop("perCubeMax")
        )

        ram_gb = d.pop("ramGb")

        vcpu = d.pop("vcpu")

        put_spaces_space_id_pool_response_200_pool_type_0 = cls(
            current_period_end=current_period_end,
            current_period_start=current_period_start,
            disk_gb=disk_gb,
            monthly_price_usd=monthly_price_usd,
            pending_change=pending_change,
            per_cube_max=per_cube_max,
            ram_gb=ram_gb,
            vcpu=vcpu,
        )

        return put_spaces_space_id_pool_response_200_pool_type_0
