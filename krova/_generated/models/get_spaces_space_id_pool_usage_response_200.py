from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.get_spaces_space_id_pool_usage_response_200_disk_gb import (
        GetSpacesSpaceIdPoolUsageResponse200DiskGb,
    )
    from ..models.get_spaces_space_id_pool_usage_response_200_per_cube_max_type_0 import (
        GetSpacesSpaceIdPoolUsageResponse200PerCubeMaxType0,
    )
    from ..models.get_spaces_space_id_pool_usage_response_200_ram_gb import (
        GetSpacesSpaceIdPoolUsageResponse200RamGb,
    )
    from ..models.get_spaces_space_id_pool_usage_response_200_stopped_or_paused_cubes import (
        GetSpacesSpaceIdPoolUsageResponse200StoppedOrPausedCubes,
    )
    from ..models.get_spaces_space_id_pool_usage_response_200_vcpu import (
        GetSpacesSpaceIdPoolUsageResponse200Vcpu,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdPoolUsageResponse200")


@_attrs_define
class GetSpacesSpaceIdPoolUsageResponse200:
    """
    Attributes:
        alive_cubes (int):  Example: 2.
        backup_disk_gb (int):
        disk_gb (GetSpacesSpaceIdPoolUsageResponse200DiskGb):
        per_cube_max (GetSpacesSpaceIdPoolUsageResponse200PerCubeMaxType0 | None):
        ram_gb (GetSpacesSpaceIdPoolUsageResponse200RamGb):
        running_cubes (int):  Example: 1.
        stopped_or_paused_cubes (GetSpacesSpaceIdPoolUsageResponse200StoppedOrPausedCubes):
        vcpu (GetSpacesSpaceIdPoolUsageResponse200Vcpu):
    """

    alive_cubes: int
    backup_disk_gb: int
    disk_gb: GetSpacesSpaceIdPoolUsageResponse200DiskGb
    per_cube_max: GetSpacesSpaceIdPoolUsageResponse200PerCubeMaxType0 | None
    ram_gb: GetSpacesSpaceIdPoolUsageResponse200RamGb
    running_cubes: int
    stopped_or_paused_cubes: GetSpacesSpaceIdPoolUsageResponse200StoppedOrPausedCubes
    vcpu: GetSpacesSpaceIdPoolUsageResponse200Vcpu

    def to_dict(self) -> dict[str, Any]:
        from ..models.get_spaces_space_id_pool_usage_response_200_per_cube_max_type_0 import (
            GetSpacesSpaceIdPoolUsageResponse200PerCubeMaxType0,
        )

        alive_cubes = self.alive_cubes

        backup_disk_gb = self.backup_disk_gb

        disk_gb = self.disk_gb.to_dict()

        per_cube_max: dict[str, Any] | None
        if isinstance(
            self.per_cube_max, GetSpacesSpaceIdPoolUsageResponse200PerCubeMaxType0
        ):
            per_cube_max = self.per_cube_max.to_dict()
        else:
            per_cube_max = self.per_cube_max

        ram_gb = self.ram_gb.to_dict()

        running_cubes = self.running_cubes

        stopped_or_paused_cubes = self.stopped_or_paused_cubes.to_dict()

        vcpu = self.vcpu.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "aliveCubes": alive_cubes,
                "backupDiskGb": backup_disk_gb,
                "diskGb": disk_gb,
                "perCubeMax": per_cube_max,
                "ramGb": ram_gb,
                "runningCubes": running_cubes,
                "stoppedOrPausedCubes": stopped_or_paused_cubes,
                "vcpu": vcpu,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_pool_usage_response_200_disk_gb import (
            GetSpacesSpaceIdPoolUsageResponse200DiskGb,
        )
        from ..models.get_spaces_space_id_pool_usage_response_200_per_cube_max_type_0 import (
            GetSpacesSpaceIdPoolUsageResponse200PerCubeMaxType0,
        )
        from ..models.get_spaces_space_id_pool_usage_response_200_ram_gb import (
            GetSpacesSpaceIdPoolUsageResponse200RamGb,
        )
        from ..models.get_spaces_space_id_pool_usage_response_200_stopped_or_paused_cubes import (
            GetSpacesSpaceIdPoolUsageResponse200StoppedOrPausedCubes,
        )
        from ..models.get_spaces_space_id_pool_usage_response_200_vcpu import (
            GetSpacesSpaceIdPoolUsageResponse200Vcpu,
        )

        d = dict(src_dict)
        alive_cubes = d.pop("aliveCubes")

        backup_disk_gb = d.pop("backupDiskGb")

        disk_gb = GetSpacesSpaceIdPoolUsageResponse200DiskGb.from_dict(d.pop("diskGb"))

        def _parse_per_cube_max(
            data: object,
        ) -> GetSpacesSpaceIdPoolUsageResponse200PerCubeMaxType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                per_cube_max_type_0 = (
                    GetSpacesSpaceIdPoolUsageResponse200PerCubeMaxType0.from_dict(data)
                )

                return per_cube_max_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(
                GetSpacesSpaceIdPoolUsageResponse200PerCubeMaxType0 | None, data
            )

        per_cube_max = _parse_per_cube_max(d.pop("perCubeMax"))

        ram_gb = GetSpacesSpaceIdPoolUsageResponse200RamGb.from_dict(d.pop("ramGb"))

        running_cubes = d.pop("runningCubes")

        stopped_or_paused_cubes = (
            GetSpacesSpaceIdPoolUsageResponse200StoppedOrPausedCubes.from_dict(
                d.pop("stoppedOrPausedCubes")
            )
        )

        vcpu = GetSpacesSpaceIdPoolUsageResponse200Vcpu.from_dict(d.pop("vcpu"))

        get_spaces_space_id_pool_usage_response_200 = cls(
            alive_cubes=alive_cubes,
            backup_disk_gb=backup_disk_gb,
            disk_gb=disk_gb,
            per_cube_max=per_cube_max,
            ram_gb=ram_gb,
            running_cubes=running_cubes,
            stopped_or_paused_cubes=stopped_or_paused_cubes,
            vcpu=vcpu,
        )

        return get_spaces_space_id_pool_usage_response_200
