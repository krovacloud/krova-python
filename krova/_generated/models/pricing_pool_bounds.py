from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.pricing_pool_bounds_disk_gb import PricingPoolBoundsDiskGb
    from ..models.pricing_pool_bounds_vcpu import PricingPoolBoundsVcpu


T = TypeVar("T", bound="PricingPoolBounds")


@_attrs_define
class PricingPoolBounds:
    """
    Attributes:
        vcpu (PricingPoolBoundsVcpu):
        disk_gb (PricingPoolBoundsDiskGb):
    """

    vcpu: PricingPoolBoundsVcpu
    disk_gb: PricingPoolBoundsDiskGb
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        vcpu = self.vcpu.to_dict()

        disk_gb = self.disk_gb.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "vcpu": vcpu,
                "diskGb": disk_gb,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.pricing_pool_bounds_disk_gb import PricingPoolBoundsDiskGb
        from ..models.pricing_pool_bounds_vcpu import PricingPoolBoundsVcpu

        d = dict(src_dict)
        vcpu = PricingPoolBoundsVcpu.from_dict(d.pop("vcpu"))

        disk_gb = PricingPoolBoundsDiskGb.from_dict(d.pop("diskGb"))

        pricing_pool_bounds = cls(
            vcpu=vcpu,
            disk_gb=disk_gb,
        )

        pricing_pool_bounds.additional_properties = d
        return pricing_pool_bounds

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
