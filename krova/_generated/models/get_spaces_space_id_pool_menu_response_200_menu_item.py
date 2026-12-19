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
        vcpu (int):  Example: 2.
        ram_gb (int):  Example: 4.
        disk_gb (int):  Example: 40.
        monthly_price_usd (float):  Example: 13.
        per_cube_max (GetSpacesSpaceIdPoolMenuResponse200MenuItemPerCubeMax):
    """

    vcpu: int
    ram_gb: int
    disk_gb: int
    monthly_price_usd: float
    per_cube_max: GetSpacesSpaceIdPoolMenuResponse200MenuItemPerCubeMax

    def to_dict(self) -> dict[str, Any]:
        vcpu = self.vcpu

        ram_gb = self.ram_gb

        disk_gb = self.disk_gb

        monthly_price_usd = self.monthly_price_usd

        per_cube_max = self.per_cube_max.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "vcpu": vcpu,
                "ramGb": ram_gb,
                "diskGb": disk_gb,
                "monthlyPriceUsd": monthly_price_usd,
                "perCubeMax": per_cube_max,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_pool_menu_response_200_menu_item_per_cube_max import (
            GetSpacesSpaceIdPoolMenuResponse200MenuItemPerCubeMax,
        )

        d = dict(src_dict)
        vcpu = d.pop("vcpu")

        ram_gb = d.pop("ramGb")

        disk_gb = d.pop("diskGb")

        monthly_price_usd = d.pop("monthlyPriceUsd")

        per_cube_max = GetSpacesSpaceIdPoolMenuResponse200MenuItemPerCubeMax.from_dict(
            d.pop("perCubeMax")
        )

        get_spaces_space_id_pool_menu_response_200_menu_item = cls(
            vcpu=vcpu,
            ram_gb=ram_gb,
            disk_gb=disk_gb,
            monthly_price_usd=monthly_price_usd,
            per_cube_max=per_cube_max,
        )

        return get_spaces_space_id_pool_menu_response_200_menu_item
