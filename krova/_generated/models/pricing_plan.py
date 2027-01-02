from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.pricing_plan_limits import PricingPlanLimits


T = TypeVar("T", bound="PricingPlan")


@_attrs_define
class PricingPlan:
    """
    Attributes:
        included_usage_usd_per_month (float): The monthly credit the plan includes, in USD. It resets each month, unused
            credit is lost, and it is spent before the balance. A plan gives credit and features, never a Sandbox Pool and
            never a disk.
        limits (PricingPlanLimits): What the plan gives a space: the snapshot features. A plan sets no limit on how many
            Cubes run and no Cube size of its own: a Sandbox is sized by the Sandbox Pool (see `pool.perCubeMaxCap`) and a
            Cube with a monthly price is one of `cubeSizes`. `maxVcpus` and `maxRamMb` are the largest Cube any plan can
            run, the same on every plan. `maxDiskGb` is the per-Cube default disk (`100` GB) that a per-space override can
            raise up to the `500` GB per-workspace maximum. A null limit has no cap.
        name (str):
        price_usd_per_month (float):
        slug (str):
    """

    included_usage_usd_per_month: float
    limits: PricingPlanLimits
    name: str
    price_usd_per_month: float
    slug: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        included_usage_usd_per_month = self.included_usage_usd_per_month

        limits = self.limits.to_dict()

        name = self.name

        price_usd_per_month = self.price_usd_per_month

        slug = self.slug

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "includedUsageUsdPerMonth": included_usage_usd_per_month,
                "limits": limits,
                "name": name,
                "priceUsdPerMonth": price_usd_per_month,
                "slug": slug,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.pricing_plan_limits import PricingPlanLimits

        d = dict(src_dict)
        included_usage_usd_per_month = d.pop("includedUsageUsdPerMonth")

        limits = PricingPlanLimits.from_dict(d.pop("limits"))

        name = d.pop("name")

        price_usd_per_month = d.pop("priceUsdPerMonth")

        slug = d.pop("slug")

        pricing_plan = cls(
            included_usage_usd_per_month=included_usage_usd_per_month,
            limits=limits,
            name=name,
            price_usd_per_month=price_usd_per_month,
            slug=slug,
        )

        pricing_plan.additional_properties = d
        return pricing_plan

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
