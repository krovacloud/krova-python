"""Pause and resume a Cube with its memory, the ``paused`` state and ``idle_action="pause"``."""

from __future__ import annotations

import json

import pytest
from test_cubes import BASE, cube_json, json_response, make_client

import krova.cubes as cubes_module
from krova import CubeFailedError, KrovaError

PAUSE_CODES = [
    (409, "cube_paused", "Cube is paused."),
    (409, "already_paused", "Cube is already paused."),
    (422, "pause_ram_too_large", "Too much RAM."),
    (403, "pause_free_plan", "This Space has no plan, so it cannot pause."),
    (503, "pause_host_full", "The host is full."),
]


def test_pause_posts_to_its_route_and_returns_nothing_like_power_off():
    client, rec = make_client(json_response(200, {"success": True, "cube": cube_json("running")}))

    assert client.cubes.pause("cub_1") is None

    request = rec.requests[0]
    assert (request.method, str(request.url)) == ("POST", f"{BASE}/cub_1/pause")
    assert request.content == b""


def test_resume_posts_to_its_route_and_returns_nothing_like_wake():
    client, rec = make_client(json_response(200, {"success": True, "cube": cube_json("paused")}))

    assert client.cubes.resume("cub_1") is None

    request = rec.requests[0]
    assert (request.method, str(request.url)) == ("POST", f"{BASE}/cub_1/resume")


def test_pause_and_resume_send_the_idempotency_key_when_given():
    client, rec = make_client(
        json_response(200, {"success": True, "cube": None}),
        json_response(200, {"success": True, "cube": None}),
    )

    client.cubes.pause("cub_1", idempotency_key="p1")
    client.cubes.resume("cub_1", idempotency_key="r1")

    assert [r.headers.get("idempotency-key") for r in rec.requests] == ["p1", "r1"]


def test_the_cube_handle_pauses_and_resumes():
    client, rec = make_client(
        json_response(200, {"success": True, "cube": cube_json("running")}),
        json_response(200, {"success": True, "cube": cube_json("running")}),
        json_response(200, {"success": True, "cube": cube_json("paused")}),
    )
    cube = client.cubes.get("cub_1")

    cube.pause()
    cube.resume(idempotency_key="again")

    assert [r.url.path.rsplit("/", 1)[-1] for r in rec.requests[1:]] == ["pause", "resume"]
    assert rec.requests[2].headers["idempotency-key"] == "again"


@pytest.mark.parametrize(("status", "code", "message"), PAUSE_CODES)
def test_a_refusal_carries_the_code_the_api_sends_at_the_top_of_the_body(status, code, message):
    client, _ = make_client(json_response(status, {"error": message, "code": code}))

    with pytest.raises(KrovaError) as caught:
        client.cubes.pause("cub_1")

    assert (caught.value.status, caught.value.code, caught.value.message) == (
        status,
        code,
        message,
    )


def test_resume_of_a_cube_that_is_not_paused_says_not_paused():
    client, _ = make_client(
        json_response(409, {"error": "Cube must be paused to resume.", "code": "not_paused"})
    )

    with pytest.raises(KrovaError) as caught:
        client.cubes.resume("cub_1")

    assert (caught.value.status, caught.value.code) == (409, "not_paused")


def test_resume_with_no_room_on_the_host_raises_a_503_with_its_code():
    client, _ = make_client(
        json_response(
            503, {"error": "No room.", "code": "host_full"}, headers={"Retry-After": "60"}
        )
    )

    with pytest.raises(KrovaError) as caught:
        client.cubes.resume("cub_1")

    assert (caught.value.status, caught.value.code) == (503, "host_full")


def test_a_paused_cube_reads_as_paused():
    client, _ = make_client(json_response(200, {"cube": cube_json("paused")}))

    cube = client.cubes.get("cub_1")

    assert cube.state == "paused"


def test_wait_until_running_stops_at_once_on_a_paused_cube(monkeypatch):
    client, rec = make_client(json_response(200, {"cube": cube_json("paused")}))
    monkeypatch.setattr(cubes_module.time, "sleep", lambda s: pytest.fail("polled a paused Cube"))
    cube = cubes_module.Cube(client.cubes, cube_data("paused"))

    with pytest.raises(CubeFailedError) as caught:
        cube.wait_until_running(timeout=60)

    assert caught.value.state == "paused"
    assert "resume" in str(caught.value)


def test_wait_until_running_follows_a_resume_through_booting_to_running(monkeypatch):
    client, rec = make_client(
        json_response(200, {"cube": cube_json("booting")}),
        json_response(200, {"cube": cube_json("booting")}),
        json_response(200, {"cube": cube_json("running")}),
    )
    monkeypatch.setattr(cubes_module.time, "sleep", lambda s: None)

    cube = cubes_module.Cube(client.cubes, cube_data("paused"))
    assert cube.wait_until_running(timeout=60).state == "running"
    assert len(rec.requests) == 3


def cube_data(state: str):
    from krova._generated.models.cube import Cube as CubeData

    return CubeData.from_dict(cube_json(state))


def test_create_and_update_send_idle_action_pause():
    client, rec = make_client(
        json_response(201, {"cube": {**cube_json(), "idleAction": "pause"}}),
        json_response(200, {"cube": {**cube_json(), "idleAction": "pause"}}),
    )

    created = client.cubes.create(
        name="a",
        image="ubuntu-24.04",
        vcpu=1,
        ram_gb=1,
        disk_gb=10,
        ssh_public_key="k",
        idle_timeout_minutes=30,
        idle_action="pause",
    )
    updated = client.cubes.update("cub_1", idle_action="pause")

    assert json.loads(rec.requests[0].content)["idleAction"] == "pause"
    assert json.loads(rec.requests[1].content) == {"idleAction": "pause"}
    assert (created.idle_action, updated.idle_action) == ("pause", "pause")
