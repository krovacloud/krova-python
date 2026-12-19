from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.pool_menu_entry import PoolMenuEntry
    from ..models.pricing_pool_bounds import PricingPoolBounds
    from ..models.pricing_pool_per_cube_max_cap import PricingPoolPerCubeMaxCap
    from ..models.pricing_pool_rates import PricingPoolRates


T = TypeVar("T", bound="PricingPool")


@_attrs_define
class PricingPool:
    """What a Sandbox Pool costs and how big it can be. A pool is bought by vCPU and GB of disk, both whole numbers, and
    RAM follows at exactly ramGbPerVcpu per vCPU. The monthly price is vcpu x rates.vcpuPerMonth + ramGb x
    rates.ramGbPerMonth + diskGb x rates.diskGbPerMonth. A plan gives credit and features, never a pool.

        Attributes:
            ram_gb_per_vcpu (int):
            rates (PricingPoolRates):
            bounds (PricingPoolBounds):
            per_cube_max_cap (PricingPoolPerCubeMaxCap): The largest single Sandbox Cube any pool allows, per dimension. A
                bigger pool raises a pool's own per-Cube maximum until one of these binds.
            menu (list[PoolMenuEntry]):
    """

    ram_gb_per_vcpu: int
    rates: PricingPoolRates
    bounds: PricingPoolBounds
    per_cube_max_cap: PricingPoolPerCubeMaxCap
    menu: list[PoolMenuEntry]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        ram_gb_per_vcpu = self.ram_gb_per_vcpu

        rates = self.rates.to_dict()

        bounds = self.bounds.to_dict()

        per_cube_max_cap = self.per_cube_max_cap.to_dict()

        menu = []
        for menu_item_data in self.menu:
            menu_item = menu_item_data.to_dict()
            menu.append(menu_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "ramGbPerVcpu": ram_gb_per_vcpu,
                "rates": rates,
                "bounds": bounds,
                "perCubeMaxCap": per_cube_max_cap,
                "menu": menu,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.pool_menu_entry import PoolMenuEntry
        from ..models.pricing_pool_bounds import PricingPoolBounds
        from ..models.pricing_pool_per_cube_max_cap import PricingPoolPerCubeMaxCap
        from ..models.pricing_pool_rates import PricingPoolRates

        d = dict(src_dict)
        ram_gb_per_vcpu = d.pop("ramGbPerVcpu")

        rates = PricingPoolRates.from_dict(d.pop("rates"))

        bounds = PricingPoolBounds.from_dict(d.pop("bounds"))

        per_cube_max_cap = PricingPoolPerCubeMaxCap.from_dict(d.pop("perCubeMaxCap"))

        menu = []
        _menu = d.pop("menu")
        for menu_item_data in _menu:
            menu_item = PoolMenuEntry.from_dict(menu_item_data)

            menu.append(menu_item)

        pricing_pool = cls(
            ram_gb_per_vcpu=ram_gb_per_vcpu,
            rates=rates,
            bounds=bounds,
            per_cube_max_cap=per_cube_max_cap,
            menu=menu,
        )

        pricing_pool.additional_properties = d
        return pricing_pool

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
