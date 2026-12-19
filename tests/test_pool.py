"""The Sandbox Pool: read it, set it, the menu, a price preview and the usage."""

from __future__ import annotations

import json

import pytest
from test_cubes import json_response, make_client

from krova import (
    CapacityFullError,
    ForbiddenCubeScopedKeyError,
    KrovaError,
    NoPlanError,
    PeriodEndedError,
)

API = "/api/v1/spaces/spc_1/pool"

POOL = {
    "vcpu": 2,
    "ramGb": 4,
    "diskGb": 40,
    "monthlyPriceUsd": 13,
    "currentPeriodStart": "2026-01-15T00:00:00Z",
    "currentPeriodEnd": "2026-02-15T00:00:00Z",
    "pendingChange": None,
    "perCubeMax": {"vcpu": 2, "ramGb": 4, "diskGb": 40},
}


def test_get_reads_the_state_and_the_pool():
    client, rec = make_client(json_response(200, {"state": "active", "pool": POOL}))

    result = client.pool.get()

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", API)
    assert result.state.value == "active"
    assert (result.pool.vcpu, result.pool.ram_gb, result.pool.disk_gb) == (2, 4, 40)
    assert result.pool.monthly_price_usd == 13
    assert result.pool.per_cube_max.disk_gb == 40


def test_get_reads_a_space_with_no_pool_as_none():
    client, _ = make_client(json_response(200, {"state": "no_pool", "pool": None}))

    result = client.pool.get()

    assert (result.state.value, result.pool) == ("no_pool", None)


def test_set_puts_the_size_and_the_idempotency_key_and_reads_a_charged_purchase():
    body = {
        "status": "purchased",
        "chargedUsd": 13,
        "fromPlanCreditUsd": 6,
        "fromWalletUsd": 7,
        "fromCardUsd": 0,
        "pool": POOL,
    }
    client, rec = make_client(json_response(200, body))

    result = client.pool.set(vcpu=2, disk_gb=40, request_id="req-12345678", idempotency_key="once")

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("PUT", API)
    assert request.headers["idempotency-key"] == "once"
    assert json.loads(request.content) == {"vcpu": 2, "diskGb": 40, "requestId": "req-12345678"}
    assert result.status.value == "purchased"
    assert (result.charged_usd, result.from_plan_credit_usd, result.from_wallet_usd) == (13, 6, 7)
    assert result.pool.vcpu == 2


def test_set_sends_no_request_id_or_key_when_none_is_given():
    client, rec = make_client(json_response(200, {"status": "unchanged", "pool": POOL}))

    client.pool.set(vcpu=2, disk_gb=40)

    assert json.loads(rec.requests[0].content) == {"vcpu": 2, "diskGb": 40}
    assert "idempotency-key" not in rec.requests[0].headers


def test_set_to_zero_reads_a_scheduled_cancel():
    body = {
        "status": "scheduled",
        "kind": "cancel",
        "effectiveAt": "2026-02-15T00:00:00Z",
        "pool": POOL,
    }
    client, rec = make_client(json_response(200, body))

    result = client.pool.set(vcpu=0, disk_gb=0)

    assert json.loads(rec.requests[0].content) == {"vcpu": 0, "diskGb": 0}
    assert (result.status.value, result.kind.value, result.effective_at) == (
        "scheduled",
        "cancel",
        "2026-02-15T00:00:00Z",
    )


def test_menu_lists_the_sizes_and_the_bounds():
    body = {
        "menu": [
            {
                "vcpu": 2,
                "ramGb": 4,
                "diskGb": 40,
                "monthlyPriceUsd": 13,
                "perCubeMax": {"vcpu": 2, "ramGb": 4, "diskGb": 40},
            }
        ],
        "bounds": {"vcpu": {"min": 2, "max": 100}, "diskGb": {"min": 40, "max": 400}},
        "ramGbPerVcpu": 2,
    }
    client, rec = make_client(json_response(200, body))

    result = client.pool.menu()

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", f"{API}/menu")
    assert [(m.vcpu, m.disk_gb, m.monthly_price_usd) for m in result.menu] == [(2, 40, 13)]
    assert (result.bounds.vcpu.min_, result.bounds.vcpu.max_) == (2, 100)
    assert result.ram_gb_per_vcpu == 2


def test_preview_posts_the_size_and_changes_nothing():
    body = {
        "kind": "increase",
        "target": {"vcpu": 4, "ramGb": 8, "diskGb": 80, "monthlyPriceUsd": 26},
        "effective": {"vcpu": 4, "ramGb": 8, "diskGb": 80},
        "pendingChange": None,
        "chargeNowUsd": 6.5,
        "fullDifferenceUsd": 13,
        "nextRenewalUsd": 26,
        "daysLeft": 15,
        "periodEnd": "2026-02-15T00:00:00Z",
    }
    client, rec = make_client(json_response(200, body))

    result = client.pool.preview(vcpu=4, disk_gb=80)

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", f"{API}/preview")
    assert json.loads(request.content) == {"vcpu": 4, "diskGb": 80}
    assert result.kind.value == "increase"
    assert (result.charge_now_usd, result.next_renewal_usd, result.days_left) == (6.5, 26, 15)
    assert result.target.monthly_price_usd == 26


def test_usage_reads_used_against_total_and_the_stopped_cap():
    body = {
        "vcpu": {"used": 1, "total": 2},
        "ramGb": {"used": 2, "total": 4},
        "diskGb": {"used": 20, "total": 40},
        "backupDiskGb": 5,
        "runningCubes": 1,
        "aliveCubes": 2,
        "stoppedOrPausedCubes": {"current": 1, "limit": 5},
        "perCubeMax": {"vcpu": 2, "ramGb": 4, "diskGb": 40},
    }
    client, rec = make_client(json_response(200, body))

    result = client.pool.usage()

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", f"{API}/usage")
    assert (result.vcpu.used, result.vcpu.total, result.backup_disk_gb) == (1, 2, 5)
    assert (result.stopped_or_paused_cubes.current, result.stopped_or_paused_cubes.limit) == (1, 5)
    assert result.per_cube_max.disk_gb == 40


def test_on_a_server_with_the_pools_off_every_pool_call_is_a_plain_404_with_its_code():
    body = {"error": "Sandbox Pools are not available.", "code": "pool_not_available"}
    client, _ = make_client(json_response(404, body))

    with pytest.raises(KrovaError) as caught:
        client.pool.get()

    assert (caught.value.status, caught.value.code) == (404, "pool_not_available")


def test_a_decrease_the_usage_blocks_is_a_409_that_lists_what_to_free():
    body = {
        "error": "The space uses more than the new size.",
        "code": "pool_in_use",
        "over": {"vcpu": 1},
        "cubes": [{"id": "cub_1", "name": "a"}],
        "backupDiskGb": 4,
    }
    client, _ = make_client(json_response(409, body))

    with pytest.raises(KrovaError) as caught:
        client.pool.set(vcpu=2, disk_gb=40)

    assert (caught.value.status, caught.value.code) == (409, "pool_in_use")
    assert caught.value.body["over"] == {"vcpu": 1}
    assert caught.value.body["cubes"] == [{"id": "cub_1", "name": "a"}]


@pytest.mark.parametrize(
    ("code", "kind"),
    [
        ("period_ended", PeriodEndedError),
        ("capacity_full", CapacityFullError),
        ("no_plan", NoPlanError),
    ],
)
def test_the_pool_refusals_with_a_typed_code_raise_that_type(code, kind):
    client, _ = make_client(json_response(409, {"error": "no", "code": code}))

    with pytest.raises(kind) as caught:
        client.pool.set(vcpu=4, disk_gb=80)

    assert caught.value.code == code


def test_a_key_limited_to_one_cube_is_refused_with_its_own_type():
    body = {"error": "This key is limited to one Cube.", "code": "forbidden_cube_scoped_key"}
    client, _ = make_client(json_response(403, body))

    with pytest.raises(ForbiddenCubeScopedKeyError) as caught:
        client.pool.set(vcpu=2, disk_gb=40)

    assert (caught.value.status, caught.value.code) == (403, "forbidden_cube_scoped_key")
