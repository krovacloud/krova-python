from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="PricingPlanLimits")


@_attrs_define
class PricingPlanLimits:
    """What the plan gives a space: the snapshot features. A plan sets no limit on how many Cubes run and no Cube size of
    its own: a Sandbox is sized by the Sandbox Pool (see `pool.perCubeMaxCap`) and a Cube with a monthly price is one of
    `cubeSizes`. `maxVcpus` and `maxRamMb` are the largest Cube any plan can run, the same on every plan. `maxDiskGb` is
    the per-Cube default disk (`100` GB) that a per-space override can raise up to the `500` GB per-workspace maximum. A
    null limit has no cap.

        Attributes:
            auto_snapshot_cadence_hours (int | None):
            max_disk_gb (int): Disk per Cube in GB: 100 by default on every plan. A per-space override can raise one Cube up
                to the 500 GB per-workspace maximum and never above it; Support does not exceed 500 GB. A Sandbox is capped
                lower, see `pool.perCubeMaxCap`.
            max_manual_snapshots_per_cube (int | None):
            max_ram_mb (int): The largest Cube any plan can run, in MB of RAM (32768); no plan caps lower. It is the
                platform ceiling, not a per-plan limit.
            max_vcpus (int): The largest Cube any plan can run, in vCPUs (16); no plan caps lower. It is the platform
                ceiling, not a per-plan limit.
    """

    auto_snapshot_cadence_hours: int | None
    max_disk_gb: int
    max_manual_snapshots_per_cube: int | None
    max_ram_mb: int
    max_vcpus: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        auto_snapshot_cadence_hours: int | None
        auto_snapshot_cadence_hours = self.auto_snapshot_cadence_hours

        max_disk_gb = self.max_disk_gb

        max_manual_snapshots_per_cube: int | None
        max_manual_snapshots_per_cube = self.max_manual_snapshots_per_cube

        max_ram_mb = self.max_ram_mb

        max_vcpus = self.max_vcpus

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "autoSnapshotCadenceHours": auto_snapshot_cadence_hours,
                "maxDiskGb": max_disk_gb,
                "maxManualSnapshotsPerCube": max_manual_snapshots_per_cube,
                "maxRamMb": max_ram_mb,
                "maxVcpus": max_vcpus,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)

        def _parse_auto_snapshot_cadence_hours(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        auto_snapshot_cadence_hours = _parse_auto_snapshot_cadence_hours(
            d.pop("autoSnapshotCadenceHours")
        )

        max_disk_gb = d.pop("maxDiskGb")

        def _parse_max_manual_snapshots_per_cube(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        max_manual_snapshots_per_cube = _parse_max_manual_snapshots_per_cube(
            d.pop("maxManualSnapshotsPerCube")
        )

        max_ram_mb = d.pop("maxRamMb")

        max_vcpus = d.pop("maxVcpus")

        pricing_plan_limits = cls(
            auto_snapshot_cadence_hours=auto_snapshot_cadence_hours,
            max_disk_gb=max_disk_gb,
            max_manual_snapshots_per_cube=max_manual_snapshots_per_cube,
            max_ram_mb=max_ram_mb,
            max_vcpus=max_vcpus,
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
