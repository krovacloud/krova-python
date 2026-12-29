from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="GetPricingResponse200AppPlatformCeilings")


@_attrs_define
class GetPricingResponse200AppPlatformCeilings:
    """
    Attributes:
        vcpu (float | Unset):
        ram_gb (float | Unset):
        disk_gb (float | Unset):
    """

    vcpu: float | Unset = UNSET
    ram_gb: float | Unset = UNSET
    disk_gb: float | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        vcpu = self.vcpu

        ram_gb = self.ram_gb

        disk_gb = self.disk_gb

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if vcpu is not UNSET:
            field_dict["vcpu"] = vcpu
        if ram_gb is not UNSET:
            field_dict["ramGb"] = ram_gb
        if disk_gb is not UNSET:
            field_dict["diskGb"] = disk_gb

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        vcpu = d.pop("vcpu", UNSET)

        ram_gb = d.pop("ramGb", UNSET)

        disk_gb = d.pop("diskGb", UNSET)

        get_pricing_response_200_app_platform_ceilings = cls(
            vcpu=vcpu,
            ram_gb=ram_gb,
            disk_gb=disk_gb,
        )

        get_pricing_response_200_app_platform_ceilings.additional_properties = d
        return get_pricing_response_200_app_platform_ceilings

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
