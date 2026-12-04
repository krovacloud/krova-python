"""Create from a snapshot, snapshot templates, and the templates resource."""

from __future__ import annotations

import json

import pytest
from test_cubes import cube_json, json_response, make_client

from krova import KrovaError
from krova.models import Snapshot

SPACE = "/api/v1/spaces/spc_1"


def snapshot_json(snapshot_id: str = "snap_1", **overrides: object) -> dict:
    return {
        "id": snapshot_id,
        "cubeId": "cub_1",
        "name": "golden",
        "sizeBytes": 2048,
        "status": "completed",
        "kind": "manual",
        "createdAt": "2026-12-04T09:00:00.000Z",
        "isTemplate": True,
        "sourceCubeId": "cub_1",
        **overrides,
    }


SIZE = {"vcpu": 2, "ram_gb": 4, "disk_gb": 40}
KEY = "ssh-ed25519 AAAA"


def test_create_from_a_snapshot_sends_snapshot_id_and_no_image():
    client, rec = make_client(json_response(201, {"cube": cube_json()}))

    client.cubes.create(name="fork", snapshot_id="snap_1", ssh_public_key=KEY, **SIZE)

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", f"{SPACE}/cubes")
    body = json.loads(request.content)
    assert body["snapshotId"] == "snap_1"
    assert "image" not in body
    assert body["resources"] == {"vcpu": 2, "ramGb": 4, "diskGb": 40}


def test_create_from_a_snapshot_takes_an_idempotency_key():
    client, rec = make_client(json_response(201, {"cube": cube_json()}))

    client.cubes.create(
        name="fork",
        snapshot_id="snap_1",
        ssh_public_key="ssh-ed25519 AAAA",
        idempotency_key="once",
        **SIZE,
    )

    assert rec.requests[0].headers["idempotency-key"] == "once"


def test_a_plain_create_sends_no_snapshot_id():
    client, rec = make_client(json_response(201, {"cube": cube_json()}))

    client.cubes.create(name="a", image="ubuntu-24.04", ssh_public_key="ssh-ed25519 AAAA", **SIZE)

    body = json.loads(rec.requests[0].content)
    assert body["image"] == "ubuntu-24.04"
    assert "snapshotId" not in body


def test_image_and_snapshot_id_together_are_refused_before_sending():
    client, rec = make_client()

    with pytest.raises(ValueError, match="image or snapshot_id"):
        client.cubes.create(
            name="a",
            image="ubuntu-24.04",
            snapshot_id="snap_1",
            ssh_public_key="ssh-ed25519 AAAA",
            **SIZE,
        )
    assert rec.requests == []


def test_neither_image_nor_snapshot_id_is_refused_before_sending():
    client, rec = make_client()

    with pytest.raises(ValueError, match="image or snapshot_id"):
        client.cubes.create(name="a", ssh_public_key="ssh-ed25519 AAAA", **SIZE)
    assert rec.requests == []


def test_set_template_patches_the_snapshot_with_the_flag():
    client, rec = make_client(json_response(200, {"snapshot": snapshot_json()}))

    snapshot = client.snapshots.set_template("cub_1", "snap_1", True)

    request = rec.requests[0]
    assert (request.method, request.url.path) == (
        "PATCH",
        f"{SPACE}/cubes/cub_1/snapshots/snap_1",
    )
    assert json.loads(request.content) == {"isTemplate": True}
    assert isinstance(snapshot, Snapshot)
    assert (snapshot.is_template, snapshot.source_cube_id) == (True, "cub_1")


def test_set_template_false_sends_false_rather_than_dropping_it():
    client, rec = make_client(json_response(200, {"snapshot": snapshot_json(isTemplate=False)}))

    snapshot = client.snapshots.set_template("cub_1", "snap_1", False)

    assert json.loads(rec.requests[0].content) == {"isTemplate": False}
    assert snapshot.is_template is False


def test_set_template_needs_a_real_boolean():
    client, rec = make_client()

    with pytest.raises(TypeError, match="is_template"):
        client.snapshots.set_template("cub_1", "snap_1", "yes")  # type: ignore[arg-type]
    assert rec.requests == []


def test_templates_list_returns_the_spaces_templates():
    body = {"templates": [snapshot_json(), snapshot_json("snap_2", sourceCubeId="cub_2")]}
    client, rec = make_client(json_response(200, body))

    templates = client.templates.list()

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", f"{SPACE}/templates")
    assert [(t.id, t.is_template, t.source_cube_id) for t in templates] == [
        ("snap_1", True, "cub_1"),
        ("snap_2", True, "cub_2"),
    ]


def test_templates_delete_removes_the_template_by_snapshot_id():
    client, rec = make_client(json_response(200, {"success": True}))

    assert client.templates.delete("snap_1") is None

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("DELETE", f"{SPACE}/templates/snap_1")


def test_templates_delete_raises_on_not_found():
    client, _ = make_client(json_response(404, {"error": "Template not found"}))

    with pytest.raises(KrovaError) as caught:
        client.templates.delete("snap_x")
    assert caught.value.status == 404
