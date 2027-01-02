from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="AppPlatformPricingSpendCap")


@_attrs_define
class AppPlatformPricingSpendCap:
    """
    Attributes:
        alerts_pct (list[int]):
        default_overage_usd (float):
        max_usd (float):
        min_usd (float):
        stop_notice_hours (float):
    """

    alerts_pct: list[int]
    default_overage_usd: float
    max_usd: float
    min_usd: float
    stop_notice_hours: float
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        alerts_pct = self.alerts_pct

        default_overage_usd = self.default_overage_usd

        max_usd = self.max_usd

        min_usd = self.min_usd

        stop_notice_hours = self.stop_notice_hours

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "alertsPct": alerts_pct,
                "defaultOverageUsd": default_overage_usd,
                "maxUsd": max_usd,
                "minUsd": min_usd,
                "stopNoticeHours": stop_notice_hours,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        alerts_pct = cast(list[int], d.pop("alertsPct"))

        default_overage_usd = d.pop("defaultOverageUsd")

        max_usd = d.pop("maxUsd")

        min_usd = d.pop("minUsd")

        stop_notice_hours = d.pop("stopNoticeHours")

        app_platform_pricing_spend_cap = cls(
            alerts_pct=alerts_pct,
            default_overage_usd=default_overage_usd,
            max_usd=max_usd,
            min_usd=min_usd,
            stop_notice_hours=stop_notice_hours,
        )

        app_platform_pricing_spend_cap.additional_properties = d
        return app_platform_pricing_spend_cap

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
