from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="GetPricingResponse200AppPlatformOverage")


@_attrs_define
class GetPricingResponse200AppPlatformOverage:
    """
    Attributes:
        usage_based_scaling_default (bool):
        vcpu_per_hour (float):
        ram_gb_per_hour (float):
        disk_gb_per_hour (float):
        carry_forward_usd (float):
    """

    usage_based_scaling_default: bool
    vcpu_per_hour: float
    ram_gb_per_hour: float
    disk_gb_per_hour: float
    carry_forward_usd: float
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        usage_based_scaling_default = self.usage_based_scaling_default

        vcpu_per_hour = self.vcpu_per_hour

        ram_gb_per_hour = self.ram_gb_per_hour

        disk_gb_per_hour = self.disk_gb_per_hour

        carry_forward_usd = self.carry_forward_usd

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "usageBasedScalingDefault": usage_based_scaling_default,
                "vcpuPerHour": vcpu_per_hour,
                "ramGbPerHour": ram_gb_per_hour,
                "diskGbPerHour": disk_gb_per_hour,
                "carryForwardUsd": carry_forward_usd,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        usage_based_scaling_default = d.pop("usageBasedScalingDefault")

        vcpu_per_hour = d.pop("vcpuPerHour")

        ram_gb_per_hour = d.pop("ramGbPerHour")

        disk_gb_per_hour = d.pop("diskGbPerHour")

        carry_forward_usd = d.pop("carryForwardUsd")

        get_pricing_response_200_app_platform_overage = cls(
            usage_based_scaling_default=usage_based_scaling_default,
            vcpu_per_hour=vcpu_per_hour,
            ram_gb_per_hour=ram_gb_per_hour,
            disk_gb_per_hour=disk_gb_per_hour,
            carry_forward_usd=carry_forward_usd,
        )

        get_pricing_response_200_app_platform_overage.additional_properties = d
        return get_pricing_response_200_app_platform_overage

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
