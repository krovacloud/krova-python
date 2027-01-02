from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.app_platform_pricing_prepay_months_12 import (
        AppPlatformPricingPrepayMonths12,
    )
    from ..models.app_platform_pricing_prepay_months_24 import (
        AppPlatformPricingPrepayMonths24,
    )


T = TypeVar("T", bound="AppPlatformPricingPrepay")


@_attrs_define
class AppPlatformPricingPrepay:
    """
    Attributes:
        months12 (AppPlatformPricingPrepayMonths12):
        months24 (AppPlatformPricingPrepayMonths24):
    """

    months12: AppPlatformPricingPrepayMonths12
    months24: AppPlatformPricingPrepayMonths24
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        months12 = self.months12.to_dict()

        months24 = self.months24.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "months12": months12,
                "months24": months24,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.app_platform_pricing_prepay_months_12 import (
            AppPlatformPricingPrepayMonths12,
        )
        from ..models.app_platform_pricing_prepay_months_24 import (
            AppPlatformPricingPrepayMonths24,
        )

        d = dict(src_dict)
        months12 = AppPlatformPricingPrepayMonths12.from_dict(d.pop("months12"))

        months24 = AppPlatformPricingPrepayMonths24.from_dict(d.pop("months24"))

        app_platform_pricing_prepay = cls(
            months12=months12,
            months24=months24,
        )

        app_platform_pricing_prepay.additional_properties = d
        return app_platform_pricing_prepay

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
