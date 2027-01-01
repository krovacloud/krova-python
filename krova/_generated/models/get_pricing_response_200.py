from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.app_platform_pricing import AppPlatformPricing
    from ..models.cube_size_class import CubeSizeClass
    from ..models.get_pricing_response_200_rates import GetPricingResponse200Rates
    from ..models.pricing_plan import PricingPlan
    from ..models.pricing_pool import PricingPool
    from ..models.pricing_tier import PricingTier


T = TypeVar("T", bound="GetPricingResponse200")


@_attrs_define
class GetPricingResponse200:
    """
    Example:
        {'appPlatform': {'autoScaling': {'bootCeilingVcpus': 16, 'customerControl':
            'usage_based_scaling_switch_and_spend_cap_only', 'diskShrinkEnabled': False, 'diskShrinkNote': 'disk only grows;
            shrink is not enabled yet', 'enabledByDefault': False, 'noManualResize': True, 'ramShrinkEnabled': False,
            'ramShrinkNote': 'off until tested; then once daily in the 02:00–05:00 UTC window', 'restartCopy': 'brief
            restart; about 30–60 seconds until apps serve (estimated; measured before launch)', 'steps': {'diskGb': [5, 10],
            'ramGb': [1, 2], 'vcpu': [1, 2]}}, 'ceilings': {'diskGb': 500, 'ramGb': 128, 'vcpu': 32}, 'formula': '$5 +
            730×[0.0043·max(vCPU−1,0) + 0.0017·max(RAM−2,0) + 0.0002·max(disk−10,0)]', 'included': {'buildMinutes': 15,
            'buildsPerApp': 1, 'buildsPerWorkspace': 3}, 'overage': {'carryForwardUsd': 0.5, 'diskGbPerHour': 0.0002,
            'ramGbPerHour': 0.0017, 'usageBasedScalingDefault': False, 'vcpuPerHour': 0.0043}, 'plan': {'alwaysOn': True,
            'baseUsdMonth': 5, 'features': 'all', 'included': {'diskGb': 10, 'ramGb': 2, 'vcpu': 1}, 'noFreePlan': True,
            'running': '24/7'}, 'prepay': {'months12': {'appliesTo': 'base_block_only', 'entryUsd': 50, 'multiplier':
            0.8333}, 'months24': {'appliesTo': 'base_block_only', 'entryUsd': 95, 'multiplier': 0.7917}}, 'promo':
            {'active': True, 'cardRequired': True, 'firstMonthOnly': True, 'firstMonthUsd': 1, 'onePerCustomer': True,
            'priceShownAtCheckout': True, 'thenUsdMonth': 5}, 'ratesVersion': 'v2', 'saveOffers': [{'kind': 'half_2',
            'months': 2, 'offPct': 50}, {'kind': 'heavy_40_3', 'minBillUsd': 12.5, 'months': 3, 'offPct': 40}], 'spendCap':
            {'alertsPct': [50, 80, 100], 'defaultOverageUsd': 25, 'maxUsd': 1000, 'minUsd': 0, 'stopNoticeHours': 24}},
            'cubeSizes': [{'diskGb': 20, 'monthlyPriceUsd': 3, 'ramGb': 1, 'vcpu': 1}, {'diskGb': 40, 'monthlyPriceUsd': 6,
            'ramGb': 2, 'vcpu': 1}, {'diskGb': 80, 'monthlyPriceUsd': 12, 'ramGb': 4, 'vcpu': 2}, {'diskGb': 100,
            'monthlyPriceUsd': 21, 'ramGb': 8, 'vcpu': 4}, {'diskGb': 100, 'monthlyPriceUsd': 35, 'ramGb': 16, 'vcpu': 8}],
            'currency': 'USD', 'note': "rates and tiers are the hourly prices of Cubes with billing legacy, which exist only
            in spaces that were already billing by the hour; the tier multiplier is applied to all of them. A Cube with
            billing pool is a Sandbox: it has no price of its own and draws on the space's Sandbox Pool, which is bought
            monthly by vCPU and GB of disk, with RAM fixed at the ramGbPerVcpu in pool (see pool.rates and pool.menu). A
            Cube with billing monthly has a flat monthly price in one of the five sizes in cubeSizes. A plan gives credit
            and features, never a pool. Every price is in US dollars.", 'plans': [{'includedUsageUsdPerMonth': 6, 'limits':
            {'autoSnapshotCadenceHours': 24, 'maxDiskGb': 100, 'maxManualSnapshotsPerCube': 5, 'maxRamMb': 32768,
            'maxVcpus': 16}, 'name': 'Lite', 'priceUsdPerMonth': 5, 'slug': 'cube_lite'}, {'includedUsageUsdPerMonth': 11,
            'limits': {'autoSnapshotCadenceHours': 12, 'maxDiskGb': 100, 'maxManualSnapshotsPerCube': 15, 'maxRamMb': 32768,
            'maxVcpus': 16}, 'name': 'Hobby', 'priceUsdPerMonth': 9, 'slug': 'cube_hobby'}, {'includedUsageUsdPerMonth': 39,
            'limits': {'autoSnapshotCadenceHours': 6, 'maxDiskGb': 100, 'maxManualSnapshotsPerCube': 30, 'maxRamMb': 32768,
            'maxVcpus': 16}, 'name': 'Scale', 'priceUsdPerMonth': 29, 'slug': 'cube_scale'}, {'includedUsageUsdPerMonth':
            138, 'limits': {'autoSnapshotCadenceHours': 6, 'maxDiskGb': 100, 'maxManualSnapshotsPerCube': 100, 'maxRamMb':
            32768, 'maxVcpus': 16}, 'name': 'Fleet', 'priceUsdPerMonth': 99, 'slug': 'cube_fleet'}], 'pool': {'bounds':
            {'diskGb': {'max': 400, 'min': 40}, 'vcpu': {'max': 100, 'min': 2}}, 'menu': [{'diskGb': 40, 'monthlyPriceUsd':
            13, 'perCubeMax': {'diskGb': 40, 'ramGb': 4, 'vcpu': 2}, 'ramGb': 4, 'vcpu': 2}, {'diskGb': 80,
            'monthlyPriceUsd': 26, 'perCubeMax': {'diskGb': 60, 'ramGb': 8, 'vcpu': 4}, 'ramGb': 8, 'vcpu': 4}, {'diskGb':
            160, 'monthlyPriceUsd': 52, 'perCubeMax': {'diskGb': 60, 'ramGb': 16, 'vcpu': 8}, 'ramGb': 16, 'vcpu': 8},
            {'diskGb': 320, 'monthlyPriceUsd': 104, 'perCubeMax': {'diskGb': 60, 'ramGb': 32, 'vcpu': 16}, 'ramGb': 32,
            'vcpu': 16}, {'diskGb': 400, 'monthlyPriceUsd': 196, 'perCubeMax': {'diskGb': 60, 'ramGb': 32, 'vcpu': 16},
            'ramGb': 64, 'vcpu': 32}, {'diskGb': 400, 'monthlyPriceUsd': 372, 'perCubeMax': {'diskGb': 60, 'ramGb': 32,
            'vcpu': 16}, 'ramGb': 128, 'vcpu': 64}], 'perCubeMaxCap': {'diskGb': 60, 'ramGb': 32, 'vcpu': 16},
            'ramGbPerVcpu': 2, 'rates': {'diskGbPerMonth': 0.05, 'ramGbPerMonth': 2.2, 'vcpuPerMonth': 1.1}}, 'rates':
            {'diskGbPerHour': 6e-05, 'ramGbPerHour': 0.0026, 'vcpuPerHour': 0.0012}, 'tiers': [{'label': 'Standard',
            'maxVcpus': 2, 'minVcpus': 1, 'multiplier': 1}, {'label': 'Plus', 'maxVcpus': 4, 'minVcpus': 3, 'multiplier':
            0.95}, {'label': 'Pro', 'maxVcpus': 8, 'minVcpus': 5, 'multiplier': 0.85}, {'label': 'Enterprise', 'maxVcpus':
            None, 'minVcpus': 9, 'multiplier': 0.8}]}

    Attributes:
        app_platform (AppPlatformPricing): Krova Apps single-plan pricing: the $5 base block, hourly overage above it,
            prepay, promo, auto-scaling settings, ceilings, spend cap and rate version. ceilings.vcpu and ceilings.ramGb are
            configuration and hardware upper bounds; ceilings.diskGb is the hard maximum disk allowance per workspace: 500
            GB, never more. Example: {'autoScaling': {'bootCeilingVcpus': 16, 'customerControl':
            'usage_based_scaling_switch_and_spend_cap_only', 'diskShrinkEnabled': False, 'diskShrinkNote': 'disk only grows;
            shrink is not enabled yet', 'enabledByDefault': False, 'noManualResize': True, 'ramShrinkEnabled': False,
            'ramShrinkNote': 'off until tested; then once daily in the 02:00–05:00 UTC window', 'restartCopy': 'brief
            restart; about 30–60 seconds until apps serve (estimated; measured before launch)', 'steps': {'diskGb': [5, 10],
            'ramGb': [1, 2], 'vcpu': [1, 2]}}, 'ceilings': {'diskGb': 500, 'ramGb': 128, 'vcpu': 32}, 'formula': '$5 +
            730×[0.0043·max(vCPU−1,0) + 0.0017·max(RAM−2,0) + 0.0002·max(disk−10,0)]', 'included': {'buildMinutes': 15,
            'buildsPerApp': 1, 'buildsPerWorkspace': 3}, 'overage': {'carryForwardUsd': 0.5, 'diskGbPerHour': 0.0002,
            'ramGbPerHour': 0.0017, 'usageBasedScalingDefault': False, 'vcpuPerHour': 0.0043}, 'plan': {'alwaysOn': True,
            'baseUsdMonth': 5, 'features': 'all', 'included': {'diskGb': 10, 'ramGb': 2, 'vcpu': 1}, 'noFreePlan': True,
            'running': '24/7'}, 'prepay': {'months12': {'appliesTo': 'base_block_only', 'entryUsd': 50, 'multiplier':
            0.8333}, 'months24': {'appliesTo': 'base_block_only', 'entryUsd': 95, 'multiplier': 0.7917}}, 'promo':
            {'active': True, 'cardRequired': True, 'firstMonthOnly': True, 'firstMonthUsd': 1, 'onePerCustomer': True,
            'priceShownAtCheckout': True, 'thenUsdMonth': 5}, 'ratesVersion': 'v2', 'saveOffers': [{'kind': 'half_2',
            'months': 2, 'offPct': 50}, {'kind': 'heavy_40_3', 'minBillUsd': 12.5, 'months': 3, 'offPct': 40}], 'spendCap':
            {'alertsPct': [50, 80, 100], 'defaultOverageUsd': 25, 'maxUsd': 1000, 'minUsd': 0, 'stopNoticeHours': 24}}.
        cube_sizes (list[CubeSizeClass]): The five sizes a Cube with `billing: monthly` comes in, with the flat monthly
            price of each.
        currency (str):
        note (str):
        plans (list[PricingPlan]): The paid plans: Lite, Hobby, Scale and Fleet. A plan gives credit and features
            (snapshots and kept backups of deleted Cubes), never a pool and never a disk, and a space needs one to create or
            buy anything. The credit resets each month and unused credit is lost. A plan has no Cube size of its own: a
            Sandbox is limited by the Sandbox Pool (see `pool.perCubeMaxCap`) and a Cube with a monthly price is one of
            `cubeSizes`. `limits.maxVcpus` and `limits.maxRamMb` are the largest Cube any plan can run and are the same on
            every plan; no plan caps lower. The `tiers` above are the hourly volume tiers of `legacy` Cubes.
        pool (None | PricingPool): What a Sandbox Pool costs and how big it can be.
        rates (GetPricingResponse200Rates):
        tiers (list[PricingTier]):
    """

    app_platform: AppPlatformPricing
    cube_sizes: list[CubeSizeClass]
    currency: str
    note: str
    plans: list[PricingPlan]
    pool: None | PricingPool
    rates: GetPricingResponse200Rates
    tiers: list[PricingTier]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.pricing_pool import PricingPool

        app_platform = self.app_platform.to_dict()

        cube_sizes = []
        for cube_sizes_item_data in self.cube_sizes:
            cube_sizes_item = cube_sizes_item_data.to_dict()
            cube_sizes.append(cube_sizes_item)

        currency = self.currency

        note = self.note

        plans = []
        for plans_item_data in self.plans:
            plans_item = plans_item_data.to_dict()
            plans.append(plans_item)

        pool: dict[str, Any] | None
        if isinstance(self.pool, PricingPool):
            pool = self.pool.to_dict()
        else:
            pool = self.pool

        rates = self.rates.to_dict()

        tiers = []
        for tiers_item_data in self.tiers:
            tiers_item = tiers_item_data.to_dict()
            tiers.append(tiers_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "appPlatform": app_platform,
                "cubeSizes": cube_sizes,
                "currency": currency,
                "note": note,
                "plans": plans,
                "pool": pool,
                "rates": rates,
                "tiers": tiers,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.app_platform_pricing import AppPlatformPricing
        from ..models.cube_size_class import CubeSizeClass
        from ..models.get_pricing_response_200_rates import GetPricingResponse200Rates
        from ..models.pricing_plan import PricingPlan
        from ..models.pricing_pool import PricingPool
        from ..models.pricing_tier import PricingTier

        d = dict(src_dict)
        app_platform = AppPlatformPricing.from_dict(d.pop("appPlatform"))

        cube_sizes = []
        _cube_sizes = d.pop("cubeSizes")
        for cube_sizes_item_data in _cube_sizes:
            cube_sizes_item = CubeSizeClass.from_dict(cube_sizes_item_data)

            cube_sizes.append(cube_sizes_item)

        currency = d.pop("currency")

        note = d.pop("note")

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

        rates = GetPricingResponse200Rates.from_dict(d.pop("rates"))

        tiers = []
        _tiers = d.pop("tiers")
        for tiers_item_data in _tiers:
            tiers_item = PricingTier.from_dict(tiers_item_data)

            tiers.append(tiers_item)

        get_pricing_response_200 = cls(
            app_platform=app_platform,
            cube_sizes=cube_sizes,
            currency=currency,
            note=note,
            plans=plans,
            pool=pool,
            rates=rates,
            tiers=tiers,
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
