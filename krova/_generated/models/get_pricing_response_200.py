from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.get_pricing_response_200_rates import GetPricingResponse200Rates
    from ..models.pricing_plan import PricingPlan
    from ..models.pricing_tier import PricingTier


T = TypeVar("T", bound="GetPricingResponse200")


@_attrs_define
class GetPricingResponse200:
    """
    Example:
        {'currency': 'USD', 'rates': {'vcpuPerHour': 0.0012, 'ramGbPerHour': 0.0026, 'diskGbPerHour': 6e-05}, 'tiers':
            [{'minVcpus': 1, 'maxVcpus': 2, 'multiplier': 1, 'label': 'Standard'}, {'minVcpus': 3, 'maxVcpus': 4,
            'multiplier': 0.95, 'label': 'Plus'}, {'minVcpus': 5, 'maxVcpus': 8, 'multiplier': 0.85, 'label': 'Pro'},
            {'minVcpus': 9, 'maxVcpus': None, 'multiplier': 0.8, 'label': 'Enterprise'}], 'plans': [{'slug': 'cube_free',
            'name': 'Free', 'priceUsdPerMonth': 0, 'includedUsageUsdPerMonth': 0, 'limits': {'maxConcurrentCubes': 2,
            'maxVcpus': 1, 'maxRamMb': 2048, 'maxDiskGb': 100, 'autoSnapshotCadenceHours': None,
            'maxManualSnapshotsPerCube': 0}}, {'slug': 'cube_lite', 'name': 'Lite', 'priceUsdPerMonth': 5,
            'includedUsageUsdPerMonth': 6, 'limits': {'maxConcurrentCubes': 5, 'maxVcpus': 2, 'maxRamMb': 4096, 'maxDiskGb':
            100, 'autoSnapshotCadenceHours': 24, 'maxManualSnapshotsPerCube': 5}}, {'slug': 'cube_hobby', 'name': 'Hobby',
            'priceUsdPerMonth': 9, 'includedUsageUsdPerMonth': 11, 'limits': {'maxConcurrentCubes': 30, 'maxVcpus': 4,
            'maxRamMb': 8192, 'maxDiskGb': 100, 'autoSnapshotCadenceHours': 12, 'maxManualSnapshotsPerCube': 15}}, {'slug':
            'cube_scale', 'name': 'Scale', 'priceUsdPerMonth': 29, 'includedUsageUsdPerMonth': 39, 'limits':
            {'maxConcurrentCubes': 150, 'maxVcpus': 8, 'maxRamMb': 16384, 'maxDiskGb': 100, 'autoSnapshotCadenceHours': 6,
            'maxManualSnapshotsPerCube': 30}}, {'slug': 'cube_fleet', 'name': 'Fleet', 'priceUsdPerMonth': 99,
            'includedUsageUsdPerMonth': 138, 'limits': {'maxConcurrentCubes': 500, 'maxVcpus': 16, 'maxRamMb': 32768,
            'maxDiskGb': 100, 'autoSnapshotCadenceHours': 6, 'maxManualSnapshotsPerCube': 100}}], 'note': 'Tier multiplier
            is applied to all rates. Running Cubes pay vCPU + RAM + disk per hour; stopped Cubes pay only diskGbPerHour ×
            diskLimitGb × tierMultiplier per hour (vCPU + RAM are not charged while stopped). Every allocated GB of RAM and
            disk is billed — Krova Cloud sells 1:1 with host resources and does not oversell RAM or disk.'}

    Attributes:
        currency (str):
        rates (GetPricingResponse200Rates):
        tiers (list[PricingTier]):
        plans (list[PricingPlan]): The Cube plans. A plan sets limits and a usage credit, and doesn't include any
            servers. Free has no plan fee and a one-time $5 welcome credit. Lite, Hobby, Scale and Fleet add a usage credit
            each month. Maximum disk is 100 GB per Cube on every plan; ask support to raise it for a space. The Free plan
            has no snapshots and doesn't keep backups of deleted Cubes. Cubes are billed by the second, with a 60-second
            minimum each time a Cube starts. Empty until the plans are available. The `tiers` above are unchanged.
        note (str):
    """

    currency: str
    rates: GetPricingResponse200Rates
    tiers: list[PricingTier]
    plans: list[PricingPlan]
    note: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        currency = self.currency

        rates = self.rates.to_dict()

        tiers = []
        for tiers_item_data in self.tiers:
            tiers_item = tiers_item_data.to_dict()
            tiers.append(tiers_item)

        plans = []
        for plans_item_data in self.plans:
            plans_item = plans_item_data.to_dict()
            plans.append(plans_item)

        note = self.note

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "currency": currency,
                "rates": rates,
                "tiers": tiers,
                "plans": plans,
                "note": note,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_pricing_response_200_rates import GetPricingResponse200Rates
        from ..models.pricing_plan import PricingPlan
        from ..models.pricing_tier import PricingTier

        d = dict(src_dict)
        currency = d.pop("currency")

        rates = GetPricingResponse200Rates.from_dict(d.pop("rates"))

        tiers = []
        _tiers = d.pop("tiers")
        for tiers_item_data in _tiers:
            tiers_item = PricingTier.from_dict(tiers_item_data)

            tiers.append(tiers_item)

        plans = []
        _plans = d.pop("plans")
        for plans_item_data in _plans:
            plans_item = PricingPlan.from_dict(plans_item_data)

            plans.append(plans_item)

        note = d.pop("note")

        get_pricing_response_200 = cls(
            currency=currency,
            rates=rates,
            tiers=tiers,
            plans=plans,
            note=note,
        )

        get_pricing_response_200.additional_properties = d
        return get_pricing_response_200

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
