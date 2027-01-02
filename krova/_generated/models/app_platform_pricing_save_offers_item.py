from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="AppPlatformPricingSaveOffersItem")


@_attrs_define
class AppPlatformPricingSaveOffersItem:
    """
    Attributes:
        kind (str):
        months (int):
        off_pct (int):
        min_bill_usd (float | Unset):
    """

    kind: str
    months: int
    off_pct: int
    min_bill_usd: float | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        kind = self.kind

        months = self.months

        off_pct = self.off_pct

        min_bill_usd = self.min_bill_usd

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "kind": kind,
                "months": months,
                "offPct": off_pct,
            }
        )
        if min_bill_usd is not UNSET:
            field_dict["minBillUsd"] = min_bill_usd

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        kind = d.pop("kind")

        months = d.pop("months")

        off_pct = d.pop("offPct")

        min_bill_usd = d.pop("minBillUsd", UNSET)

        app_platform_pricing_save_offers_item = cls(
            kind=kind,
            months=months,
            off_pct=off_pct,
            min_bill_usd=min_bill_usd,
        )

        app_platform_pricing_save_offers_item.additional_properties = d
        return app_platform_pricing_save_offers_item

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
