"""TCP port mappings of a Cube: list, add and delete."""

from __future__ import annotations

import json

import pytest
from test_cubes import json_response, make_client, pagination_json

from krova import KrovaError, TcpMappingPage

PATH = "/api/v1/spaces/spc_1/cubes/cub_1/tcp-mappings"


def mapping_json(mapping_id: str = "tcp_1", **overrides: object) -> dict:
    return {
        "id": mapping_id,
        "cubeId": "cub_1",
        "cubePort": 5432,
        "hostPort": 31001,
        "label": None,
        "status": "active",
        "isSsh": False,
        "udpEnabled": True,
        "createdAt": "2026-11-01T09:00:00.000Z",
        "updatedAt": "2026-11-01T09:00:00.000Z",
        "whitelistedIps": [],
        **overrides,
    }


def mappings_body(
    mappings: list[dict],
    *,
    page: int = 1,
    limit: int = 100,
    total: int | None = None,
    total_pages: int = 1,
) -> dict:
    return {
        "tcpMappings": mappings,
        "pagination": pagination_json(
            len(mappings) if total is None else total,
            page=page,
            limit=limit,
            total_pages=total_pages,
        ),
    }


def test_list_returns_the_mappings_of_the_cube():
    body = mappings_body([mapping_json(), mapping_json("tcp_2", cubePort=22, isSsh=True)])
    client, rec = make_client(json_response(200, body))

    mappings = client.tcp_mappings.list("cub_1")

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", PATH)
    assert [(m.id, m.cube_port, m.is_ssh) for m in mappings] == [
        ("tcp_1", 5432, False),
        ("tcp_2", 22, True),
    ]


def test_mappings_list_walks_every_page_at_limit_100():
    client, rec = make_client(
        json_response(200, mappings_body([mapping_json("a")], total_pages=2)),
        json_response(
            200, mappings_body([mapping_json("b")], page=2, total_pages=2)
        ),
    )

    mappings = client.tcp_mappings.list("cub_1")

    assert [m.id for m in mappings] == ["a", "b"]
    assert [r.url.params["page"] for r in rec.requests] == ["1", "2"]
    assert {r.url.params["limit"] for r in rec.requests} == {"100"}


def test_mappings_list_of_a_cube_with_no_mappings_makes_one_request():
    client, rec = make_client(json_response(200, mappings_body([], total_pages=0)))

    assert client.tcp_mappings.list("cub_1") == []
    assert len(rec.requests) == 1


def test_mappings_list_page_returns_one_page_with_its_pagination():
    body = mappings_body([mapping_json("b")], page=2, limit=2, total=7, total_pages=4)
    client, rec = make_client(json_response(200, body))

    result = client.tcp_mappings.list_page("cub_1", page=2, limit=2)

    request = rec.requests[0]
    assert (request.url.params["page"], request.url.params["limit"]) == ("2", "2")
    assert isinstance(result, TcpMappingPage)
    assert [m.id for m in result.tcp_mappings] == ["b"]
    assert (result.page, result.limit, result.total, result.total_pages) == (2, 2, 7, 4)


def test_mappings_list_page_leaves_page_and_limit_to_the_api_when_not_given():
    client, rec = make_client(json_response(200, mappings_body([], total_pages=0)))

    client.tcp_mappings.list_page("cub_1")

    assert "page" not in rec.requests[0].url.params
    assert "limit" not in rec.requests[0].url.params


def test_mappings_list_reads_a_pre_deploy_response_without_pagination_as_one_page():
    body = {"tcpMappings": [mapping_json(), mapping_json("tcp_2")]}
    client, rec = make_client(json_response(200, body))

    mappings = client.tcp_mappings.list("cub_1")

    assert [m.id for m in mappings] == ["tcp_1", "tcp_2"]
    assert len(rec.requests) == 1

    client, _ = make_client(json_response(200, body))
    page = client.tcp_mappings.list_page("cub_1")
    assert [m.id for m in page.tcp_mappings] == ["tcp_1", "tcp_2"]
    assert (page.page, page.limit, page.total, page.total_pages) == (1, 100, 2, 1)


def test_create_sends_only_the_cube_port_by_default():
    client, rec = make_client(json_response(201, {"tcpMapping": mapping_json()}))

    mapping = client.tcp_mappings.create("cub_1", cube_port=5432)

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", PATH)
    assert "idempotency-key" not in request.headers
    assert json.loads(request.content) == {"cubePort": 5432}
    assert mapping.host_port == 31001


def test_create_sends_label_allowlist_udp_and_the_idempotency_key():
    body = mapping_json(label="db", whitelistedIps=[{"id": "w1", "cidr": "203.0.113.0/24"}])
    client, rec = make_client(json_response(201, {"tcpMapping": body}))

    mapping = client.tcp_mappings.create(
        "cub_1",
        cube_port=5432,
        label="db",
        whitelisted_ips=["203.0.113.0/24"],
        udp_enabled=False,
        idempotency_key="once",
    )

    request = rec.requests[0]
    assert request.headers["idempotency-key"] == "once"
    assert json.loads(request.content) == {
        "cubePort": 5432,
        "label": "db",
        "whitelistedIps": ["203.0.113.0/24"],
        "udpEnabled": False,
    }
    assert mapping.label == "db"
    assert [w.cidr for w in mapping.whitelisted_ips] == ["203.0.113.0/24"]


def test_create_sends_an_empty_allowlist_rather_than_dropping_it():
    client, rec = make_client(json_response(201, {"tcpMapping": mapping_json()}))

    client.tcp_mappings.create("cub_1", cube_port=80, whitelisted_ips=[])

    assert json.loads(rec.requests[0].content) == {"cubePort": 80, "whitelistedIps": []}


def test_delete_removes_the_mapping():
    client, rec = make_client(json_response(200, {"success": True}))

    assert client.tcp_mappings.delete("cub_1", "tcp_1") is None

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("DELETE", f"{PATH}/tcp_1")


def test_a_rejected_mapping_raises_the_api_error():
    client, _ = make_client(json_response(400, {"error": "cubePort is required"}))

    with pytest.raises(KrovaError) as caught:
        client.tcp_mappings.create("cub_1", cube_port=0)

    assert caught.value.status == 400
