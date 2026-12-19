from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.get_spaces_space_id_pool_menu_response_200_bounds_disk_gb import (
        GetSpacesSpaceIdPoolMenuResponse200BoundsDiskGb,
    )
    from ..models.get_spaces_space_id_pool_menu_response_200_bounds_vcpu import (
        GetSpacesSpaceIdPoolMenuResponse200BoundsVcpu,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdPoolMenuResponse200Bounds")


@_attrs_define
class GetSpacesSpaceIdPoolMenuResponse200Bounds:
    """
    Attributes:
        vcpu (GetSpacesSpaceIdPoolMenuResponse200BoundsVcpu):
        disk_gb (GetSpacesSpaceIdPoolMenuResponse200BoundsDiskGb):
    """

    vcpu: GetSpacesSpaceIdPoolMenuResponse200BoundsVcpu
    disk_gb: GetSpacesSpaceIdPoolMenuResponse200BoundsDiskGb

    def to_dict(self) -> dict[str, Any]:
        vcpu = self.vcpu.to_dict()

        disk_gb = self.disk_gb.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "vcpu": vcpu,
                "diskGb": disk_gb,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_pool_menu_response_200_bounds_disk_gb import (
            GetSpacesSpaceIdPoolMenuResponse200BoundsDiskGb,
        )
        from ..models.get_spaces_space_id_pool_menu_response_200_bounds_vcpu import (
            GetSpacesSpaceIdPoolMenuResponse200BoundsVcpu,
        )

        d = dict(src_dict)
        vcpu = GetSpacesSpaceIdPoolMenuResponse200BoundsVcpu.from_dict(d.pop("vcpu"))

        disk_gb = GetSpacesSpaceIdPoolMenuResponse200BoundsDiskGb.from_dict(
            d.pop("diskGb")
        )

        get_spaces_space_id_pool_menu_response_200_bounds = cls(
            vcpu=vcpu,
            disk_gb=disk_gb,
        )

        return get_spaces_space_id_pool_menu_response_200_bounds
