"""Snapshots of a Cube: list, create, delete and restore."""

from __future__ import annotations

import json

import pytest
from test_cubes import json_response, make_client

from krova import KrovaError

PATH = "/api/v1/spaces/spc_1/cubes/cub_1"


def snapshot_json(snapshot_id: str = "snap_1", **overrides: object) -> dict:
    return {
        "id": snapshot_id,
        "cubeId": "cub_1",
        "name": "before-upgrade",
        "sizeBytes": None,
        "status": "pending",
        "kind": "manual",
        "createdAt": "2026-11-01T09:00:00.000Z",
        "isTemplate": False,
        "labels": {},
        "sourceCubeId": "cub_1",
        "spaceId": "spc_1",
        "completedAt": None,
        **overrides,
    }


def test_list_returns_the_snapshots_of_the_cube():
    body = {"snapshots": [snapshot_json(), snapshot_json("snap_2", sizeBytes=1024)]}
    client, rec = make_client(json_response(200, body))

    snapshots = client.snapshots.list("cub_1")

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", f"{PATH}/snapshots")
    assert [(s.id, s.size_bytes) for s in snapshots] == [("snap_1", None), ("snap_2", 1024)]


def test_create_without_a_name_sends_no_body_fields():
    client, rec = make_client(json_response(201, {"snapshot": snapshot_json()}))

    snapshot = client.snapshots.create("cub_1")

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", f"{PATH}/snapshots")
    assert "idempotency-key" not in request.headers
    assert not request.content or json.loads(request.content) == {}
    assert snapshot.id == "snap_1"


def test_create_sends_the_name_and_the_idempotency_key():
    client, rec = make_client(json_response(201, {"snapshot": snapshot_json()}))

    client.snapshots.create("cub_1", name="before-upgrade", idempotency_key="once")

    request = rec.requests[0]
    assert request.headers["idempotency-key"] == "once"
    assert json.loads(request.content) == {"name": "before-upgrade"}


def test_delete_removes_the_snapshot():
    client, rec = make_client(json_response(200, {"success": True}))

    assert client.snapshots.delete("cub_1", "snap_1") is None

    assert (rec.requests[0].method, rec.requests[0].url.path) == (
        "DELETE",
        f"{PATH}/snapshots/snap_1",
    )


def test_restore_posts_the_snapshot_id():
    client, rec = make_client(json_response(200, {"success": True}))

    assert client.snapshots.restore("cub_1", "snap_1") is None

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", f"{PATH}/restore")
    assert json.loads(request.content) == {"snapshotId": "snap_1"}


def test_a_snapshot_limit_raises_the_api_error():
    client, _ = make_client(json_response(403, {"error": "Snapshot limit reached"}))

    with pytest.raises(KrovaError) as caught:
        client.snapshots.create("cub_1")

    assert caught.value.status == 403
