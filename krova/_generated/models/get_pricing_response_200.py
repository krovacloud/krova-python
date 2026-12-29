from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.cube_size_class import CubeSizeClass
    from ..models.get_pricing_response_200_app_platform import (
        GetPricingResponse200AppPlatform,
    )
    from ..models.get_pricing_response_200_rates import GetPricingResponse200Rates
    from ..models.pricing_plan import PricingPlan
    from ..models.pricing_pool import PricingPool
    from ..models.pricing_tier import PricingTier


T = TypeVar("T", bound="GetPricingResponse200")


@_attrs_define
class GetPricingResponse200:
    """
    Example:
        {'currency': 'USD', 'rates': {'vcpuPerHour': 0.0012, 'ramGbPerHour': 0.0026, 'diskGbPerHour': 6e-05}, 'tiers':
            [{'minVcpus': 1, 'maxVcpus': 2, 'multiplier': 1, 'label': 'Standard'}, {'minVcpus': 3, 'maxVcpus': 4,
            'multiplier': 0.95, 'label': 'Plus'}, {'minVcpus': 5, 'maxVcpus': 8, 'multiplier': 0.85, 'label': 'Pro'},
            {'minVcpus': 9, 'maxVcpus': None, 'multiplier': 0.8, 'label': 'Enterprise'}], 'plans': [{'slug': 'cube_lite',
            'name': 'Lite', 'priceUsdPerMonth': 5, 'includedUsageUsdPerMonth': 6, 'limits': {'maxVcpus': 16, 'maxRamMb':
            32768, 'maxDiskGb': 100, 'autoSnapshotCadenceHours': 24, 'maxManualSnapshotsPerCube': 5}}, {'slug':
            'cube_hobby', 'name': 'Hobby', 'priceUsdPerMonth': 9, 'includedUsageUsdPerMonth': 11, 'limits': {'maxVcpus': 16,
            'maxRamMb': 32768, 'maxDiskGb': 100, 'autoSnapshotCadenceHours': 12, 'maxManualSnapshotsPerCube': 15}}, {'slug':
            'cube_scale', 'name': 'Scale', 'priceUsdPerMonth': 29, 'includedUsageUsdPerMonth': 39, 'limits': {'maxVcpus':
            16, 'maxRamMb': 32768, 'maxDiskGb': 100, 'autoSnapshotCadenceHours': 6, 'maxManualSnapshotsPerCube': 30}},
            {'slug': 'cube_fleet', 'name': 'Fleet', 'priceUsdPerMonth': 99, 'includedUsageUsdPerMonth': 138, 'limits':
            {'maxVcpus': 16, 'maxRamMb': 32768, 'maxDiskGb': 100, 'autoSnapshotCadenceHours': 6,
            'maxManualSnapshotsPerCube': 100}}], 'pool': {'ramGbPerVcpu': 2, 'rates': {'vcpuPerMonth': 1.1, 'ramGbPerMonth':
            2.2, 'diskGbPerMonth': 0.05}, 'bounds': {'vcpu': {'min': 2, 'max': 100}, 'diskGb': {'min': 40, 'max': 400}},
            'perCubeMaxCap': {'vcpu': 16, 'ramGb': 32, 'diskGb': 60}, 'menu': [{'vcpu': 2, 'ramGb': 4, 'diskGb': 40,
            'monthlyPriceUsd': 13, 'perCubeMax': {'vcpu': 2, 'ramGb': 4, 'diskGb': 40}}, {'vcpu': 4, 'ramGb': 8, 'diskGb':
            80, 'monthlyPriceUsd': 26, 'perCubeMax': {'vcpu': 4, 'ramGb': 8, 'diskGb': 60}}, {'vcpu': 8, 'ramGb': 16,
            'diskGb': 160, 'monthlyPriceUsd': 52, 'perCubeMax': {'vcpu': 8, 'ramGb': 16, 'diskGb': 60}}, {'vcpu': 16,
            'ramGb': 32, 'diskGb': 320, 'monthlyPriceUsd': 104, 'perCubeMax': {'vcpu': 16, 'ramGb': 32, 'diskGb': 60}},
            {'vcpu': 32, 'ramGb': 64, 'diskGb': 400, 'monthlyPriceUsd': 196, 'perCubeMax': {'vcpu': 16, 'ramGb': 32,
            'diskGb': 60}}, {'vcpu': 64, 'ramGb': 128, 'diskGb': 400, 'monthlyPriceUsd': 372, 'perCubeMax': {'vcpu': 16,
            'ramGb': 32, 'diskGb': 60}}]}, 'cubeSizes': [{'vcpu': 1, 'ramGb': 1, 'diskGb': 20, 'monthlyPriceUsd': 3},
            {'vcpu': 1, 'ramGb': 2, 'diskGb': 40, 'monthlyPriceUsd': 6}, {'vcpu': 2, 'ramGb': 4, 'diskGb': 80,
            'monthlyPriceUsd': 12}, {'vcpu': 4, 'ramGb': 8, 'diskGb': 100, 'monthlyPriceUsd': 21}, {'vcpu': 8, 'ramGb': 16,
            'diskGb': 100, 'monthlyPriceUsd': 35}], 'note': "rates and tiers are the hourly prices of Cubes with billing
            legacy, which exist only in spaces that were already billing by the hour; the tier multiplier is applied to all
            of them. A Cube with billing pool is a Sandbox: it has no price of its own and draws on the space's Sandbox
            Pool, which is bought monthly by vCPU and GB of disk, with RAM fixed at the ramGbPerVcpu in pool (see pool.rates
            and pool.menu). A Cube with billing monthly has a flat monthly price in one of the five sizes in cubeSizes. A
            plan gives credit and features, never a pool. Every price is in US dollars."}

    Attributes:
        currency (str):
        rates (GetPricingResponse200Rates):
        tiers (list[PricingTier]):
        plans (list[PricingPlan]): The paid plans: Lite, Hobby, Scale and Fleet. A plan gives credit and features
            (snapshots and kept backups of deleted Cubes), never a pool and never a disk, and a space needs one to create or
            buy anything. The credit resets each month and unused credit is lost. A plan has no Cube size of its own: a
            Sandbox is limited by the Sandbox Pool (see `pool.perCubeMaxCap`) and a Cube with a monthly price is one of
            `cubeSizes`. `limits.maxVcpus` and `limits.maxRamMb` are the largest Cube any plan can run and are the same on
            every plan; no plan caps lower. The `tiers` above are the hourly volume tiers of `legacy` Cubes.
        pool (None | PricingPool): What a Sandbox Pool costs and how big it can be.
        cube_sizes (list[CubeSizeClass]): The five sizes a Cube with `billing: monthly` comes in, with the flat monthly
            price of each.
        note (str):
        app_platform (GetPricingResponse200AppPlatform | Unset): The app-platform single-plan price card.
    """

    currency: str
    rates: GetPricingResponse200Rates
    tiers: list[PricingTier]
    plans: list[PricingPlan]
    pool: None | PricingPool
    cube_sizes: list[CubeSizeClass]
    note: str
    app_platform: GetPricingResponse200AppPlatform | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.pricing_pool import PricingPool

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

        pool: dict[str, Any] | None
        if isinstance(self.pool, PricingPool):
            pool = self.pool.to_dict()
        else:
            pool = self.pool

        cube_sizes = []
        for cube_sizes_item_data in self.cube_sizes:
            cube_sizes_item = cube_sizes_item_data.to_dict()
            cube_sizes.append(cube_sizes_item)

        note = self.note

        app_platform: dict[str, Any] | Unset = UNSET
        if not isinstance(self.app_platform, Unset):
            app_platform = self.app_platform.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "currency": currency,
                "rates": rates,
                "tiers": tiers,
                "plans": plans,
                "pool": pool,
                "cubeSizes": cube_sizes,
                "note": note,
            }
        )
        if app_platform is not UNSET:
            field_dict["appPlatform"] = app_platform

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.cube_size_class import CubeSizeClass
        from ..models.get_pricing_response_200_app_platform import (
            GetPricingResponse200AppPlatform,
        )
        from ..models.get_pricing_response_200_rates import GetPricingResponse200Rates
        from ..models.pricing_plan import PricingPlan
        from ..models.pricing_pool import PricingPool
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

        def _parse_pool(data: object) -> None | PricingPool:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                pool_type_1 = PricingPool.from_dict(data)

                return pool_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(None | PricingPool, data)

        pool = _parse_pool(d.pop("pool"))

        cube_sizes = []
        _cube_sizes = d.pop("cubeSizes")
        for cube_sizes_item_data in _cube_sizes:
            cube_sizes_item = CubeSizeClass.from_dict(cube_sizes_item_data)

            cube_sizes.append(cube_sizes_item)

        note = d.pop("note")

        _app_platform = d.pop("appPlatform", UNSET)
        app_platform: GetPricingResponse200AppPlatform | Unset
        if isinstance(_app_platform, Unset):
            app_platform = UNSET
        else:
            app_platform = GetPricingResponse200AppPlatform.from_dict(_app_platform)

        get_pricing_response_200 = cls(
            currency=currency,
            rates=rates,
            tiers=tiers,
            plans=plans,
            pool=pool,
            cube_sizes=cube_sizes,
            note=note,
            app_platform=app_platform,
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
