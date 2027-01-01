from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.app_platform_pricing_plan_included import (
        AppPlatformPricingPlanIncluded,
    )


T = TypeVar("T", bound="AppPlatformPricingPlan")


@_attrs_define
class AppPlatformPricingPlan:
    """
    Attributes:
        always_on (bool):
        base_usd_month (float):
        features (str):
        included (AppPlatformPricingPlanIncluded):
        no_free_plan (bool):
        running (str):
    """

    always_on: bool
    base_usd_month: float
    features: str
    included: AppPlatformPricingPlanIncluded
    no_free_plan: bool
    running: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        always_on = self.always_on

        base_usd_month = self.base_usd_month

        features = self.features

        included = self.included.to_dict()

        no_free_plan = self.no_free_plan

        running = self.running

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "alwaysOn": always_on,
                "baseUsdMonth": base_usd_month,
                "features": features,
                "included": included,
                "noFreePlan": no_free_plan,
                "running": running,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.app_platform_pricing_plan_included import (
            AppPlatformPricingPlanIncluded,
        )

        d = dict(src_dict)
        always_on = d.pop("alwaysOn")

        base_usd_month = d.pop("baseUsdMonth")

        features = d.pop("features")

        included = AppPlatformPricingPlanIncluded.from_dict(d.pop("included"))

        no_free_plan = d.pop("noFreePlan")

        running = d.pop("running")

        app_platform_pricing_plan = cls(
            always_on=always_on,
            base_usd_month=base_usd_month,
            features=features,
            included=included,
            no_free_plan=no_free_plan,
            running=running,
        )

        app_platform_pricing_plan.additional_properties = d
        return app_platform_pricing_plan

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
