"""The public catalog (regions, images, pricing) and the Space the API key belongs to."""

from __future__ import annotations

import pytest
from test_cubes import json_response, make_client

from krova import KrovaError

API = "/api/v1"

SPACE = {
    "id": "spc_1",
    "name": "Agents",
    "tier": None,
    "createdAt": "2026-11-01T09:00:00.000Z",
    "plan": None,
    "apiKey": {"name": "ci", "expiresAt": None},
    "productMode": "legacy",
    "cube": None,
}

APP_PLATFORM = {
    "autoScaling": {
        "bootCeilingVcpus": 16,
        "customerControl": "usage_based_scaling_switch_and_spend_cap_only",
        "diskShrinkEnabled": False,
        "diskShrinkNote": "disk only grows",
        "enabledByDefault": False,
        "noManualResize": True,
        "ramShrinkEnabled": False,
        "ramShrinkNote": "RAM does not shrink",
        "restartCopy": "automatic",
        "steps": {},
    },
    "ceilings": {"vcpu": 32, "ramGb": 128, "diskGb": 500},
    "formula": "$5 base plus hourly overage",
    "included": {"buildMinutes": 15, "buildsPerApp": 1, "buildsPerWorkspace": 3},
    "overage": {
        "carryForwardUsd": 0,
        "diskGbPerHour": 0.0002,
        "ramGbPerHour": 0.0017,
        "usageBasedScalingDefault": False,
        "vcpuPerHour": 0.0043,
    },
    "plan": {
        "baseUsdMonth": 5,
        "included": {"vcpu": 1, "ramGb": 2, "diskGb": 10},
        "running": "24/7",
        "alwaysOn": True,
        "features": "all",
        "noFreePlan": True,
    },
    "prepay": {"months12": {}, "months24": {}},
    "promo": {
        "active": False,
        "cardRequired": False,
        "firstMonthOnly": False,
        "firstMonthUsd": 5,
        "onePerCustomer": False,
        "priceShownAtCheckout": False,
        "thenUsdMonth": 5,
    },
    "saveOffers": [],
    "spendCap": {
        "alertsPct": [50, 80, 100],
        "defaultOverageUsd": 25,
        "maxUsd": 1000,
        "minUsd": 0,
        "stopNoticeHours": 24,
    },
    "ratesVersion": "v2",
}


def test_regions_lists_the_catalog_regions():
    body = {"regions": [{"id": "r1", "name": "US East", "slug": "us-east"}]}
    client, rec = make_client(json_response(200, body))

    regions = client.catalog.regions()

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", f"{API}/regions")
    assert [(r.id, r.name, r.slug) for r in regions] == [("r1", "US East", "us-east")]


def test_images_lists_the_catalog_images():
    body = {
        "images": [
            {
                "id": "ubuntu-24.04",
                "name": "Ubuntu",
                "version": "24.04",
                "description": "LTS",
                "defaultUser": "ubuntu",
            }
        ]
    }
    client, rec = make_client(json_response(200, body))

    images = client.catalog.images()

    assert rec.requests[0].url.path == f"{API}/images"
    assert [(i.id, i.default_user) for i in images] == [("ubuntu-24.04", "ubuntu")]


def test_pricing_returns_rates_tiers_and_plans():
    body = {
        "currency": "USD",
        "rates": {"vcpuPerHour": 0.01, "ramGbPerHour": 0.002, "diskGbPerHour": 0.0002},
        "tiers": [{"minVcpus": 1, "maxVcpus": None, "multiplier": 1.0, "label": "All sizes"}],
        "plans": [],
        "pool": None,
        "cubeSizes": [],
        "note": "Hourly",
        "appPlatform": APP_PLATFORM,
    }
    client, rec = make_client(json_response(200, body))

    pricing = client.catalog.pricing()

    assert rec.requests[0].url.path == f"{API}/pricing"
    assert pricing.currency == "USD"
    assert pricing.rates.vcpu_per_hour == 0.01
    assert [t.label for t in pricing.tiers] == ["All sizes"]
    assert (pricing.pool, pricing.cube_sizes) == (None, [])


def test_pricing_after_the_launch_has_the_pool_prices_the_cube_sizes_and_plans_without_a_cap():
    plan = {
        "slug": "cube_lite",
        "name": "Lite",
        "priceUsdPerMonth": 5,
        "includedUsageUsdPerMonth": 6,
        "limits": {
            "maxVcpus": 2,
            "maxRamMb": 4096,
            "maxDiskGb": 100,
            "autoSnapshotCadenceHours": 24,
            "maxManualSnapshotsPerCube": 5,
        },
    }
    pool = {
        "ramGbPerVcpu": 2,
        "rates": {"vcpuPerMonth": 1.1, "ramGbPerMonth": 2.2, "diskGbPerMonth": 0.05},
        "bounds": {"vcpu": {"min": 2, "max": 100}, "diskGb": {"min": 40, "max": 400}},
        "perCubeMaxCap": {"vcpu": 16, "ramGb": 32, "diskGb": 60},
        "menu": [
            {
                "vcpu": 2,
                "ramGb": 4,
                "diskGb": 40,
                "monthlyPriceUsd": 13,
                "perCubeMax": {"vcpu": 2, "ramGb": 4, "diskGb": 40},
            }
        ],
    }
    body = {
        "currency": "USD",
        "rates": {"vcpuPerHour": 0.01, "ramGbPerHour": 0.002, "diskGbPerHour": 0.0002},
        "tiers": [],
        "plans": [plan],
        "pool": pool,
        "cubeSizes": [{"vcpu": 1, "ramGb": 1, "diskGb": 20, "monthlyPriceUsd": 3}],
        "note": "Pool",
        "appPlatform": APP_PLATFORM,
    }
    client, _ = make_client(json_response(200, body))

    pricing = client.catalog.pricing()

    assert pricing.pool.rates.vcpu_per_month == 1.1
    assert (pricing.pool.bounds.vcpu.min_, pricing.pool.bounds.disk_gb.max_) == (2, 400)
    assert [(m.vcpu, m.monthly_price_usd) for m in pricing.pool.menu] == [(2, 13)]
    assert [(s.vcpu, s.monthly_price_usd) for s in pricing.cube_sizes] == [(1, 3)]
    assert pricing.plans[0].slug == "cube_lite"
    assert not hasattr(pricing.plans[0].limits, "max_concurrent_cubes")


def test_a_catalog_error_raises_the_api_error():
    client, _ = make_client(json_response(500, {"error": "boom"}))

    with pytest.raises(KrovaError) as caught:
        client.catalog.regions()

    assert caught.value.status == 500


def test_get_space_returns_the_space_of_the_key():
    client, rec = make_client(json_response(200, SPACE))

    space = client.get_space()

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", f"{API}/space")
    assert (space.id, space.name, space.tier) == ("spc_1", "Agents", None)
    assert space.api_key.name == "ci"


def test_get_space_with_no_plan_has_a_null_tier_and_reads_its_pool():
    pool = {
        "vcpu": 2,
        "ramGb": 4,
        "diskGb": 40,
        "used": {"vcpu": 1, "ramGb": 2, "diskGb": 20},
        "perCubeMax": {"vcpu": 2, "ramGb": 4, "diskGb": 40},
        "currentPeriodStart": "2026-01-15T00:00:00Z",
        "currentPeriodEnd": "2026-02-15T00:00:00Z",
        "pendingChange": None,
        "monthlyPriceUsd": 13,
    }
    client, _ = make_client(
        json_response(200, {**SPACE, "tier": None, "pool": pool}),
        json_response(200, {**SPACE, "tier": "cube_lite", "pool": None}),
        json_response(200, {**SPACE, "tier": "cube_lite"}),
    )

    no_plan, no_pool, scoped_key = client.get_space(), client.get_space(), client.get_space()

    assert no_plan.tier is None
    assert (no_plan.pool.vcpu, no_plan.pool.used.disk_gb, no_plan.pool.monthly_price_usd) == (
        2,
        20,
        13,
    )
    assert (no_pool.tier, no_pool.pool) == ("cube_lite", None)
    # A key limited to one Cube gets no `pool` field at all.
    assert type(scoped_key.pool).__name__ == "Unset"


def test_get_space_error_raises_the_api_error():
    client, _ = make_client(json_response(401, {"error": "Invalid API key"}))

    with pytest.raises(KrovaError) as caught:
        client.get_space()

    assert caught.value.status == 401
