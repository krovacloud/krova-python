from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

if TYPE_CHECKING:
    from ..models.get_spaces_space_id_pool_menu_response_200_bounds import (
        GetSpacesSpaceIdPoolMenuResponse200Bounds,
    )
    from ..models.get_spaces_space_id_pool_menu_response_200_menu_item import (
        GetSpacesSpaceIdPoolMenuResponse200MenuItem,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdPoolMenuResponse200")


@_attrs_define
class GetSpacesSpaceIdPoolMenuResponse200:
    """
    Example:
        {'bounds': {'diskGb': {'max': 400, 'min': 40}, 'vcpu': {'max': 100, 'min': 2}}, 'menu': [{'diskGb': 40,
            'monthlyPriceUsd': 13, 'perCubeMax': {'diskGb': 40, 'ramGb': 4, 'vcpu': 2}, 'ramGb': 4, 'vcpu': 2}],
            'ramGbPerVcpu': 2}

    Attributes:
        bounds (GetSpacesSpaceIdPoolMenuResponse200Bounds):
        menu (list[GetSpacesSpaceIdPoolMenuResponse200MenuItem]):
        ram_gb_per_vcpu (int):  Example: 2.
    """

    bounds: GetSpacesSpaceIdPoolMenuResponse200Bounds
    menu: list[GetSpacesSpaceIdPoolMenuResponse200MenuItem]
    ram_gb_per_vcpu: int

    def to_dict(self) -> dict[str, Any]:
        bounds = self.bounds.to_dict()

        menu = []
        for menu_item_data in self.menu:
            menu_item = menu_item_data.to_dict()
            menu.append(menu_item)

        ram_gb_per_vcpu = self.ram_gb_per_vcpu

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "bounds": bounds,
                "menu": menu,
                "ramGbPerVcpu": ram_gb_per_vcpu,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_pool_menu_response_200_bounds import (
            GetSpacesSpaceIdPoolMenuResponse200Bounds,
        )
        from ..models.get_spaces_space_id_pool_menu_response_200_menu_item import (
            GetSpacesSpaceIdPoolMenuResponse200MenuItem,
        )

        d = dict(src_dict)
        bounds = GetSpacesSpaceIdPoolMenuResponse200Bounds.from_dict(d.pop("bounds"))

        menu = []
        _menu = d.pop("menu")
        for menu_item_data in _menu:
            menu_item = GetSpacesSpaceIdPoolMenuResponse200MenuItem.from_dict(
                menu_item_data
            )

            menu.append(menu_item)

        ram_gb_per_vcpu = d.pop("ramGbPerVcpu")

        get_spaces_space_id_pool_menu_response_200 = cls(
            bounds=bounds,
            menu=menu,
            ram_gb_per_vcpu=ram_gb_per_vcpu,
        )

        return get_spaces_space_id_pool_menu_response_200
