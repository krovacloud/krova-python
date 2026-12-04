"""Backups and backup shares: list, get, download, share, accept, decline and cancel."""

from __future__ import annotations

import json

import pytest
from test_cubes import json_response, make_client

from krova import KrovaError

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
    client, rec = make_client(json_response(200, {"backups": [backup_json(), backup_json("b2")]}))

    backups = client.backups.list()

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", f"{API}/backups")
    assert [b.id for b in backups] == ["bak_1", "b2"]
    assert backups[0].status.value == "complete"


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
    body = {"incoming": [share_json("in_1")], "outgoing": [share_json("out_1")]}
    client, rec = make_client(json_response(200, body))

    shares = client.backup_shares.list()

    assert rec.requests[0].url.path == f"{API}/backup-shares"
    assert [s.id for s in shares.incoming] == ["in_1"]
    assert [s.id for s in shares.outgoing] == ["out_1"]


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
