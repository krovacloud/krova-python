from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.get_pricing_response_200_app_platform_plan_included import (
        GetPricingResponse200AppPlatformPlanIncluded,
    )


T = TypeVar("T", bound="GetPricingResponse200AppPlatformPlan")


@_attrs_define
class GetPricingResponse200AppPlatformPlan:
    """
    Attributes:
        base_usd_month (float):
        included (GetPricingResponse200AppPlatformPlanIncluded):
        running (str):
        always_on (bool):
        features (str):
        no_free_plan (bool):
    """

    base_usd_month: float
    included: GetPricingResponse200AppPlatformPlanIncluded
    running: str
    always_on: bool
    features: str
    no_free_plan: bool
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        base_usd_month = self.base_usd_month

        included = self.included.to_dict()

        running = self.running

        always_on = self.always_on

        features = self.features

        no_free_plan = self.no_free_plan

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "baseUsdMonth": base_usd_month,
                "included": included,
                "running": running,
                "alwaysOn": always_on,
                "features": features,
                "noFreePlan": no_free_plan,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_pricing_response_200_app_platform_plan_included import (
            GetPricingResponse200AppPlatformPlanIncluded,
        )

        d = dict(src_dict)
        base_usd_month = d.pop("baseUsdMonth")

        included = GetPricingResponse200AppPlatformPlanIncluded.from_dict(
            d.pop("included")
        )

        running = d.pop("running")

        always_on = d.pop("alwaysOn")

        features = d.pop("features")

        no_free_plan = d.pop("noFreePlan")

        get_pricing_response_200_app_platform_plan = cls(
            base_usd_month=base_usd_month,
            included=included,
            running=running,
            always_on=always_on,
            features=features,
            no_free_plan=no_free_plan,
        )

        get_pricing_response_200_app_platform_plan.additional_properties = d
        return get_pricing_response_200_app_platform_plan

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
