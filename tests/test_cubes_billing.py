"""Cube billing: the ``billing`` field and kinds, cancel, promote, demote, convert and migrate, and
the refusals the pool and monthly billing add to create, delete, wake and resize."""

from __future__ import annotations

import datetime
import json

import pytest
from test_cubes import BASE, cube_json, json_response, make_client

from krova import (
    BillingRefusedError,
    CancelPendingError,
    CapacityFullError,
    CubeInErrorStateError,
    CycleEndedError,
    ForbiddenCubeScopedKeyError,
    InsufficientFundsError,
    KrovaError,
    MonthlyCubeNoDeleteError,
    NoPlanError,
    NoPoolError,
    PoolFullError,
    StoppedLimitError,
    TerminationProtectedError,
)


def monthly_cube(**changes) -> dict:
    return {
        **cube_json("running"),
        "billing": "monthly",
        "monthlyPriceUsd": 12,
        "paidThrough": "2026-02-15T00:00:00.000Z",
        "cancelAtCycleEnd": False,
        **changes,
    }


# The billing fields of a Cube. --------------------------------------------------------------------


def test_a_cube_reads_its_billing_fields():
    client, _ = make_client(json_response(200, {"cube": monthly_cube(cancelAtCycleEnd=True)}))

    cube = client.cubes.get("cub_1")

    assert cube.billing == "monthly"
    assert cube.monthly_price_usd == 12
    assert cube.paid_through == datetime.datetime(2026, 2, 15, tzinfo=datetime.UTC)
    assert cube.cancel_at_cycle_end is True


def test_a_sandbox_cube_has_no_price_and_no_cycle():
    client, _ = make_client(json_response(200, {"cube": cube_json("running")}))

    cube = client.cubes.get("cub_1")

    assert cube.billing == "pool"
    assert (cube.monthly_price_usd, cube.paid_through, cube.cancel_at_cycle_end) == (
        None,
        None,
        False,
    )


def test_a_cube_still_reads_when_the_api_sends_the_dropped_cost_per_hour_beside_the_new_fields():
    """A server that still sends ``costPerHour`` is read: the SDK no longer models it, so it is
    kept in ``additional_properties`` like any other field the SDK does not know."""
    client, _ = make_client(
        json_response(200, {"cube": {**cube_json("running"), "costPerHour": 0.05}})
    )

    cube = client.cubes.get("cub_1")

    assert cube.billing == "pool"
    assert not hasattr(cube.data, "cost_per_hour")
    assert cube.data.additional_properties["costPerHour"] == 0.05


# Create. ------------------------------------------------------------------------------------------


@pytest.mark.parametrize("billing", ["pool", "monthly"])
def test_create_sends_the_billing_kind_when_given(billing):
    client, rec = make_client(json_response(201, {"cube": cube_json()}))

    client.cubes.create(
        name="a", image="ubuntu-24.04", vcpu=2, ram_gb=4, disk_gb=80, ssh_public_key="k",
        billing=billing,
    )  # fmt: skip

    assert json.loads(rec.requests[0].content)["billing"] == billing


def test_create_sends_no_billing_when_it_is_left_out():
    client, rec = make_client(json_response(201, {"cube": cube_json()}))

    client.cubes.create(
        name="a", image="ubuntu-24.04", vcpu=2, ram_gb=4, disk_gb=80, ssh_public_key="k"
    )

    assert "billing" not in json.loads(rec.requests[0].content)


def test_create_with_a_size_that_is_not_one_of_the_five_raises_a_422_that_lists_them():
    classes = [{"vcpu": 1, "ramGb": 1, "diskGb": 20, "monthlyPriceUsd": 3}]
    body = {"error": "A monthly Cube comes in five sizes.", "code": "invalid_cube_size",
            "classes": classes}  # fmt: skip
    client, _ = make_client(json_response(422, body))

    with pytest.raises(KrovaError) as caught:
        client.cubes.create(
            name="a", image="ubuntu-24.04", vcpu=3, ram_gb=3, disk_gb=30, ssh_public_key="k",
            billing="monthly",
        )  # fmt: skip

    assert (caught.value.status, caught.value.code) == (422, "invalid_cube_size")
    assert caught.value.body["classes"] == classes


CREATE_REFUSALS = [
    (409, "no_plan", NoPlanError),
    (409, "no_pool", NoPoolError),
    (409, "pool_full", PoolFullError),
    (409, "capacity_full", CapacityFullError),
    (409, "stopped_limit", StoppedLimitError),
    (409, "insufficient_funds", InsufficientFundsError),
]


@pytest.mark.parametrize(("status", "code", "kind"), CREATE_REFUSALS)
def test_a_create_refused_for_the_billing_state_raises_the_typed_error(status, code, kind):
    client, _ = make_client(json_response(status, {"error": "Refused.", "code": code}))

    with pytest.raises(BillingRefusedError) as caught:
        client.cubes.create(
            name="a", image="ubuntu-24.04", vcpu=2, ram_gb=4, disk_gb=80, ssh_public_key="k"
        )

    assert type(caught.value) is kind
    assert isinstance(caught.value, KrovaError)
    assert (caught.value.status, caught.value.code, caught.value.message) == (
        status,
        code,
        "Refused.",
    )


# Cancel and undo cancel. --------------------------------------------------------------------------


def test_cancel_posts_keep_backup_and_reads_the_cycle_end():
    body = {
        "success": True,
        "cancelAt": "2026-02-15T00:00:00.000Z",
        "keepBackup": True,
        "cube": monthly_cube(cancelAtCycleEnd=True),
    }
    client, rec = make_client(json_response(200, body))

    result = client.cubes.cancel("cub_1", keep_backup=True, idempotency_key="c1")

    request = rec.requests[0]
    assert (request.method, str(request.url)) == ("POST", f"{BASE}/cub_1/cancel")
    assert request.headers["idempotency-key"] == "c1"
    assert json.loads(request.content) == {"keepBackup": True}
    assert result.success is True
    assert result.cancel_at == datetime.datetime(2026, 2, 15, tzinfo=datetime.UTC)
    assert result.keep_backup is True
    assert result.cube.cancel_at_cycle_end is True


def test_cancel_keeps_no_backup_by_default():
    body = {"success": True, "cancelAt": "2026-02-15T00:00:00Z", "keepBackup": False, "cube": None}
    client, rec = make_client(json_response(200, body))

    result = client.cubes.cancel("cub_1")

    assert json.loads(rec.requests[0].content) == {"keepBackup": False}
    assert result.cube is None


def test_the_cube_handle_cancel_takes_the_cube_from_the_response():
    cancel = {
        "success": True,
        "cancelAt": "2026-02-15T00:00:00Z",
        "keepBackup": False,
        "cube": monthly_cube(cancelAtCycleEnd=True),
    }
    client, rec = make_client(
        json_response(200, {"cube": monthly_cube()}), json_response(200, cancel)
    )
    cube = client.cubes.get("cub_1")

    result = cube.cancel(keep_backup=False)

    assert rec.requests[1].url.path.endswith("/cub_1/cancel")
    assert cube.cancel_at_cycle_end is True
    assert result.keep_backup is False


def test_the_cube_handle_cancel_keeps_its_data_when_the_api_could_not_read_the_cube_back():
    cancel = {"success": True, "cancelAt": "2026-02-15T00:00:00Z", "keepBackup": False,
              "cube": None}  # fmt: skip
    client, _ = make_client(
        json_response(200, {"cube": monthly_cube()}), json_response(200, cancel)
    )
    cube = client.cubes.get("cub_1")

    cube.cancel()

    assert cube.cancel_at_cycle_end is False


def test_undo_cancel_posts_and_reads_the_renewal():
    body = {"success": True, "renewsAt": "2026-02-15T00:00:00Z", "cube": monthly_cube()}
    client, rec = make_client(json_response(200, body))

    result = client.cubes.undo_cancel("cub_1", idempotency_key="u1")

    request = rec.requests[0]
    assert (request.method, str(request.url)) == ("POST", f"{BASE}/cub_1/undo-cancel")
    assert request.headers["idempotency-key"] == "u1"
    assert request.content == b""
    assert result.renews_at == datetime.datetime(2026, 2, 15, tzinfo=datetime.UTC)
    assert result.cube.cancel_at_cycle_end is False


def test_the_cube_handle_undo_cancel_takes_the_cube_from_the_response():
    undo = {"success": True, "renewsAt": "2026-02-15T00:00:00Z", "cube": monthly_cube()}
    client, _ = make_client(
        json_response(200, {"cube": monthly_cube(cancelAtCycleEnd=True)}), json_response(200, undo)
    )
    cube = client.cubes.get("cub_1")

    cube.undo_cancel()

    assert cube.cancel_at_cycle_end is False


@pytest.mark.parametrize(
    ("code", "kind"),
    [("cube_in_error", CubeInErrorStateError), ("cycle_ended", CycleEndedError)],
)
def test_undo_cancel_refusals_raise_their_types(code, kind):
    client, _ = make_client(json_response(409, {"error": "Too late.", "code": code}))

    with pytest.raises(kind) as caught:
        client.cubes.undo_cancel("cub_1")

    assert (caught.value.status, caught.value.code) == (409, code)


def test_cancel_refusals_that_have_no_typed_error_are_a_plain_krova_error_with_the_code():
    client, _ = make_client(json_response(409, {"error": "Already.", "code": "already_cancelled"}))

    with pytest.raises(KrovaError) as caught:
        client.cubes.cancel("cub_1")

    assert type(caught.value) is KrovaError
    assert caught.value.code == "already_cancelled"


# Promote, demote, convert and migrate. ------------------------------------------------------------

MONTHLY_RESULT = {
    "cubeId": "cub_1",
    "billing": "monthly",
    "monthlyPriceUsd": "12.0000",
    "cycleStartedAt": "2026-01-15T00:00:00Z",
    "cycleEndsAt": "2026-02-15T00:00:00Z",
}


@pytest.mark.parametrize("method", ["promote", "migrate"])
def test_promote_and_migrate_post_and_read_the_new_cycle(method):
    client, rec = make_client(json_response(200, MONTHLY_RESULT))

    result = getattr(client.cubes, method)("cub_1", idempotency_key="k")

    request = rec.requests[0]
    assert (request.method, str(request.url)) == ("POST", f"{BASE}/cub_1/{method}")
    assert request.headers["idempotency-key"] == "k"
    assert request.content == b""
    assert (result.cube_id, result.billing.value, result.monthly_price_usd) == (
        "cub_1",
        "monthly",
        "12.0000",
    )
    assert result.cycle_ends_at == datetime.datetime(2026, 2, 15, tzinfo=datetime.UTC)


def test_convert_posts_and_reads_the_new_billing():
    client, rec = make_client(json_response(200, {"cubeId": "cub_1", "billing": "pool"}))

    result = client.cubes.convert("cub_1")

    assert (rec.requests[0].method, str(rec.requests[0].url)) == ("POST", f"{BASE}/cub_1/convert")
    assert (result.cube_id, result.billing.value) == ("cub_1", "pool")


def test_demote_posts_and_reads_when_the_cube_moves_into_the_pool():
    body = {"cubeId": "cub_1", "demoteAt": "2026-02-15T00:00:00Z"}
    client, rec = make_client(json_response(200, body))

    result = client.cubes.demote("cub_1")

    assert (rec.requests[0].method, str(rec.requests[0].url)) == ("POST", f"{BASE}/cub_1/demote")
    assert result.demote_at == datetime.datetime(2026, 2, 15, tzinfo=datetime.UTC)


def test_undo_demote_deletes_the_demote_and_reads_whether_one_was_pending():
    client, rec = make_client(json_response(200, {"cubeId": "cub_1", "cleared": False}))

    result = client.cubes.undo_demote("cub_1", idempotency_key="d1")

    request = rec.requests[0]
    assert (request.method, str(request.url)) == ("DELETE", f"{BASE}/cub_1/demote")
    assert request.headers["idempotency-key"] == "d1"
    assert result.cleared is False


def test_the_cube_handle_runs_the_billing_changes_on_its_own_id():
    client, rec = make_client(
        json_response(200, {"cube": cube_json("running")}),
        json_response(200, MONTHLY_RESULT),
        json_response(200, {"cubeId": "cub_1", "demoteAt": "2026-02-15T00:00:00Z"}),
        json_response(200, {"cubeId": "cub_1", "cleared": True}),
        json_response(200, {"cubeId": "cub_1", "billing": "pool"}),
        json_response(200, MONTHLY_RESULT),
    )
    cube = client.cubes.get("cub_1")

    cube.promote(idempotency_key="p")
    cube.demote()
    cube.undo_demote()
    cube.convert()
    cube.migrate()

    assert [(r.method, r.url.path.rsplit("/", 1)[-1]) for r in rec.requests[1:]] == [
        ("POST", "promote"),
        ("POST", "demote"),
        ("DELETE", "demote"),
        ("POST", "convert"),
        ("POST", "migrate"),
    ]
    assert rec.requests[1].headers["idempotency-key"] == "p"


@pytest.mark.parametrize("method", ["promote", "demote", "convert", "migrate", "undo_demote"])
def test_the_billing_changes_raise_the_typed_billing_refusals(method):
    body = {"error": "The pool is full.", "code": "pool_full", "resource": "vcpu",
            "short": {"vcpus": 1, "ramGb": 2, "diskGb": 0}}  # fmt: skip
    client, _ = make_client(json_response(409, body))

    with pytest.raises(PoolFullError) as caught:
        getattr(client.cubes, method)("cub_1")

    assert caught.value.resource == "vcpu"
    assert caught.value.short == {"vcpus": 1, "ramGb": 2, "diskGb": 0}


def test_demote_of_a_cube_set_to_cancel_raises_cancel_pending():
    client, _ = make_client(json_response(409, {"error": "Undo it.", "code": "cancel_pending"}))

    with pytest.raises(CancelPendingError):
        client.cubes.demote("cub_1")


def test_a_conversion_code_without_a_typed_error_stays_a_plain_krova_error():
    client, _ = make_client(json_response(409, {"error": "Names it.", "code": "auto_delete_set"}))

    with pytest.raises(KrovaError) as caught:
        client.cubes.promote("cub_1")

    assert type(caught.value) is KrovaError
    assert caught.value.code == "auto_delete_set"


def test_a_key_limited_to_one_cube_is_refused_the_billing_changes():
    body = {"error": "Not for this key.", "code": "forbidden_cube_scoped_key"}
    client, _ = make_client(json_response(403, body))

    with pytest.raises(ForbiddenCubeScopedKeyError):
        client.cubes.cancel("cub_1")


# The refusals the pool and monthly billing add to delete, wake and resize. ------------------------


def test_delete_of_a_monthly_cube_raises_monthly_cube_no_delete_with_the_cycle_end():
    body = {"error": "Cancel it.", "code": "monthly_cube_no_delete",
            "cycleEndsAt": "2026-02-15T00:00:00.000Z"}  # fmt: skip
    client, _ = make_client(json_response(409, body))

    with pytest.raises(MonthlyCubeNoDeleteError) as caught:
        client.cubes.delete("cub_1")

    assert caught.value.cycle_ends_at == "2026-02-15T00:00:00.000Z"


def test_delete_with_termination_protection_still_raises_its_own_type():
    body = {"error": "Protected.", "code": "termination_protected",
            "cube": {"id": "cub_1"}}  # fmt: skip
    client, _ = make_client(json_response(409, body))

    with pytest.raises(TerminationProtectedError):
        client.cubes.delete("cub_1")


def test_wake_refused_by_the_pool_raises_the_typed_error():
    client, _ = make_client(
        json_response(409, {"error": "Cap.", "code": "stopped_limit", "limit": 5, "current": 5})
    )

    with pytest.raises(StoppedLimitError) as caught:
        client.cubes.wake("cub_1")

    assert (caught.value.limit, caught.value.current) == (5, 5)


def test_resize_up_after_the_cycle_ended_raises_cycle_ended():
    client, _ = make_client(json_response(409, {"error": "Wait.", "code": "cycle_ended"}))

    with pytest.raises(CycleEndedError):
        client.cubes.resize("cub_1", vcpu=4)
