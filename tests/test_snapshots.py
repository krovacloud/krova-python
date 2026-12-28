"""Snapshots of a Cube: list, create, delete and restore."""

from __future__ import annotations

import json

import pytest
from test_cubes import json_response, make_client, pagination_json

from krova import KrovaError, SnapshotPage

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


def snapshots_body(
    snapshots: list[dict],
    *,
    page: int = 1,
    limit: int = 100,
    total: int | None = None,
    total_pages: int = 1,
) -> dict:
    return {
        "snapshots": snapshots,
        "pagination": pagination_json(
            len(snapshots) if total is None else total,
            page=page,
            limit=limit,
            total_pages=total_pages,
        ),
    }


def test_list_returns_the_snapshots_of_the_cube():
    body = snapshots_body([snapshot_json(), snapshot_json("snap_2", sizeBytes=1024)])
    client, rec = make_client(json_response(200, body))

    snapshots = client.snapshots.list("cub_1")

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", f"{PATH}/snapshots")
    assert [(s.id, s.size_bytes) for s in snapshots] == [("snap_1", None), ("snap_2", 1024)]


def test_snapshots_list_walks_every_page_at_limit_100():
    client, rec = make_client(
        json_response(200, snapshots_body([snapshot_json("a")], total_pages=2)),
        json_response(
            200,
            snapshots_body([snapshot_json("b")], page=2, total_pages=2),
        ),
    )

    snapshots = client.snapshots.list("cub_1")

    assert [s.id for s in snapshots] == ["a", "b"]
    assert [r.url.params["page"] for r in rec.requests] == ["1", "2"]
    assert {r.url.params["limit"] for r in rec.requests} == {"100"}


def test_snapshots_list_of_a_cube_with_no_snapshots_makes_one_request():
    client, rec = make_client(json_response(200, snapshots_body([], total_pages=0)))

    assert client.snapshots.list("cub_1") == []
    assert len(rec.requests) == 1


def test_snapshots_list_page_returns_one_page_with_its_pagination():
    body = snapshots_body(
        [snapshot_json("b")], page=2, limit=2, total=7, total_pages=4
    )
    client, rec = make_client(json_response(200, body))

    result = client.snapshots.list_page("cub_1", page=2, limit=2)

    request = rec.requests[0]
    assert (request.url.params["page"], request.url.params["limit"]) == ("2", "2")
    assert isinstance(result, SnapshotPage)
    assert [s.id for s in result.snapshots] == ["b"]
    assert (result.page, result.limit, result.total, result.total_pages) == (2, 2, 7, 4)


def test_snapshots_list_page_leaves_page_and_limit_to_the_api_when_not_given():
    client, rec = make_client(json_response(200, snapshots_body([], total_pages=0)))

    client.snapshots.list_page("cub_1")

    assert "page" not in rec.requests[0].url.params
    assert "limit" not in rec.requests[0].url.params


def test_snapshots_list_reads_a_pre_deploy_response_without_pagination_as_one_page():
    body = {"snapshots": [snapshot_json(), snapshot_json("snap_2")]}
    client, rec = make_client(json_response(200, body))

    snapshots = client.snapshots.list("cub_1")

    assert [s.id for s in snapshots] == ["snap_1", "snap_2"]
    assert len(rec.requests) == 1

    client, _ = make_client(json_response(200, body))
    page = client.snapshots.list_page("cub_1")
    assert [s.id for s in page.snapshots] == ["snap_1", "snap_2"]
    assert (page.page, page.limit, page.total, page.total_pages) == (1, 100, 2, 1)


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
