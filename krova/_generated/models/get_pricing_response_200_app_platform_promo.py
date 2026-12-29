from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="GetPricingResponse200AppPlatformPromo")


@_attrs_define
class GetPricingResponse200AppPlatformPromo:
    """
    Attributes:
        active (bool | Unset):
        first_month_usd (float | Unset):
        then_usd_month (float | Unset):
        first_month_only (bool | Unset):
        card_required (bool | Unset):
        one_per_customer (bool | Unset):
        price_shown_at_checkout (bool | Unset):
    """

    active: bool | Unset = UNSET
    first_month_usd: float | Unset = UNSET
    then_usd_month: float | Unset = UNSET
    first_month_only: bool | Unset = UNSET
    card_required: bool | Unset = UNSET
    one_per_customer: bool | Unset = UNSET
    price_shown_at_checkout: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        active = self.active

        first_month_usd = self.first_month_usd

        then_usd_month = self.then_usd_month

        first_month_only = self.first_month_only

        card_required = self.card_required

        one_per_customer = self.one_per_customer

        price_shown_at_checkout = self.price_shown_at_checkout

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if active is not UNSET:
            field_dict["active"] = active
        if first_month_usd is not UNSET:
            field_dict["firstMonthUsd"] = first_month_usd
        if then_usd_month is not UNSET:
            field_dict["thenUsdMonth"] = then_usd_month
        if first_month_only is not UNSET:
            field_dict["firstMonthOnly"] = first_month_only
        if card_required is not UNSET:
            field_dict["cardRequired"] = card_required
        if one_per_customer is not UNSET:
            field_dict["onePerCustomer"] = one_per_customer
        if price_shown_at_checkout is not UNSET:
            field_dict["priceShownAtCheckout"] = price_shown_at_checkout

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        active = d.pop("active", UNSET)

        first_month_usd = d.pop("firstMonthUsd", UNSET)

        then_usd_month = d.pop("thenUsdMonth", UNSET)

        first_month_only = d.pop("firstMonthOnly", UNSET)

        card_required = d.pop("cardRequired", UNSET)

        one_per_customer = d.pop("onePerCustomer", UNSET)

        price_shown_at_checkout = d.pop("priceShownAtCheckout", UNSET)

        get_pricing_response_200_app_platform_promo = cls(
            active=active,
            first_month_usd=first_month_usd,
            then_usd_month=then_usd_month,
            first_month_only=first_month_only,
            card_required=card_required,
            one_per_customer=one_per_customer,
            price_shown_at_checkout=price_shown_at_checkout,
        )

        get_pricing_response_200_app_platform_promo.additional_properties = d
        return get_pricing_response_200_app_platform_promo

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
