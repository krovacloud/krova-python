from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="GetPricingResponse200AppPlatformSpendCap")


@_attrs_define
class GetPricingResponse200AppPlatformSpendCap:
    """
    Attributes:
        default_overage_usd (float | Unset):
        min_usd (float | Unset):
        max_usd (float | Unset):
        alerts_pct (list[float] | Unset):
        stop_notice_hours (float | Unset):
    """

    default_overage_usd: float | Unset = UNSET
    min_usd: float | Unset = UNSET
    max_usd: float | Unset = UNSET
    alerts_pct: list[float] | Unset = UNSET
    stop_notice_hours: float | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        default_overage_usd = self.default_overage_usd

        min_usd = self.min_usd

        max_usd = self.max_usd

        alerts_pct: list[float] | Unset = UNSET
        if not isinstance(self.alerts_pct, Unset):
            alerts_pct = self.alerts_pct

        stop_notice_hours = self.stop_notice_hours

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if default_overage_usd is not UNSET:
            field_dict["defaultOverageUsd"] = default_overage_usd
        if min_usd is not UNSET:
            field_dict["minUsd"] = min_usd
        if max_usd is not UNSET:
            field_dict["maxUsd"] = max_usd
        if alerts_pct is not UNSET:
            field_dict["alertsPct"] = alerts_pct
        if stop_notice_hours is not UNSET:
            field_dict["stopNoticeHours"] = stop_notice_hours

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        default_overage_usd = d.pop("defaultOverageUsd", UNSET)

        min_usd = d.pop("minUsd", UNSET)

        max_usd = d.pop("maxUsd", UNSET)

        alerts_pct = cast(list[float], d.pop("alertsPct", UNSET))

        stop_notice_hours = d.pop("stopNoticeHours", UNSET)

        get_pricing_response_200_app_platform_spend_cap = cls(
            default_overage_usd=default_overage_usd,
            min_usd=min_usd,
            max_usd=max_usd,
            alerts_pct=alerts_pct,
            stop_notice_hours=stop_notice_hours,
        )

        get_pricing_response_200_app_platform_spend_cap.additional_properties = d
        return get_pricing_response_200_app_platform_spend_cap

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
