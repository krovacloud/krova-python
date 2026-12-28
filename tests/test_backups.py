"""Backups and backup shares: list, get, download, share, accept, decline and cancel."""

from __future__ import annotations

import json

import pytest
from test_cubes import json_response, make_client, pagination_json

from krova import BackupPage, BackupSharePage, KrovaError

API = "/api/v1/spaces/spc_1"


def backup_json(backup_id: str = "bak_1", **overrides: object) -> dict:
    return {
        "id": backup_id,
        "name": "agent-box backup",
        "status": "complete",
        "originalCubeId": "cub_1",
        "originalCubeName": "agent-box",
        "sizeBytes": 2048,
        "diskSizeGb": 40,
        "config": {
            "vcpus": 2,
            "ramMb": 4096,
            "diskLimitGb": 40,
            "imageId": "ubuntu-24.04",
            "regionId": "r1",
            "regionName": "US East",
            "domains": [],
            "tcpPorts": [],
        },
        "sharedFromBackupId": None,
        "redeployedCubeId": None,
        "completedAt": "2026-11-01T09:10:00.000Z",
        "createdAt": "2026-11-01T09:00:00.000Z",
        **overrides,
    }


def share_json(share_id: str = "shr_1", status: str = "pending") -> dict:
    return {
        "id": share_id,
        "status": status,
        "backupId": "bak_1",
        "backupName": "agent-box backup",
        "sourceSpaceId": "spc_1",
        "destinationSpaceId": "spc_2",
        "counterpartySpaceName": "Other",
        "copyBackupId": None,
        "expiresAt": "2026-11-03T09:00:00.000Z",
        "createdAt": "2026-11-01T09:00:00.000Z",
    }


def test_list_returns_the_backups_of_the_space():
    body = {"backups": [backup_json(), backup_json("b2")], "pagination": pagination_json(2)}
    client, rec = make_client(json_response(200, body))

    backups = client.backups.list()

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", f"{API}/backups")
    assert [b.id for b in backups] == ["bak_1", "b2"]
    assert backups[0].status.value == "complete"


def test_backups_list_walks_every_page_at_limit_100():
    client, rec = make_client(
        json_response(
            200,
            {"backups": [backup_json("a")], "pagination": pagination_json(2, total_pages=2)},
        ),
        json_response(
            200,
            {
                "backups": [backup_json("b")],
                "pagination": pagination_json(2, page=2, total_pages=2),
            },
        ),
    )

    backups = client.backups.list()

    assert [b.id for b in backups] == ["a", "b"]
    assert [r.url.params["page"] for r in rec.requests] == ["1", "2"]
    assert {r.url.params["limit"] for r in rec.requests} == {"100"}


def test_backups_list_of_an_empty_space_makes_one_request():
    client, rec = make_client(
        json_response(
            200, {"backups": [], "pagination": pagination_json(0, total_pages=0)}
        )
    )

    assert client.backups.list() == []
    assert len(rec.requests) == 1


def test_backups_list_page_returns_one_page_with_its_pagination():
    body = {
        "backups": [backup_json("b")],
        "pagination": pagination_json(7, page=2, limit=2, total_pages=4),
    }
    client, rec = make_client(json_response(200, body))

    result = client.backups.list_page(page=2, limit=2)

    request = rec.requests[0]
    assert (request.url.params["page"], request.url.params["limit"]) == ("2", "2")
    assert isinstance(result, BackupPage)
    assert [b.id for b in result.backups] == ["b"]
    assert (result.page, result.limit, result.total, result.total_pages) == (2, 2, 7, 4)


def test_backups_list_page_leaves_page_and_limit_to_the_api_when_not_given():
    client, rec = make_client(
        json_response(200, {"backups": [], "pagination": pagination_json(0, total_pages=0)})
    )

    client.backups.list_page()

    assert "page" not in rec.requests[0].url.params
    assert "limit" not in rec.requests[0].url.params


def test_backups_list_reads_a_pre_deploy_response_without_pagination_as_one_page():
    body = {"backups": [backup_json(), backup_json("b2")]}
    client, rec = make_client(json_response(200, body))

    backups = client.backups.list()

    assert [b.id for b in backups] == ["bak_1", "b2"]
    assert len(rec.requests) == 1

    client, _ = make_client(json_response(200, body))
    page = client.backups.list_page()
    assert [b.id for b in page.backups] == ["bak_1", "b2"]
    assert (page.page, page.limit, page.total, page.total_pages) == (1, 100, 2, 1)


def test_get_returns_one_backup():
    client, rec = make_client(json_response(200, {"backup": backup_json()}))

    backup = client.backups.get("bak_1")

    assert rec.requests[0].url.path == f"{API}/backups/bak_1"
    assert (backup.original_cube_name, backup.size_bytes) == ("agent-box", 2048)


def test_download_returns_a_short_lived_url():
    body = {
        "url": "https://storage.example.test/bak_1.cube?sig=x",
        "filename": "agent-box.cube",
        "sizeBytes": 2048,
        "expiresAt": "2026-11-01T09:15:00.000Z",
    }
    client, rec = make_client(json_response(200, body))

    download = client.backups.download("bak_1")

    assert rec.requests[0].url.path == f"{API}/backups/bak_1/download"
    assert (download.url, download.filename, download.size_bytes) == (
        "https://storage.example.test/bak_1.cube?sig=x",
        "agent-box.cube",
        2048,
    )


def test_share_offers_a_copy_to_another_space():
    client, rec = make_client(json_response(201, {"share": share_json()}))

    share = client.backups.share("bak_1", destination_space_id="spc_2", idempotency_key="once")

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", f"{API}/backups/bak_1/shares")
    assert request.headers["idempotency-key"] == "once"
    assert json.loads(request.content) == {"destinationSpaceId": "spc_2"}
    assert (share.id, share.status.value) == ("shr_1", "pending")


def test_share_sends_no_idempotency_key_by_default():
    client, rec = make_client(json_response(201, {"share": share_json()}))

    client.backups.share("bak_1", destination_space_id="spc_2")

    assert "idempotency-key" not in rec.requests[0].headers


def test_backup_shares_list_returns_incoming_and_outgoing():
    body = {
        "incoming": [share_json("in_1")],
        "outgoing": [share_json("out_1")],
        "pagination": {"incoming": pagination_json(1), "outgoing": pagination_json(1)},
    }
    client, rec = make_client(json_response(200, body))

    shares = client.backup_shares.list()

    assert rec.requests[0].url.path == f"{API}/backup-shares"
    assert [s.id for s in shares.incoming] == ["in_1"]
    assert [s.id for s in shares.outgoing] == ["out_1"]


def test_backup_shares_list_walks_both_sides_across_pages():
    client, rec = make_client(
        json_response(
            200,
            {
                "incoming": [share_json("in_1")],
                "outgoing": [share_json("out_1")],
                "pagination": {
                    "incoming": pagination_json(2, total_pages=2),
                    "outgoing": pagination_json(1),
                },
            },
        ),
        json_response(
            200,
            {
                "incoming": [share_json("in_2")],
                "outgoing": [],
                "pagination": {
                    "incoming": pagination_json(2, page=2, total_pages=2),
                    "outgoing": pagination_json(1, page=2),
                },
            },
        ),
    )

    shares = client.backup_shares.list()

    assert [s.id for s in shares.incoming] == ["in_1", "in_2"]
    assert [s.id for s in shares.outgoing] == ["out_1"]
    assert [r.url.params["page"] for r in rec.requests] == ["1", "2"]
    assert {r.url.params["limit"] for r in rec.requests} == {"100"}
    assert (shares.pagination.incoming.total, shares.pagination.outgoing.total) == (2, 1)


def test_backup_shares_list_of_an_empty_space_makes_one_request():
    body = {
        "incoming": [],
        "outgoing": [],
        "pagination": {
            "incoming": pagination_json(0, total_pages=0),
            "outgoing": pagination_json(0, total_pages=0),
        },
    }
    client, rec = make_client(json_response(200, body))

    shares = client.backup_shares.list()

    assert (shares.incoming, shares.outgoing) == ([], [])
    assert len(rec.requests) == 1


def test_backup_shares_list_page_carries_each_sides_nested_pagination():
    body = {
        "incoming": [share_json("in_2")],
        "outgoing": [share_json("out_3")],
        "pagination": {
            "incoming": pagination_json(5, page=2, limit=2, total_pages=3),
            "outgoing": pagination_json(4, page=2, limit=2, total_pages=2),
        },
    }
    client, rec = make_client(json_response(200, body))

    result = client.backup_shares.list_page(page=2, limit=2)

    request = rec.requests[0]
    assert (request.url.params["page"], request.url.params["limit"]) == ("2", "2")
    assert isinstance(result, BackupSharePage)
    assert [s.id for s in result.incoming] == ["in_2"]
    assert [s.id for s in result.outgoing] == ["out_3"]
    assert (
        result.incoming_pagination.page,
        result.incoming_pagination.limit,
        result.incoming_pagination.total,
        result.incoming_pagination.total_pages,
    ) == (2, 2, 5, 3)
    assert (
        result.outgoing_pagination.page,
        result.outgoing_pagination.limit,
        result.outgoing_pagination.total,
        result.outgoing_pagination.total_pages,
    ) == (2, 2, 4, 2)


def test_backup_shares_list_page_leaves_page_and_limit_to_the_api_when_not_given():
    body = {
        "incoming": [],
        "outgoing": [],
        "pagination": {
            "incoming": pagination_json(0, total_pages=0),
            "outgoing": pagination_json(0, total_pages=0),
        },
    }
    client, rec = make_client(json_response(200, body))

    client.backup_shares.list_page()

    assert "page" not in rec.requests[0].url.params
    assert "limit" not in rec.requests[0].url.params


def test_backup_shares_list_reads_a_pre_deploy_response_without_pagination_as_one_page():
    body = {"incoming": [share_json("in_1")], "outgoing": [share_json("out_1")]}
    client, rec = make_client(json_response(200, body))

    shares = client.backup_shares.list()

    assert [s.id for s in shares.incoming] == ["in_1"]
    assert [s.id for s in shares.outgoing] == ["out_1"]
    assert len(rec.requests) == 1

    client, _ = make_client(json_response(200, body))
    page = client.backup_shares.list_page()
    assert [s.id for s in page.incoming] == ["in_1"]
    assert [s.id for s in page.outgoing] == ["out_1"]
    assert (
        page.incoming_pagination.page,
        page.incoming_pagination.limit,
        page.incoming_pagination.total,
        page.incoming_pagination.total_pages,
    ) == (1, 100, 1, 1)
    assert (
        page.outgoing_pagination.page,
        page.outgoing_pagination.limit,
        page.outgoing_pagination.total,
        page.outgoing_pagination.total_pages,
    ) == (1, 100, 1, 1)


def test_backup_shares_accept_returns_the_share_and_the_new_backup():
    body = {"share": share_json(status="accepted"), "backup": backup_json("copy_1")}
    client, rec = make_client(json_response(200, body))

    accepted = client.backup_shares.accept("shr_1")

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", f"{API}/backup-shares/shr_1/accept")
    assert accepted.share.status.value == "accepted"
    assert accepted.backup.id == "copy_1"


@pytest.mark.parametrize("action,status", [("decline", "declined"), ("cancel", "canceled")])
def test_backup_shares_decline_and_cancel_return_the_share(action: str, status: str):
    client, rec = make_client(json_response(200, {"share": share_json(status=status)}))

    share = getattr(client.backup_shares, action)("shr_1")

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", f"{API}/backup-shares/shr_1/{action}")
    assert share.status.value == status


def test_a_missing_backup_permission_raises_the_api_error():
    client, _ = make_client(json_response(403, {"error": "Missing permission: backup.view"}))

    with pytest.raises(KrovaError) as caught:
        client.backups.list()

    assert caught.value.status == 403
