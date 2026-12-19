from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="PricingPlanLimits")


@_attrs_define
class PricingPlanLimits:
    """What the plan gives a space: the snapshot features. A plan sets no limit on how many Cubes run and no Cube size of
    its own: a Sandbox Cube is sized by the Sandbox Pool (see `pool.perCubeMaxCap`) and a Cube with a monthly price is
    one of `cubeSizes`. `maxVcpus` and `maxRamMb` are the largest Cube any plan can run, the same on every plan. A null
    limit has no cap.

        Attributes:
            max_vcpus (int): The largest Cube any plan can run, in vCPUs (16); no plan caps lower. It is the platform
                ceiling, not a per-plan limit.
            max_ram_mb (int): The largest Cube any plan can run, in MB of RAM (32768); no plan caps lower. It is the
                platform ceiling, not a per-plan limit.
            max_disk_gb (int): The most disk a Cube can have, in GB: the same on every plan. A Sandbox Cube is capped lower,
                see `pool.perCubeMaxCap`. Support can raise it for a space.
            auto_snapshot_cadence_hours (int | None):
            max_manual_snapshots_per_cube (int | None):
    """

    max_vcpus: int
    max_ram_mb: int
    max_disk_gb: int
    auto_snapshot_cadence_hours: int | None
    max_manual_snapshots_per_cube: int | None
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        max_vcpus = self.max_vcpus

        max_ram_mb = self.max_ram_mb

        max_disk_gb = self.max_disk_gb

        auto_snapshot_cadence_hours: int | None
        auto_snapshot_cadence_hours = self.auto_snapshot_cadence_hours

        max_manual_snapshots_per_cube: int | None
        max_manual_snapshots_per_cube = self.max_manual_snapshots_per_cube

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "maxVcpus": max_vcpus,
                "maxRamMb": max_ram_mb,
                "maxDiskGb": max_disk_gb,
                "autoSnapshotCadenceHours": auto_snapshot_cadence_hours,
                "maxManualSnapshotsPerCube": max_manual_snapshots_per_cube,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        max_vcpus = d.pop("maxVcpus")

        max_ram_mb = d.pop("maxRamMb")

        max_disk_gb = d.pop("maxDiskGb")

        def _parse_auto_snapshot_cadence_hours(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        auto_snapshot_cadence_hours = _parse_auto_snapshot_cadence_hours(
            d.pop("autoSnapshotCadenceHours")
        )

        def _parse_max_manual_snapshots_per_cube(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        max_manual_snapshots_per_cube = _parse_max_manual_snapshots_per_cube(
            d.pop("maxManualSnapshotsPerCube")
        )

        pricing_plan_limits = cls(
            max_vcpus=max_vcpus,
            max_ram_mb=max_ram_mb,
            max_disk_gb=max_disk_gb,
            auto_snapshot_cadence_hours=auto_snapshot_cadence_hours,
            max_manual_snapshots_per_cube=max_manual_snapshots_per_cube,
        )

        pricing_plan_limits.additional_properties = d
        return pricing_plan_limits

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
