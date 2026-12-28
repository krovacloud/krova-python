"""Create from a snapshot, snapshot templates, and the templates resource."""

from __future__ import annotations

import json

import pytest
from test_cubes import cube_json, json_response, make_client, pagination_json

from krova import KrovaError, TemplatePage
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
        "labels": {},
        "sourceCubeId": "cub_1",
        "spaceId": "spc_1",
        "completedAt": "2026-12-04T09:05:00.000Z",
        **overrides,
    }


SIZE = {"vcpu": 2, "ram_gb": 4, "disk_gb": 40}
KEY = "ssh-ed25519 AAAA"


def templates_body(
    templates: list[dict],
    *,
    page: int = 1,
    limit: int = 100,
    total: int | None = None,
    total_pages: int = 1,
) -> dict:
    return {
        "templates": templates,
        "pagination": pagination_json(
            len(templates) if total is None else total,
            page=page,
            limit=limit,
            total_pages=total_pages,
        ),
    }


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


def test_set_template_can_replace_the_labels_in_the_same_call():
    client, rec = make_client(
        json_response(200, {"snapshot": snapshot_json(labels={"spec-hash": "h1-x"})})
    )

    client.snapshots.set_template("cub_1", "snap_1", True, labels={"spec-hash": "h1-x"})

    assert json.loads(rec.requests[0].content) == {
        "isTemplate": True,
        "labels": {"spec-hash": "h1-x"},
    }


def test_set_template_needs_a_real_boolean():
    client, rec = make_client()

    with pytest.raises(TypeError, match="is_template"):
        client.snapshots.set_template("cub_1", "snap_1", "yes")  # type: ignore[arg-type]
    assert rec.requests == []


def test_templates_list_returns_the_spaces_templates():
    body = templates_body([snapshot_json(), snapshot_json("snap_2", sourceCubeId="cub_2")])
    client, rec = make_client(json_response(200, body))

    templates = client.templates.list()

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", f"{SPACE}/templates")
    assert [(t.id, t.is_template, t.source_cube_id) for t in templates] == [
        ("snap_1", True, "cub_1"),
        ("snap_2", True, "cub_2"),
    ]


def test_templates_list_sends_labels_as_repeated_label_terms():
    client, rec = make_client(json_response(200, templates_body([])))

    client.templates.list(labels={"spec-hash": "h1-x", "team": "ml"})

    assert rec.requests[0].url.params.get_list("label") == ["spec-hash=h1-x", "team=ml"]


def test_templates_list_walks_every_page_at_limit_100_with_its_labels():
    client, rec = make_client(
        json_response(
            200,
            templates_body([snapshot_json("a")], total_pages=2),
        ),
        json_response(
            200,
            templates_body([snapshot_json("b")], page=2, total_pages=2),
        ),
    )

    templates = client.templates.list(labels={"team": "ml"})

    assert [t.id for t in templates] == ["a", "b"]
    assert [r.url.params["page"] for r in rec.requests] == ["1", "2"]
    for request in rec.requests:
        assert request.url.params["limit"] == "100"
        assert request.url.params.get_list("label") == ["team=ml"]


def test_templates_list_of_an_empty_space_makes_one_request():
    client, rec = make_client(json_response(200, templates_body([], total_pages=0)))

    assert client.templates.list() == []
    assert len(rec.requests) == 1


def test_templates_list_page_returns_one_page_with_its_pagination():
    body = templates_body([snapshot_json("b")], page=2, limit=2, total=7, total_pages=4)
    client, rec = make_client(json_response(200, body))

    result = client.templates.list_page(page=2, limit=2, labels={"team": "ml"})

    request = rec.requests[0]
    assert (request.url.params["page"], request.url.params["limit"]) == ("2", "2")
    assert request.url.params.get_list("label") == ["team=ml"]
    assert isinstance(result, TemplatePage)
    assert [t.id for t in result.templates] == ["b"]
    assert (result.page, result.limit, result.total, result.total_pages) == (2, 2, 7, 4)


def test_templates_list_page_leaves_page_and_limit_to_the_api_when_not_given():
    client, rec = make_client(json_response(200, templates_body([])))

    client.templates.list_page()

    assert "page" not in rec.requests[0].url.params
    assert "limit" not in rec.requests[0].url.params


def test_templates_list_reads_a_pre_deploy_response_without_pagination_as_one_page():
    body = {"templates": [snapshot_json(), snapshot_json("snap_2")]}
    client, rec = make_client(json_response(200, body))

    templates = client.templates.list()

    assert [t.id for t in templates] == ["snap_1", "snap_2"]
    assert len(rec.requests) == 1

    client, _ = make_client(json_response(200, body))
    page = client.templates.list_page()
    assert [t.id for t in page.templates] == ["snap_1", "snap_2"]
    assert (page.page, page.limit, page.total, page.total_pages) == (1, 100, 2, 1)


def test_templates_delete_takes_the_template_and_calls_the_snapshot_delete_route():
    client, rec = make_client(
        json_response(200, templates_body([snapshot_json(sourceCubeId="cub_9")])),
        json_response(200, {"success": True}),
    )
    template = client.templates.list()[0]

    assert client.templates.delete(template) is None

    request = rec.requests[1]
    assert (request.method, request.url.path) == (
        "DELETE",
        f"{SPACE}/cubes/cub_9/snapshots/snap_1",
    )


def test_templates_delete_takes_an_id_with_its_source_cube():
    client, rec = make_client(json_response(200, {"success": True}))

    client.templates.delete("snap_1", source_cube_id="cub_1")

    request = rec.requests[0]
    assert (request.method, request.url.path) == (
        "DELETE",
        f"{SPACE}/cubes/cub_1/snapshots/snap_1",
    )


def test_templates_delete_needs_the_source_cube_and_sends_nothing_without_it():
    client, rec = make_client()
    orphan = Snapshot.from_dict(snapshot_json(sourceCubeId=None, spaceId="spc_1", completedAt=None))

    with pytest.raises(ValueError, match="source_cube_id"):
        client.templates.delete("snap_1")
    with pytest.raises(ValueError, match="source_cube_id"):
        client.templates.delete(orphan)
    assert rec.requests == []


def test_templates_delete_raises_on_not_found():
    client, _ = make_client(json_response(404, {"error": "Snapshot not found"}))

    with pytest.raises(KrovaError) as caught:
        client.templates.delete("snap_x", source_cube_id="cub_1")
    assert caught.value.status == 404


def test_the_template_route_for_delete_is_gone_from_the_spec():
    import json
    from pathlib import Path

    spec = json.loads((Path(__file__).resolve().parent.parent / "openapi.json").read_text())

    assert "/spaces/{spaceId}/templates/{snapshotId}" not in spec["paths"]


def test_create_from_a_snapshot_may_leave_the_disk_out_so_it_defaults_to_the_sources():
    client, rec = make_client(json_response(201, {"cube": cube_json()}))

    client.cubes.create(name="fork", snapshot_id="snap_1", ssh_public_key=KEY, vcpu=2, ram_gb=4)

    assert json.loads(rec.requests[0].content)["resources"] == {"vcpu": 2, "ramGb": 4}


def test_create_from_an_image_still_needs_the_disk_and_sends_nothing_without_it():
    client, rec = make_client()

    with pytest.raises(ValueError, match="disk_gb"):
        client.cubes.create(
            name="a", image="ubuntu-24.04", ssh_public_key=KEY, vcpu=2, ram_gb=4
        )
    assert rec.requests == []
