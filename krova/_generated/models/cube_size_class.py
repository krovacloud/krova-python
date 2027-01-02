from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="CubeSizeClass")


@_attrs_define
class CubeSizeClass:
    """
    Example:
        {'diskGb': 20, 'monthlyPriceUsd': 3, 'ramGb': 1, 'vcpu': 1}

    Attributes:
        disk_gb (int):
        monthly_price_usd (int): The flat monthly price in whole US dollars.
        ram_gb (int):
        vcpu (int):
    """

    disk_gb: int
    monthly_price_usd: int
    ram_gb: int
    vcpu: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        disk_gb = self.disk_gb

        monthly_price_usd = self.monthly_price_usd

        ram_gb = self.ram_gb

        vcpu = self.vcpu

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "diskGb": disk_gb,
                "monthlyPriceUsd": monthly_price_usd,
                "ramGb": ram_gb,
                "vcpu": vcpu,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        disk_gb = d.pop("diskGb")

        monthly_price_usd = d.pop("monthlyPriceUsd")

        ram_gb = d.pop("ramGb")

        vcpu = d.pop("vcpu")

        cube_size_class = cls(
            disk_gb=disk_gb,
            monthly_price_usd=monthly_price_usd,
            ram_gb=ram_gb,
            vcpu=vcpu,
        )

        cube_size_class.additional_properties = d
        return cube_size_class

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
