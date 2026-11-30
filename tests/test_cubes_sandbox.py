"""Sandbox options: create fields, the PATCH helpers, the label filter and the response fields.

Every request here goes to a mock transport; nothing reaches the network.
"""

from __future__ import annotations

import datetime
import json

import pytest
from test_cubes import BASE, cube_json, json_response, make_client

from krova import KrovaError

CREATE_ARGS = dict(
    name="ci-box",
    image="ubuntu-24.04",
    vcpu=1,
    ram_gb=1,
    disk_gb=10,
    ssh_public_key="k",
)

SANDBOX_FIELDS = {
    "sandbox": True,
    "deleteAfter": 1440,
    "deleteAt": "2026-12-01T10:00:00.000Z",
    "deleteWhenStopped": False,
    "idleAction": "stop",
    "autoSnapshots": False,
    "backupOnDelete": False,
    "labels": {"team": "ml", "ci": "run-42"},
}


def sandbox_cube_json(state: str = "pending", **overrides: object) -> dict:
    return {**cube_json(state), **SANDBOX_FIELDS, **overrides}


def test_create_without_sandbox_options_sends_none_of_them():
    client, rec = make_client(json_response(201, {"cube": cube_json()}))

    client.cubes.create(**CREATE_ARGS)

    body = json.loads(rec.requests[0].content)
    for key in (
        "sandbox",
        "deleteAfter",
        "deleteWhenStopped",
        "idleAction",
        "autoSnapshots",
        "backupOnDelete",
        "labels",
    ):
        assert key not in body


def test_create_sends_every_sandbox_option_in_the_api_names():
    client, rec = make_client(json_response(201, {"cube": sandbox_cube_json()}))

    client.cubes.create(
        **CREATE_ARGS,
        idle_timeout_minutes=30,
        sandbox=True,
        delete_after=120,
        delete_when_stopped=True,
        idle_action="delete",
        auto_snapshots=False,
        backup_on_delete=False,
        labels={"team": "ml", "ci": "run-42"},
    )

    body = json.loads(rec.requests[0].content)
    assert body["idleTimeoutMinutes"] == 30
    assert body["sandbox"] is True
    assert body["deleteAfter"] == 120
    assert body["deleteWhenStopped"] is True
    assert body["idleAction"] == "delete"
    assert body["autoSnapshots"] is False
    assert body["backupOnDelete"] is False
    assert body["labels"] == {"team": "ml", "ci": "run-42"}


def test_create_sends_false_values_rather_than_dropping_them():
    client, rec = make_client(json_response(201, {"cube": cube_json()}))

    client.cubes.create(**CREATE_ARGS, sandbox=False, delete_when_stopped=False, labels={})

    body = json.loads(rec.requests[0].content)
    assert body["sandbox"] is False
    assert body["deleteWhenStopped"] is False
    assert body["labels"] == {}


def test_create_rejects_an_unknown_idle_action_before_sending():
    client, rec = make_client()

    with pytest.raises(ValueError):
        client.cubes.create(**CREATE_ARGS, idle_action="pause")  # type: ignore[arg-type]

    assert rec.requests == []


def test_cube_exposes_the_sandbox_response_fields():
    client, _ = make_client(json_response(201, {"cube": sandbox_cube_json()}))

    cube = client.cubes.create(**CREATE_ARGS, sandbox=True)

    assert cube.sandbox is True
    assert cube.delete_after == 1440
    assert cube.delete_at == datetime.datetime(2026, 12, 1, 10, 0, tzinfo=datetime.UTC)
    assert cube.delete_when_stopped is False
    assert cube.idle_action == "stop"
    assert cube.auto_snapshots is False
    assert cube.backup_on_delete is False
    assert cube.labels == {"team": "ml", "ci": "run-42"}


def test_a_permanent_cube_reports_no_deadline_and_no_labels():
    client, _ = make_client(json_response(200, {"cube": cube_json("running")}))

    cube = client.cubes.get("cub_1")

    assert cube.sandbox is False
    assert cube.delete_after is None
    assert cube.delete_at is None
    assert cube.delete_when_stopped is False
    assert cube.idle_action == "stop"
    assert cube.auto_snapshots is True
    assert cube.backup_on_delete is True
    assert cube.labels == {}


def test_cube_labels_is_a_copy():
    client, _ = make_client(json_response(200, {"cube": sandbox_cube_json("running")}))
    cube = client.cubes.get("cub_1")

    cube.labels["team"] = "changed"

    assert cube.labels["team"] == "ml"


def test_set_delete_after_sends_the_minutes_and_is_the_keep_alive():
    renewed = sandbox_cube_json("running", deleteAfter=60, deleteAt="2026-12-01T11:00:00.000Z")
    client, rec = make_client(json_response(200, {"cube": renewed}))

    cube = client.cubes.set_delete_after("cub_1", 60)

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("PATCH", "/api/v1/spaces/spc_1/cubes/cub_1")
    assert json.loads(request.content) == {"deleteAfter": 60}
    assert cube.delete_after == 60
    assert cube.delete_at is not None and cube.delete_at.hour == 11


def test_set_delete_after_none_sends_null_to_remove_the_deadline():
    client, rec = make_client(json_response(200, {"cube": cube_json("running")}))

    cube = client.cubes.set_delete_after("cub_1", None)

    assert json.loads(rec.requests[0].content) == {"deleteAfter": None}
    assert cube.delete_at is None


def test_cube_handle_set_delete_after_updates_the_handle_in_place():
    client, rec = make_client(
        json_response(200, {"cube": sandbox_cube_json("running")}),
        json_response(200, {"cube": sandbox_cube_json("running", deleteAfter=90)}),
    )
    cube = client.cubes.get("cub_1")

    assert cube.set_delete_after(90) is cube

    assert cube.delete_after == 90
    assert json.loads(rec.requests[1].content) == {"deleteAfter": 90}


@pytest.mark.parametrize("on", [True, False])
def test_set_sandbox_sends_the_flag(on: bool):
    body = sandbox_cube_json("running") if on else cube_json("running")
    client, rec = make_client(json_response(200, {"cube": body}))

    cube = client.cubes.set_sandbox("cub_1", on)

    assert json.loads(rec.requests[0].content) == {"sandbox": on}
    assert cube.sandbox is on


def test_cube_handle_set_sandbox_false_makes_the_cube_permanent():
    client, rec = make_client(
        json_response(200, {"cube": sandbox_cube_json("running")}),
        json_response(200, {"cube": cube_json("running")}),
    )
    cube = client.cubes.get("cub_1")

    assert cube.set_sandbox(False) is cube

    assert cube.sandbox is False
    assert cube.auto_snapshots is True
    assert json.loads(rec.requests[1].content) == {"sandbox": False}


def test_set_labels_replaces_the_whole_map():
    client, rec = make_client(json_response(200, {"cube": sandbox_cube_json("running")}))

    cube = client.cubes.set_labels("cub_1", {"team": "ml", "ci": "run-42"})

    assert json.loads(rec.requests[0].content) == {"labels": {"team": "ml", "ci": "run-42"}}
    assert cube.labels == {"team": "ml", "ci": "run-42"}


def test_set_labels_with_an_empty_mapping_clears_them():
    client, rec = make_client(json_response(200, {"cube": cube_json("running")}))

    cube = client.cubes.set_labels("cub_1", {})

    assert json.loads(rec.requests[0].content) == {"labels": {}}
    assert cube.labels == {}


def test_cube_handle_set_labels_updates_the_handle_in_place():
    client, _ = make_client(
        json_response(200, {"cube": cube_json("running")}),
        json_response(200, {"cube": sandbox_cube_json("running", labels={"a": "b"})}),
    )
    cube = client.cubes.get("cub_1")

    assert cube.set_labels({"a": "b"}) is cube

    assert cube.labels == {"a": "b"}


def test_a_rejected_sandbox_option_raises_the_api_error():
    message = "A Cube with termination protection can't have an auto-delete."
    client, _ = make_client(json_response(400, {"error": message}))

    with pytest.raises(KrovaError) as caught:
        client.cubes.set_delete_after("cub_1", 60)

    assert caught.value.status == 400
    assert "termination protection" in caught.value.message


def test_a_sandbox_option_on_a_cube_being_deleted_is_a_409():
    client, _ = make_client(json_response(409, {"error": "That Cube is being deleted."}))

    with pytest.raises(KrovaError) as caught:
        client.cubes.set_sandbox("cub_1", True)

    assert caught.value.status == 409


def test_list_without_labels_sends_no_label_parameter():
    page = {"page": 1, "limit": 50, "total": 1, "totalPages": 1}
    client, rec = make_client(json_response(200, {"cubes": [cube_json()], "pagination": page}))

    client.cubes.list()

    assert str(rec.requests[0].url) == BASE


def test_list_with_an_empty_labels_mapping_sends_no_label_parameter():
    page = {"page": 1, "limit": 50, "total": 0, "totalPages": 1}
    client, rec = make_client(json_response(200, {"cubes": [], "pagination": page}))

    client.cubes.list(labels={})

    assert str(rec.requests[0].url) == BASE


def test_list_filters_by_labels_with_one_label_parameter_per_pair():
    page = {"page": 1, "limit": 50, "total": 1, "totalPages": 1}
    body = {"cubes": [sandbox_cube_json("running", id="a")], "pagination": page}
    client, rec = make_client(json_response(200, body))

    cubes = client.cubes.list(labels={"team": "ml", "ci": "run-42"})

    request = rec.requests[0]
    assert request.url.path == "/api/v1/spaces/spc_1/cubes"
    assert request.url.params.get_list("label") == ["team=ml", "ci=run-42"]
    assert [c.id for c in cubes] == ["a"]


def test_list_label_filter_keeps_an_empty_value():
    page = {"page": 1, "limit": 50, "total": 0, "totalPages": 1}
    client, rec = make_client(json_response(200, {"cubes": [], "pagination": page}))

    client.cubes.list(labels={"flag": ""})

    assert rec.requests[0].url.params.get_list("label") == ["flag="]


def test_list_label_filter_503_raises_the_api_error():
    message = "Krova is still applying an update that adds labels. Try again in a minute."
    client, _ = make_client(json_response(503, {"error": message}, {"Retry-After": "30"}))

    with pytest.raises(KrovaError) as caught:
        client.cubes.list(labels={"team": "ml"})

    assert caught.value.status == 503


SANDBOX_KEYS = tuple(SANDBOX_FIELDS)


def todays_cube_json(state: str = "running", cube_id: str = "cub_1") -> dict:
    """A Cube as the API sends it before the sandbox options are deployed."""
    body = cube_json(state, cube_id)
    for key in SANDBOX_KEYS:
        del body[key]
    return body


def test_a_cube_without_the_sandbox_fields_parses_and_reads_none():
    client, _ = make_client(json_response(200, {"cube": todays_cube_json()}))

    cube = client.cubes.get("cub_1")

    assert cube.state == "running"
    assert cube.sandbox is None
    assert cube.delete_after is None
    assert cube.delete_at is None
    assert cube.delete_when_stopped is None
    assert cube.idle_action is None
    assert cube.auto_snapshots is None
    assert cube.backup_on_delete is None
    assert cube.labels is None


@pytest.mark.parametrize("key", SANDBOX_KEYS)
def test_each_sandbox_field_is_optional_on_its_own(key: str):
    body = sandbox_cube_json("running")
    del body[key]
    client, _ = make_client(json_response(200, {"cube": body}))

    cube = client.cubes.get("cub_1")

    assert cube.id == "cub_1"
    assert cube.data.to_dict().get(key) is None


def test_every_call_that_returns_a_cube_parses_todays_payload():
    page = {"page": 1, "limit": 50, "total": 1, "totalPages": 1}
    client, _ = make_client(
        json_response(201, {"cube": todays_cube_json("pending")}),
        json_response(200, {"cubes": [todays_cube_json("running", "a")], "pagination": page}),
        json_response(200, {"cube": todays_cube_json()}),
        json_response(200, {"cube": todays_cube_json()}),
        json_response(200, {"cube": todays_cube_json()}),
    )
    args = dict(name="a", image="ubuntu-24.04", vcpu=1, ram_gb=1, disk_gb=10, ssh_public_key="k")

    created = client.cubes.create(**args)
    listed = client.cubes.list()
    renamed = client.cubes.rename("cub_1", "x")
    refreshed = client.cubes.get("cub_1").refresh()

    assert created.sandbox is None
    assert [c.sandbox for c in listed] == [None]
    assert renamed.labels is None
    assert refreshed.delete_at is None
