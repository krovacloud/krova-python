from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

T = TypeVar("T", bound="SpacePlanType0")


@_attrs_define
class SpacePlanType0:
    """The space's Cube plan, or null when it is not on one. `tier` is unchanged and still the plan slug.

    Attributes:
        current_period_end (datetime.datetime | None): When the paid period ends. Null when the plan has no paid period
            running.
        included_usage_remaining_usd (float | None): USD of plan credit left to use now. A Sandbox Pool, a Cube or a
            backup charge draws on it before the balance (the plan fee does not). Null unless the caller is an owner or
            holds billing.view, the same as the balance.
        included_usage_usd (float): USD of plan credit the plan includes each month (the field keeps its older name). It
            resets each month, unused credit is lost, and it does not roll over.
        slug (str): The plan's slug.
    """

    current_period_end: datetime.datetime | None
    included_usage_remaining_usd: float | None
    included_usage_usd: float
    slug: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        current_period_end: None | str
        if isinstance(self.current_period_end, datetime.datetime):
            current_period_end = self.current_period_end.isoformat()
        else:
            current_period_end = self.current_period_end

        included_usage_remaining_usd: float | None
        included_usage_remaining_usd = self.included_usage_remaining_usd

        included_usage_usd = self.included_usage_usd

        slug = self.slug

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "currentPeriodEnd": current_period_end,
                "includedUsageRemainingUsd": included_usage_remaining_usd,
                "includedUsageUsd": included_usage_usd,
                "slug": slug,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)

        def _parse_current_period_end(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                current_period_end_type_0 = isoparse(data)

                return current_period_end_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        current_period_end = _parse_current_period_end(d.pop("currentPeriodEnd"))

        def _parse_included_usage_remaining_usd(data: object) -> float | None:
            if data is None:
                return data
            return cast(float | None, data)

        included_usage_remaining_usd = _parse_included_usage_remaining_usd(
            d.pop("includedUsageRemainingUsd")
        )

        included_usage_usd = d.pop("includedUsageUsd")

        slug = d.pop("slug")

        space_plan_type_0 = cls(
            current_period_end=current_period_end,
            included_usage_remaining_usd=included_usage_remaining_usd,
            included_usage_usd=included_usage_usd,
            slug=slug,
        )

        space_plan_type_0.additional_properties = d
        return space_plan_type_0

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
