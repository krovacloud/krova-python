from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="AppPlatformPricingCeilings")


@_attrs_define
class AppPlatformPricingCeilings:
    """Configuration/hardware bounds for vcpu and ramGb, not guaranteed sellable capacity; diskGb is the hard maximum disk
    allowance per workspace: 500 GB, never more.

        Attributes:
            disk_gb (int):
            ram_gb (int):
            vcpu (int):
    """

    disk_gb: int
    ram_gb: int
    vcpu: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        disk_gb = self.disk_gb

        ram_gb = self.ram_gb

        vcpu = self.vcpu

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "diskGb": disk_gb,
                "ramGb": ram_gb,
                "vcpu": vcpu,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        disk_gb = d.pop("diskGb")

        ram_gb = d.pop("ramGb")

        vcpu = d.pop("vcpu")

        app_platform_pricing_ceilings = cls(
            disk_gb=disk_gb,
            ram_gb=ram_gb,
            vcpu=vcpu,
        )

        app_platform_pricing_ceilings.additional_properties = d
        return app_platform_pricing_ceilings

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
