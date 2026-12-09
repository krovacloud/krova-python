"""Cubes: paged list, wake, restart, restore, SSH port, termination protection and full update."""

from __future__ import annotations

import json

import pytest
from test_cubes import BASE, cube_json, json_response, make_client

from krova import KrovaError

PATH = "/api/v1/spaces/spc_1/cubes"


def page_body(ids: list[str], *, page: int, total_pages: int, total: int | None = None) -> dict:
    return {
        "cubes": [cube_json(cube_id=i) for i in ids],
        "pagination": {
            "page": page,
            "limit": 100,
            "total": len(ids) if total is None else total,
            "totalPages": total_pages,
        },
    }


# list -----------------------------------------------------------------------------------------


def test_list_walks_every_page_at_limit_100():
    client, rec = make_client(
        json_response(200, page_body(["a", "b"], page=1, total_pages=3, total=5)),
        json_response(200, page_body(["c", "d"], page=2, total_pages=3, total=5)),
        json_response(200, page_body(["e"], page=3, total_pages=3, total=5)),
    )

    cubes = client.cubes.list()

    assert [c.id for c in cubes] == ["a", "b", "c", "d", "e"]
    assert [r.url.params["page"] for r in rec.requests] == ["1", "2", "3"]
    assert {r.url.params["limit"] for r in rec.requests} == {"100"}
    assert {r.url.path for r in rec.requests} == {PATH}


def test_list_returns_a_cube_once_when_it_shows_up_on_two_pages():
    """A Cube created while the walk runs shifts later ones down a page, so one is seen twice."""
    client, _ = make_client(
        json_response(200, page_body(["a", "b"], page=1, total_pages=2, total=3)),
        json_response(200, page_body(["b", "c"], page=2, total_pages=2, total=3)),
    )

    assert [c.id for c in client.cubes.list()] == ["a", "b", "c"]


def test_list_makes_one_request_when_there_is_one_page():
    client, rec = make_client(json_response(200, page_body(["a"], page=1, total_pages=1)))

    assert [c.id for c in client.cubes.list()] == ["a"]
    assert len(rec.requests) == 1


def test_list_of_an_empty_space_makes_one_request():
    client, rec = make_client(json_response(200, page_body([], page=1, total_pages=0, total=0)))

    assert client.cubes.list() == []
    assert len(rec.requests) == 1


def test_list_sends_the_label_filter_on_every_page():
    client, rec = make_client(
        json_response(200, page_body(["a"], page=1, total_pages=2, total=2)),
        json_response(200, page_body(["b"], page=2, total_pages=2, total=2)),
    )

    cubes = client.cubes.list(labels={"team": "ml", "ci": "run-42"})

    assert [c.id for c in cubes] == ["a", "b"]
    for request in rec.requests:
        assert request.url.params.get_list("label") == ["team=ml", "ci=run-42"]


def test_list_stops_with_the_api_error_when_a_later_page_fails():
    client, _ = make_client(
        json_response(200, page_body(["a"], page=1, total_pages=2, total=2)),
        json_response(503, {"error": "try again"}),
    )

    with pytest.raises(KrovaError) as caught:
        client.cubes.list()

    assert caught.value.status == 503


def test_list_page_returns_one_page_with_its_pagination():
    client, rec = make_client(
        json_response(200, page_body(["a", "b"], page=2, total_pages=4, total=7))
    )

    result = client.cubes.list_page(page=2, limit=2, labels={"team": "ml"})

    request = rec.requests[0]
    assert (request.url.params["page"], request.url.params["limit"]) == ("2", "2")
    assert request.url.params.get_list("label") == ["team=ml"]
    assert [c.id for c in result.cubes] == ["a", "b"]
    assert (result.page, result.limit, result.total, result.total_pages) == (2, 100, 7, 4)


def test_list_page_leaves_page_and_limit_to_the_api_when_not_given():
    client, rec = make_client(json_response(200, page_body(["a"], page=1, total_pages=1)))

    client.cubes.list_page()

    assert "page" not in rec.requests[0].url.params
    assert "limit" not in rec.requests[0].url.params


# wake, restart ----------------------------------------------------------------------------------


def test_wake_and_restart_post_to_their_routes_and_restart_returns_the_job_id():
    client, rec = make_client(
        json_response(200, {"success": True, "cube": cube_json("running")}),
        json_response(200, {"success": True, "jobId": "job_3", "cube": cube_json("running")}),
    )

    assert client.cubes.wake("cub_1") is None
    assert client.cubes.restart("cub_1") == "job_3"

    assert [(r.method, r.url.path) for r in rec.requests] == [
        ("POST", f"{PATH}/cub_1/wake"),
        ("POST", f"{PATH}/cub_1/restart"),
    ]


def test_restart_of_a_cube_that_is_not_running_raises_the_api_error():
    client, _ = make_client(json_response(409, {"error": "Cube is not running"}))

    with pytest.raises(KrovaError) as caught:
        client.cubes.restart("cub_1")

    assert caught.value.status == 409


def test_cube_handle_wake_restart_and_power_off_use_the_cube_id():
    client, rec = make_client(
        json_response(200, {"cube": cube_json("running")}),
        json_response(200, {"success": True, "cube": cube_json("running")}),
        json_response(200, {"success": True, "jobId": "job_3", "cube": cube_json("running")}),
    )
    cube = client.cubes.get("cub_1")

    cube.wake()
    assert cube.restart() == "job_3"

    assert [r.url.path for r in rec.requests[1:]] == [f"{PATH}/cub_1/wake", f"{PATH}/cub_1/restart"]


# restore ----------------------------------------------------------------------------------------


def test_restore_posts_the_snapshot_id():
    client, rec = make_client(json_response(200, {"success": True}))

    assert client.cubes.restore("cub_1", "snap_1") is None

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", f"{PATH}/cub_1/restore")
    assert json.loads(request.content) == {"snapshotId": "snap_1"}


def test_cube_handle_restore_uses_the_cube_id():
    client, rec = make_client(
        json_response(200, {"cube": cube_json("stopped")}),
        json_response(200, {"success": True}),
    )

    client.cubes.get("cub_1").restore("snap_9")

    assert json.loads(rec.requests[1].content) == {"snapshotId": "snap_9"}


# ssh port ---------------------------------------------------------------------------------------


def test_set_ssh_port_puts_the_cube_port():
    client, rec = make_client(json_response(200, {"success": True}))

    assert client.cubes.set_ssh_port("cub_1", 2222) is None

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("PUT", f"{PATH}/cub_1/ssh-port")
    assert json.loads(request.content) == {"cubePort": 2222}


def test_a_rejected_ssh_port_raises_the_api_error():
    client, _ = make_client(json_response(400, {"error": "cubePort must be 1 to 65535"}))

    with pytest.raises(KrovaError) as caught:
        client.cubes.set_ssh_port("cub_1", 0)

    assert caught.value.status == 400


# termination protection -------------------------------------------------------------------------


@pytest.mark.parametrize("on", [True, False])
def test_set_termination_protection_sends_the_flag(on: bool):
    body = {**cube_json("running"), "terminationProtection": on}
    client, rec = make_client(json_response(200, {"cube": body}))

    cube = client.cubes.set_termination_protection("cub_1", on)

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("PATCH", f"{PATH}/cub_1")
    assert json.loads(request.content) == {"terminationProtection": on}
    assert cube.data.termination_protection is on


def test_cube_handle_set_termination_protection_updates_the_handle_in_place():
    client, _ = make_client(
        json_response(200, {"cube": cube_json("running")}),
        json_response(200, {"cube": {**cube_json("running"), "terminationProtection": True}}),
    )
    cube = client.cubes.get("cub_1")

    assert cube.set_termination_protection(True) is cube

    assert cube.data.termination_protection is True


# update -----------------------------------------------------------------------------------------


def test_update_sends_every_patch_field_in_the_api_names():
    client, rec = make_client(json_response(200, {"cube": cube_json("running")}))

    client.cubes.update(
        "cub_1",
        name="renamed",
        termination_protection=False,
        idle_timeout_minutes=30,
        delete_after=120,
        sandbox=False,
        labels={"team": "ml"},
        delete_when_stopped=True,
        idle_action="delete",
        auto_snapshots=False,
        backup_on_delete=False,
    )

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("PATCH", f"{PATH}/cub_1")
    assert json.loads(request.content) == {
        "name": "renamed",
        "terminationProtection": False,
        "idleTimeoutMinutes": 30,
        "deleteAfter": 120,
        "sandbox": False,
        "labels": {"team": "ml"},
        "deleteWhenStopped": True,
        "idleAction": "delete",
        "autoSnapshots": False,
        "backupOnDelete": False,
    }


def test_update_sends_only_the_fields_it_was_given():
    client, rec = make_client(json_response(200, {"cube": cube_json("running")}))

    client.cubes.update("cub_1", auto_snapshots=True)

    assert json.loads(rec.requests[0].content) == {"autoSnapshots": True}


def test_update_with_none_clears_the_nullable_fields():
    client, rec = make_client(json_response(200, {"cube": cube_json("running")}))

    client.cubes.update("cub_1", idle_timeout_minutes=None, delete_after=None)

    assert json.loads(rec.requests[0].content) == {
        "idleTimeoutMinutes": None,
        "deleteAfter": None,
    }


def test_update_with_an_empty_labels_mapping_clears_the_labels():
    client, rec = make_client(json_response(200, {"cube": cube_json("running")}))

    client.cubes.update("cub_1", labels={})

    assert json.loads(rec.requests[0].content) == {"labels": {}}


def test_update_rejects_an_unknown_idle_action_before_sending():
    client, rec = make_client()

    with pytest.raises(ValueError):
        client.cubes.update("cub_1", idle_action="hibernate")  # type: ignore[arg-type]

    assert rec.requests == []


def test_update_sends_the_pause_idle_action():
    client, rec = make_client(json_response(200, {"cube": cube_json("running")}))

    client.cubes.update("cub_1", idle_action="pause")

    assert json.loads(rec.requests[0].content) == {"idleAction": "pause"}


def test_cube_handle_update_updates_the_handle_in_place():
    client, rec = make_client(
        json_response(200, {"cube": cube_json("running")}),
        json_response(200, {"cube": {**cube_json("running"), "name": "renamed"}}),
    )
    cube = client.cubes.get("cub_1")

    assert cube.update(name="renamed", delete_when_stopped=True) is cube

    assert cube.name == "renamed"
    assert json.loads(rec.requests[1].content) == {"name": "renamed", "deleteWhenStopped": True}


def test_the_list_url_has_no_label_when_there_is_no_filter():
    client, rec = make_client(json_response(200, page_body(["a"], page=1, total_pages=1)))

    client.cubes.list()

    assert str(rec.requests[0].url) == f"{BASE}?page=1&limit=100"
