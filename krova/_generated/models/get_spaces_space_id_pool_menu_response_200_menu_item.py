from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.get_spaces_space_id_pool_menu_response_200_menu_item_per_cube_max import (
        GetSpacesSpaceIdPoolMenuResponse200MenuItemPerCubeMax,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdPoolMenuResponse200MenuItem")


@_attrs_define
class GetSpacesSpaceIdPoolMenuResponse200MenuItem:
    """
    Attributes:
        disk_gb (int):  Example: 40.
        monthly_price_usd (float):  Example: 13.
        per_cube_max (GetSpacesSpaceIdPoolMenuResponse200MenuItemPerCubeMax):
        ram_gb (int):  Example: 4.
        vcpu (int):  Example: 2.
    """

    disk_gb: int
    monthly_price_usd: float
    per_cube_max: GetSpacesSpaceIdPoolMenuResponse200MenuItemPerCubeMax
    ram_gb: int
    vcpu: int

    def to_dict(self) -> dict[str, Any]:
        disk_gb = self.disk_gb

        monthly_price_usd = self.monthly_price_usd

        per_cube_max = self.per_cube_max.to_dict()

        ram_gb = self.ram_gb

        vcpu = self.vcpu

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "diskGb": disk_gb,
                "monthlyPriceUsd": monthly_price_usd,
                "perCubeMax": per_cube_max,
                "ramGb": ram_gb,
                "vcpu": vcpu,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_pool_menu_response_200_menu_item_per_cube_max import (
            GetSpacesSpaceIdPoolMenuResponse200MenuItemPerCubeMax,
        )

        d = dict(src_dict)
        disk_gb = d.pop("diskGb")

        monthly_price_usd = d.pop("monthlyPriceUsd")

        per_cube_max = GetSpacesSpaceIdPoolMenuResponse200MenuItemPerCubeMax.from_dict(
            d.pop("perCubeMax")
        )

        ram_gb = d.pop("ramGb")

        vcpu = d.pop("vcpu")

        get_spaces_space_id_pool_menu_response_200_menu_item = cls(
            disk_gb=disk_gb,
            monthly_price_usd=monthly_price_usd,
            per_cube_max=per_cube_max,
            ram_gb=ram_gb,
            vcpu=vcpu,
        )

        return get_spaces_space_id_pool_menu_response_200_menu_item
