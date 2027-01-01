from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.app_platform_pricing_auto_scaling import AppPlatformPricingAutoScaling
    from ..models.app_platform_pricing_ceilings import AppPlatformPricingCeilings
    from ..models.app_platform_pricing_included import AppPlatformPricingIncluded
    from ..models.app_platform_pricing_overage import AppPlatformPricingOverage
    from ..models.app_platform_pricing_plan import AppPlatformPricingPlan
    from ..models.app_platform_pricing_prepay import AppPlatformPricingPrepay
    from ..models.app_platform_pricing_promo import AppPlatformPricingPromo
    from ..models.app_platform_pricing_save_offers_item import (
        AppPlatformPricingSaveOffersItem,
    )
    from ..models.app_platform_pricing_spend_cap import AppPlatformPricingSpendCap


T = TypeVar("T", bound="AppPlatformPricing")


@_attrs_define
class AppPlatformPricing:
    """Krova Apps single-plan pricing: the $5 base block, hourly overage above it, prepay, promo, auto-scaling settings,
    ceilings, spend cap and rate version. ceilings.vcpu and ceilings.ramGb are configuration and hardware upper bounds;
    ceilings.diskGb is the hard maximum disk allowance per workspace: 500 GB, never more.

        Example:
            {'autoScaling': {'bootCeilingVcpus': 16, 'customerControl': 'usage_based_scaling_switch_and_spend_cap_only',
                'diskShrinkEnabled': False, 'diskShrinkNote': 'disk only grows; shrink is not enabled yet', 'enabledByDefault':
                False, 'noManualResize': True, 'ramShrinkEnabled': False, 'ramShrinkNote': 'off until tested; then once daily in
                the 02:00–05:00 UTC window', 'restartCopy': 'brief restart; about 30–60 seconds until apps serve (estimated;
                measured before launch)', 'steps': {'diskGb': [5, 10], 'ramGb': [1, 2], 'vcpu': [1, 2]}}, 'ceilings': {'diskGb':
                500, 'ramGb': 128, 'vcpu': 32}, 'formula': '$5 + 730×[0.0043·max(vCPU−1,0) + 0.0017·max(RAM−2,0) +
                0.0002·max(disk−10,0)]', 'included': {'buildMinutes': 15, 'buildsPerApp': 1, 'buildsPerWorkspace': 3},
                'overage': {'carryForwardUsd': 0.5, 'diskGbPerHour': 0.0002, 'ramGbPerHour': 0.0017, 'usageBasedScalingDefault':
                False, 'vcpuPerHour': 0.0043}, 'plan': {'alwaysOn': True, 'baseUsdMonth': 5, 'features': 'all', 'included':
                {'diskGb': 10, 'ramGb': 2, 'vcpu': 1}, 'noFreePlan': True, 'running': '24/7'}, 'prepay': {'months12':
                {'appliesTo': 'base_block_only', 'entryUsd': 50, 'multiplier': 0.8333}, 'months24': {'appliesTo':
                'base_block_only', 'entryUsd': 95, 'multiplier': 0.7917}}, 'promo': {'active': True, 'cardRequired': True,
                'firstMonthOnly': True, 'firstMonthUsd': 1, 'onePerCustomer': True, 'priceShownAtCheckout': True,
                'thenUsdMonth': 5}, 'ratesVersion': 'v2', 'saveOffers': [{'kind': 'half_2', 'months': 2, 'offPct': 50}, {'kind':
                'heavy_40_3', 'minBillUsd': 12.5, 'months': 3, 'offPct': 40}], 'spendCap': {'alertsPct': [50, 80, 100],
                'defaultOverageUsd': 25, 'maxUsd': 1000, 'minUsd': 0, 'stopNoticeHours': 24}}

        Attributes:
            auto_scaling (AppPlatformPricingAutoScaling):
            ceilings (AppPlatformPricingCeilings): Configuration/hardware bounds for vcpu and ramGb, not guaranteed sellable
                capacity; diskGb is the hard maximum disk allowance per workspace: 500 GB, never more.
            formula (str):
            included (AppPlatformPricingIncluded):
            overage (AppPlatformPricingOverage):
            plan (AppPlatformPricingPlan):
            prepay (AppPlatformPricingPrepay):
            promo (AppPlatformPricingPromo):
            rates_version (str):
            save_offers (list[AppPlatformPricingSaveOffersItem]):
            spend_cap (AppPlatformPricingSpendCap):
    """

    auto_scaling: AppPlatformPricingAutoScaling
    ceilings: AppPlatformPricingCeilings
    formula: str
    included: AppPlatformPricingIncluded
    overage: AppPlatformPricingOverage
    plan: AppPlatformPricingPlan
    prepay: AppPlatformPricingPrepay
    promo: AppPlatformPricingPromo
    rates_version: str
    save_offers: list[AppPlatformPricingSaveOffersItem]
    spend_cap: AppPlatformPricingSpendCap
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        auto_scaling = self.auto_scaling.to_dict()

        ceilings = self.ceilings.to_dict()

        formula = self.formula

        included = self.included.to_dict()

        overage = self.overage.to_dict()

        plan = self.plan.to_dict()

        prepay = self.prepay.to_dict()

        promo = self.promo.to_dict()

        rates_version = self.rates_version

        save_offers = []
        for save_offers_item_data in self.save_offers:
            save_offers_item = save_offers_item_data.to_dict()
            save_offers.append(save_offers_item)

        spend_cap = self.spend_cap.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "autoScaling": auto_scaling,
                "ceilings": ceilings,
                "formula": formula,
                "included": included,
                "overage": overage,
                "plan": plan,
                "prepay": prepay,
                "promo": promo,
                "ratesVersion": rates_version,
                "saveOffers": save_offers,
                "spendCap": spend_cap,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.app_platform_pricing_auto_scaling import (
            AppPlatformPricingAutoScaling,
        )
        from ..models.app_platform_pricing_ceilings import AppPlatformPricingCeilings
        from ..models.app_platform_pricing_included import AppPlatformPricingIncluded
        from ..models.app_platform_pricing_overage import AppPlatformPricingOverage
        from ..models.app_platform_pricing_plan import AppPlatformPricingPlan
        from ..models.app_platform_pricing_prepay import AppPlatformPricingPrepay
        from ..models.app_platform_pricing_promo import AppPlatformPricingPromo
        from ..models.app_platform_pricing_save_offers_item import (
            AppPlatformPricingSaveOffersItem,
        )
        from ..models.app_platform_pricing_spend_cap import AppPlatformPricingSpendCap

        d = dict(src_dict)
        auto_scaling = AppPlatformPricingAutoScaling.from_dict(d.pop("autoScaling"))

        ceilings = AppPlatformPricingCeilings.from_dict(d.pop("ceilings"))

        formula = d.pop("formula")

        included = AppPlatformPricingIncluded.from_dict(d.pop("included"))

        overage = AppPlatformPricingOverage.from_dict(d.pop("overage"))

        plan = AppPlatformPricingPlan.from_dict(d.pop("plan"))

        prepay = AppPlatformPricingPrepay.from_dict(d.pop("prepay"))

        promo = AppPlatformPricingPromo.from_dict(d.pop("promo"))

        rates_version = d.pop("ratesVersion")

        save_offers = []
        _save_offers = d.pop("saveOffers")
        for save_offers_item_data in _save_offers:
            save_offers_item = AppPlatformPricingSaveOffersItem.from_dict(
                save_offers_item_data
            )

            save_offers.append(save_offers_item)

        spend_cap = AppPlatformPricingSpendCap.from_dict(d.pop("spendCap"))

        app_platform_pricing = cls(
            auto_scaling=auto_scaling,
            ceilings=ceilings,
            formula=formula,
            included=included,
            overage=overage,
            plan=plan,
            prepay=prepay,
            promo=promo,
            rates_version=rates_version,
            save_offers=save_offers,
            spend_cap=spend_cap,
        )

        app_platform_pricing.additional_properties = d
        return app_platform_pricing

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
