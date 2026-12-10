"""Idempotency-Key on delete, power off, wake, restart and restore, and ``force`` on power off."""

from __future__ import annotations

import json

import pytest
from test_cubes import BASE, cube_json, json_response, make_client

from krova import KrovaError

OK = {"success": True, "cube": None}


def answer(status: int = 200, body: object = OK):
    return json_response(status, body)


def test_each_call_sends_the_idempotency_key_when_given():
    client, rec = make_client(
        answer(), answer(), answer(), answer(200, {**OK, "jobId": "job_1"}), answer(), answer()
    )

    client.cubes.delete("cub_1", idempotency_key="k-delete")
    client.cubes.power_off("cub_1", idempotency_key="k-off")
    client.cubes.wake("cub_1", idempotency_key="k-wake")
    client.cubes.restart("cub_1", idempotency_key="k-restart")
    client.cubes.restore("cub_1", "snap_1", idempotency_key="k-restore")
    client.snapshots.restore("cub_1", "snap_1", idempotency_key="k-snap-restore")

    cube_route = "/api/v1/spaces/spc_1/cubes/cub_1"
    assert [(r.method, r.url.path.removeprefix(cube_route)) for r in rec.requests] == [
        ("DELETE", ""),
        ("POST", "/power-off"),
        ("POST", "/wake"),
        ("POST", "/restart"),
        ("POST", "/restore"),
        ("POST", "/restore"),
    ]
    assert [r.headers["idempotency-key"] for r in rec.requests] == [
        "k-delete",
        "k-off",
        "k-wake",
        "k-restart",
        "k-restore",
        "k-snap-restore",
    ]


def test_no_key_is_sent_unless_one_is_given():
    client, rec = make_client(answer(), answer(), answer(), answer(200, {**OK, "jobId": "j"}))

    client.cubes.delete("cub_1")
    client.cubes.power_off("cub_1")
    client.cubes.wake("cub_1")
    client.cubes.restart("cub_1")

    assert all("idempotency-key" not in r.headers for r in rec.requests)


def test_the_cube_handle_passes_the_key_on():
    client, rec = make_client(
        json_response(200, {"cube": cube_json("running")}),
        answer(),
        answer(),
        answer(),
        answer(200, {**OK, "jobId": "j"}),
        answer(),
    )
    cube = client.cubes.get("cub_1")

    cube.power_off(idempotency_key="a", force=True)
    cube.wake(idempotency_key="b")
    cube.delete(idempotency_key="c")
    assert cube.restart(idempotency_key="d") == "j"
    cube.restore("snap_1", idempotency_key="e")

    assert [r.headers["idempotency-key"] for r in rec.requests[1:]] == ["a", "b", "c", "d", "e"]


def test_power_off_sends_no_body_by_default():
    client, rec = make_client(answer())

    client.cubes.power_off("cub_1")

    assert rec.requests[0].content == b""


def test_power_off_force_sends_force_true():
    client, rec = make_client(answer())

    client.cubes.power_off("cub_1", force=True)

    assert json.loads(rec.requests[0].content) == {"force": True}


def test_force_false_is_the_graceful_default_and_sends_no_body():
    client, rec = make_client(answer())

    client.cubes.power_off("cub_1", force=False)

    assert rec.requests[0].content == b""


def test_a_forced_power_off_during_a_queued_one_is_refused_with_its_code():
    client, _ = make_client(
        json_response(
            409,
            {"error": "A power-off is already queued or running.", "code": "power_off_in_progress"},
        )
    )

    with pytest.raises(KrovaError) as caught:
        client.cubes.power_off("cub_1", force=True)

    assert (caught.value.status, caught.value.code) == (409, "power_off_in_progress")


def test_a_reused_key_for_another_request_is_a_422_with_its_code():
    client, _ = make_client(
        json_response(
            422,
            {"error": "Key used for another request.", "code": "idempotency_key_reused"},
        )
    )

    with pytest.raises(KrovaError) as caught:
        client.cubes.wake("cub_1", idempotency_key="k")

    assert (caught.value.status, caught.value.code) == (422, "idempotency_key_reused")


def test_the_url_of_a_power_off_is_the_cube_route():
    client, rec = make_client(answer())

    client.cubes.power_off("cub_1")

    assert str(rec.requests[0].url) == f"{BASE}/cub_1/power-off"
