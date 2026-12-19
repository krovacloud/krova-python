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
        vcpu (GetSpacesSpaceIdPoolUsageResponse200Vcpu):
        ram_gb (GetSpacesSpaceIdPoolUsageResponse200RamGb):
        disk_gb (GetSpacesSpaceIdPoolUsageResponse200DiskGb):
        backup_disk_gb (int):  Example: 10.
        running_cubes (int):  Example: 1.
        alive_cubes (int):  Example: 2.
        stopped_or_paused_cubes (GetSpacesSpaceIdPoolUsageResponse200StoppedOrPausedCubes):
        per_cube_max (GetSpacesSpaceIdPoolUsageResponse200PerCubeMaxType0 | None):
    """

    vcpu: GetSpacesSpaceIdPoolUsageResponse200Vcpu
    ram_gb: GetSpacesSpaceIdPoolUsageResponse200RamGb
    disk_gb: GetSpacesSpaceIdPoolUsageResponse200DiskGb
    backup_disk_gb: int
    running_cubes: int
    alive_cubes: int
    stopped_or_paused_cubes: GetSpacesSpaceIdPoolUsageResponse200StoppedOrPausedCubes
    per_cube_max: GetSpacesSpaceIdPoolUsageResponse200PerCubeMaxType0 | None

    def to_dict(self) -> dict[str, Any]:
        from ..models.get_spaces_space_id_pool_usage_response_200_per_cube_max_type_0 import (
            GetSpacesSpaceIdPoolUsageResponse200PerCubeMaxType0,
        )

        vcpu = self.vcpu.to_dict()

        ram_gb = self.ram_gb.to_dict()

        disk_gb = self.disk_gb.to_dict()

        backup_disk_gb = self.backup_disk_gb

        running_cubes = self.running_cubes

        alive_cubes = self.alive_cubes

        stopped_or_paused_cubes = self.stopped_or_paused_cubes.to_dict()

        per_cube_max: dict[str, Any] | None
        if isinstance(
            self.per_cube_max, GetSpacesSpaceIdPoolUsageResponse200PerCubeMaxType0
        ):
            per_cube_max = self.per_cube_max.to_dict()
        else:
            per_cube_max = self.per_cube_max

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "vcpu": vcpu,
                "ramGb": ram_gb,
                "diskGb": disk_gb,
                "backupDiskGb": backup_disk_gb,
                "runningCubes": running_cubes,
                "aliveCubes": alive_cubes,
                "stoppedOrPausedCubes": stopped_or_paused_cubes,
                "perCubeMax": per_cube_max,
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
        vcpu = GetSpacesSpaceIdPoolUsageResponse200Vcpu.from_dict(d.pop("vcpu"))

        ram_gb = GetSpacesSpaceIdPoolUsageResponse200RamGb.from_dict(d.pop("ramGb"))

        disk_gb = GetSpacesSpaceIdPoolUsageResponse200DiskGb.from_dict(d.pop("diskGb"))

        backup_disk_gb = d.pop("backupDiskGb")

        running_cubes = d.pop("runningCubes")

        alive_cubes = d.pop("aliveCubes")

        stopped_or_paused_cubes = (
            GetSpacesSpaceIdPoolUsageResponse200StoppedOrPausedCubes.from_dict(
                d.pop("stoppedOrPausedCubes")
            )
        )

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

        get_spaces_space_id_pool_usage_response_200 = cls(
            vcpu=vcpu,
            ram_gb=ram_gb,
            disk_gb=disk_gb,
            backup_disk_gb=backup_disk_gb,
            running_cubes=running_cubes,
            alive_cubes=alive_cubes,
            stopped_or_paused_cubes=stopped_or_paused_cubes,
            per_cube_max=per_cube_max,
        )

        return get_spaces_space_id_pool_usage_response_200
