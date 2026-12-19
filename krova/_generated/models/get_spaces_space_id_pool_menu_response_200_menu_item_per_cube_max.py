from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="GetSpacesSpaceIdPoolMenuResponse200MenuItemPerCubeMax")


@_attrs_define
class GetSpacesSpaceIdPoolMenuResponse200MenuItemPerCubeMax:
    """
    Attributes:
        vcpu (int):  Example: 2.
        ram_gb (int):  Example: 4.
        disk_gb (int):  Example: 40.
    """

    vcpu: int
    ram_gb: int
    disk_gb: int

    def to_dict(self) -> dict[str, Any]:
        vcpu = self.vcpu

        ram_gb = self.ram_gb

        disk_gb = self.disk_gb

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "vcpu": vcpu,
                "ramGb": ram_gb,
                "diskGb": disk_gb,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        vcpu = d.pop("vcpu")

        ram_gb = d.pop("ramGb")

        disk_gb = d.pop("diskGb")

        get_spaces_space_id_pool_menu_response_200_menu_item_per_cube_max = cls(
            vcpu=vcpu,
            ram_gb=ram_gb,
            disk_gb=disk_gb,
        )

        return get_spaces_space_id_pool_menu_response_200_menu_item_per_cube_max
