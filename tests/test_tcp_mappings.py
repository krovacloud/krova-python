"""TCP port mappings of a Cube: list, add and delete."""

from __future__ import annotations

import json

import pytest
from test_cubes import json_response, make_client

from krova import KrovaError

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


def test_list_returns_the_mappings_of_the_cube():
    body = {"tcpMappings": [mapping_json(), mapping_json("tcp_2", cubePort=22, isSsh=True)]}
    client, rec = make_client(json_response(200, body))

    mappings = client.tcp_mappings.list("cub_1")

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", PATH)
    assert [(m.id, m.cube_port, m.is_ssh) for m in mappings] == [
        ("tcp_1", 5432, False),
        ("tcp_2", 22, True),
    ]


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
