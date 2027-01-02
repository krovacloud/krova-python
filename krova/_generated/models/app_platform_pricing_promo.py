from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="AppPlatformPricingPromo")


@_attrs_define
class AppPlatformPricingPromo:
    """
    Attributes:
        active (bool):
        card_required (bool):
        first_month_only (bool):
        first_month_usd (float):
        one_per_customer (bool):
        price_shown_at_checkout (bool):
        then_usd_month (float):
    """

    active: bool
    card_required: bool
    first_month_only: bool
    first_month_usd: float
    one_per_customer: bool
    price_shown_at_checkout: bool
    then_usd_month: float
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        active = self.active

        card_required = self.card_required

        first_month_only = self.first_month_only

        first_month_usd = self.first_month_usd

        one_per_customer = self.one_per_customer

        price_shown_at_checkout = self.price_shown_at_checkout

        then_usd_month = self.then_usd_month

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "active": active,
                "cardRequired": card_required,
                "firstMonthOnly": first_month_only,
                "firstMonthUsd": first_month_usd,
                "onePerCustomer": one_per_customer,
                "priceShownAtCheckout": price_shown_at_checkout,
                "thenUsdMonth": then_usd_month,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        active = d.pop("active")

        card_required = d.pop("cardRequired")

        first_month_only = d.pop("firstMonthOnly")

        first_month_usd = d.pop("firstMonthUsd")

        one_per_customer = d.pop("onePerCustomer")

        price_shown_at_checkout = d.pop("priceShownAtCheckout")

        then_usd_month = d.pop("thenUsdMonth")

        app_platform_pricing_promo = cls(
            active=active,
            card_required=card_required,
            first_month_only=first_month_only,
            first_month_usd=first_month_usd,
            one_per_customer=one_per_customer,
            price_shown_at_checkout=price_shown_at_checkout,
            then_usd_month=then_usd_month,
        )

        app_platform_pricing_promo.additional_properties = d
        return app_platform_pricing_promo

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
