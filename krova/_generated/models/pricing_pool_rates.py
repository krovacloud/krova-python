from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="PricingPoolRates")


@_attrs_define
class PricingPoolRates:
    """
    Attributes:
        vcpu_per_month (float):
        ram_gb_per_month (float):
        disk_gb_per_month (float):
    """

    vcpu_per_month: float
    ram_gb_per_month: float
    disk_gb_per_month: float
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        vcpu_per_month = self.vcpu_per_month

        ram_gb_per_month = self.ram_gb_per_month

        disk_gb_per_month = self.disk_gb_per_month

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "vcpuPerMonth": vcpu_per_month,
                "ramGbPerMonth": ram_gb_per_month,
                "diskGbPerMonth": disk_gb_per_month,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        vcpu_per_month = d.pop("vcpuPerMonth")

        ram_gb_per_month = d.pop("ramGbPerMonth")

        disk_gb_per_month = d.pop("diskGbPerMonth")

        pricing_pool_rates = cls(
            vcpu_per_month=vcpu_per_month,
            ram_gb_per_month=ram_gb_per_month,
            disk_gb_per_month=disk_gb_per_month,
        )

        pricing_pool_rates.additional_properties = d
        return pricing_pool_rates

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
