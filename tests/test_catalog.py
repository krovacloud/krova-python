"""The public catalog (regions, images, pricing) and the Space the API key belongs to."""

from __future__ import annotations

import pytest
from test_cubes import json_response, make_client

from krova import KrovaError

API = "/api/v1"

SPACE = {
    "id": "spc_1",
    "name": "Agents",
    "tier": "free",
    "createdAt": "2026-11-01T09:00:00.000Z",
    "plan": None,
    "apiKey": {"name": "ci", "expiresAt": None},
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
        "note": "Hourly",
    }
    client, rec = make_client(json_response(200, body))

    pricing = client.catalog.pricing()

    assert rec.requests[0].url.path == f"{API}/pricing"
    assert pricing.currency == "USD"
    assert pricing.rates.vcpu_per_hour == 0.01
    assert [t.label for t in pricing.tiers] == ["All sizes"]


def test_a_catalog_error_raises_the_api_error():
    client, _ = make_client(json_response(500, {"error": "boom"}))

    with pytest.raises(KrovaError) as caught:
        client.catalog.regions()

    assert caught.value.status == 500


def test_get_space_returns_the_space_of_the_key():
    client, rec = make_client(json_response(200, SPACE))

    space = client.get_space()

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", f"{API}/space")
    assert (space.id, space.name, space.tier) == ("spc_1", "Agents", "free")
    assert space.api_key.name == "ci"


def test_get_space_error_raises_the_api_error():
    client, _ = make_client(json_response(401, {"error": "Invalid API key"}))

    with pytest.raises(KrovaError) as caught:
        client.get_space()

    assert caught.value.status == 401
