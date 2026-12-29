from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.get_pricing_response_200_app_platform_auto_scaling import (
        GetPricingResponse200AppPlatformAutoScaling,
    )
    from ..models.get_pricing_response_200_app_platform_ceilings import (
        GetPricingResponse200AppPlatformCeilings,
    )
    from ..models.get_pricing_response_200_app_platform_included import (
        GetPricingResponse200AppPlatformIncluded,
    )
    from ..models.get_pricing_response_200_app_platform_overage import (
        GetPricingResponse200AppPlatformOverage,
    )
    from ..models.get_pricing_response_200_app_platform_plan import (
        GetPricingResponse200AppPlatformPlan,
    )
    from ..models.get_pricing_response_200_app_platform_prepay import (
        GetPricingResponse200AppPlatformPrepay,
    )
    from ..models.get_pricing_response_200_app_platform_promo import (
        GetPricingResponse200AppPlatformPromo,
    )
    from ..models.get_pricing_response_200_app_platform_save_offers_item import (
        GetPricingResponse200AppPlatformSaveOffersItem,
    )
    from ..models.get_pricing_response_200_app_platform_spend_cap import (
        GetPricingResponse200AppPlatformSpendCap,
    )


T = TypeVar("T", bound="GetPricingResponse200AppPlatform")


@_attrs_define
class GetPricingResponse200AppPlatform:
    """The app-platform single-plan price card.

    Attributes:
        plan (GetPricingResponse200AppPlatformPlan):
        overage (GetPricingResponse200AppPlatformOverage):
        formula (str):
        prepay (GetPricingResponse200AppPlatformPrepay):
        promo (GetPricingResponse200AppPlatformPromo):
        save_offers (list[GetPricingResponse200AppPlatformSaveOffersItem]):
        ceilings (GetPricingResponse200AppPlatformCeilings):
        included (GetPricingResponse200AppPlatformIncluded):
        spend_cap (GetPricingResponse200AppPlatformSpendCap):
        rates_version (str):
        auto_scaling (GetPricingResponse200AppPlatformAutoScaling | Unset):
    """

    plan: GetPricingResponse200AppPlatformPlan
    overage: GetPricingResponse200AppPlatformOverage
    formula: str
    prepay: GetPricingResponse200AppPlatformPrepay
    promo: GetPricingResponse200AppPlatformPromo
    save_offers: list[GetPricingResponse200AppPlatformSaveOffersItem]
    ceilings: GetPricingResponse200AppPlatformCeilings
    included: GetPricingResponse200AppPlatformIncluded
    spend_cap: GetPricingResponse200AppPlatformSpendCap
    rates_version: str
    auto_scaling: GetPricingResponse200AppPlatformAutoScaling | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        plan = self.plan.to_dict()

        overage = self.overage.to_dict()

        formula = self.formula

        prepay = self.prepay.to_dict()

        promo = self.promo.to_dict()

        save_offers = []
        for save_offers_item_data in self.save_offers:
            save_offers_item = save_offers_item_data.to_dict()
            save_offers.append(save_offers_item)

        ceilings = self.ceilings.to_dict()

        included = self.included.to_dict()

        spend_cap = self.spend_cap.to_dict()

        rates_version = self.rates_version

        auto_scaling: dict[str, Any] | Unset = UNSET
        if not isinstance(self.auto_scaling, Unset):
            auto_scaling = self.auto_scaling.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "plan": plan,
                "overage": overage,
                "formula": formula,
                "prepay": prepay,
                "promo": promo,
                "saveOffers": save_offers,
                "ceilings": ceilings,
                "included": included,
                "spendCap": spend_cap,
                "ratesVersion": rates_version,
            }
        )
        if auto_scaling is not UNSET:
            field_dict["autoScaling"] = auto_scaling

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_pricing_response_200_app_platform_auto_scaling import (
            GetPricingResponse200AppPlatformAutoScaling,
        )
        from ..models.get_pricing_response_200_app_platform_ceilings import (
            GetPricingResponse200AppPlatformCeilings,
        )
        from ..models.get_pricing_response_200_app_platform_included import (
            GetPricingResponse200AppPlatformIncluded,
        )
        from ..models.get_pricing_response_200_app_platform_overage import (
            GetPricingResponse200AppPlatformOverage,
        )
        from ..models.get_pricing_response_200_app_platform_plan import (
            GetPricingResponse200AppPlatformPlan,
        )
        from ..models.get_pricing_response_200_app_platform_prepay import (
            GetPricingResponse200AppPlatformPrepay,
        )
        from ..models.get_pricing_response_200_app_platform_promo import (
            GetPricingResponse200AppPlatformPromo,
        )
        from ..models.get_pricing_response_200_app_platform_save_offers_item import (
            GetPricingResponse200AppPlatformSaveOffersItem,
        )
        from ..models.get_pricing_response_200_app_platform_spend_cap import (
            GetPricingResponse200AppPlatformSpendCap,
        )

        d = dict(src_dict)
        plan = GetPricingResponse200AppPlatformPlan.from_dict(d.pop("plan"))

        overage = GetPricingResponse200AppPlatformOverage.from_dict(d.pop("overage"))

        formula = d.pop("formula")

        prepay = GetPricingResponse200AppPlatformPrepay.from_dict(d.pop("prepay"))

        promo = GetPricingResponse200AppPlatformPromo.from_dict(d.pop("promo"))

        save_offers = []
        _save_offers = d.pop("saveOffers")
        for save_offers_item_data in _save_offers:
            save_offers_item = GetPricingResponse200AppPlatformSaveOffersItem.from_dict(
                save_offers_item_data
            )

            save_offers.append(save_offers_item)

        ceilings = GetPricingResponse200AppPlatformCeilings.from_dict(d.pop("ceilings"))

        included = GetPricingResponse200AppPlatformIncluded.from_dict(d.pop("included"))

        spend_cap = GetPricingResponse200AppPlatformSpendCap.from_dict(
            d.pop("spendCap")
        )

        rates_version = d.pop("ratesVersion")

        _auto_scaling = d.pop("autoScaling", UNSET)
        auto_scaling: GetPricingResponse200AppPlatformAutoScaling | Unset
        if isinstance(_auto_scaling, Unset):
            auto_scaling = UNSET
        else:
            auto_scaling = GetPricingResponse200AppPlatformAutoScaling.from_dict(
                _auto_scaling
            )

        get_pricing_response_200_app_platform = cls(
            plan=plan,
            overage=overage,
            formula=formula,
            prepay=prepay,
            promo=promo,
            save_offers=save_offers,
            ceilings=ceilings,
            included=included,
            spend_cap=spend_cap,
            rates_version=rates_version,
            auto_scaling=auto_scaling,
        )

        get_pricing_response_200_app_platform.additional_properties = d
        return get_pricing_response_200_app_platform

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
