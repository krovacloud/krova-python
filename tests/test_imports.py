"""Cube imports: start, upload the parts, complete, read and cancel."""

from __future__ import annotations

import io
import json

import httpx
import pytest
from test_cubes import json_response, make_client

from krova import ImportPart, KrovaError
from krova.models import InitiatedImport

PATH = "/api/v1/spaces/spc_1/cubes/imports"
S3 = "https://storage.example.test/imports"


def initiated_json(parts: int = 2, chunk: int = 4) -> dict:
    return {
        "importId": "imp_1",
        "uploadId": "up_1",
        "key": "production/imports/spc_1/imp_1.cube",
        "chunkSizeBytes": chunk,
        "parts": [{"partNumber": n, "url": f"{S3}/part{n}?sig=x"} for n in range(1, parts + 1)],
        "expiresAt": "2026-11-01T10:00:00.000Z",
    }


def test_initiate_sends_name_and_size_and_nothing_else_by_default():
    client, rec = make_client(json_response(201, initiated_json()))

    started = client.imports.initiate(name="legacy-box", file_size_bytes=5_000_000)

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", PATH)
    assert json.loads(request.content) == {"name": "legacy-box", "fileSizeBytes": 5_000_000}
    assert (started.import_id, started.upload_id, started.chunk_size_bytes) == ("imp_1", "up_1", 4)
    assert [p.part_number for p in started.parts] == [1, 2]


def test_initiate_sends_every_option_in_the_api_names():
    client, rec = make_client(json_response(201, initiated_json()))

    client.imports.initiate(
        name="legacy-box",
        file_size_bytes=5_000_000,
        ssh_key_mode="replace",
        ssh_public_key="ssh-ed25519 AAAA test",
        region="us-east",
        vcpus_override=2,
        ram_mb_override=2048,
        disk_gb_override=20,
        user_data="#cloud-config",
        expected_config={"vcpus": 1, "ram_mb": 1024, "disk_limit_gb": 10},
    )

    assert json.loads(rec.requests[0].content) == {
        "name": "legacy-box",
        "fileSizeBytes": 5_000_000,
        "sshKeyMode": "replace",
        "sshPublicKey": "ssh-ed25519 AAAA test",
        "region": "us-east",
        "vcpusOverride": 2,
        "ramMbOverride": 2048,
        "diskGbOverride": 20,
        "userData": "#cloud-config",
        "expectedConfig": {"vcpus": 1, "ramMb": 1024, "diskLimitGb": 10},
    }


def test_initiate_with_keep_sends_no_key():
    client, rec = make_client(json_response(201, initiated_json()))

    client.imports.initiate(name="x", file_size_bytes=2_000_000, ssh_key_mode="keep")

    assert json.loads(rec.requests[0].content)["sshKeyMode"] == "keep"


def test_initiate_rejects_an_unknown_ssh_key_mode_before_sending():
    client, rec = make_client()

    with pytest.raises(ValueError):
        client.imports.initiate(
            name="x",
            file_size_bytes=2_000_000,
            ssh_key_mode="copy",  # type: ignore[arg-type]
        )

    assert rec.requests == []


def test_get_returns_the_import_and_its_status():
    body = {
        "import": {
            "id": "imp_1",
            "name": "legacy-box",
            "status": "provisioning",
            "cubeId": "cub_9",
            "error": None,
            "createdAt": "2026-11-01T09:00:00.000Z",
            "updatedAt": "2026-11-01T09:05:00.000Z",
            "completedAt": None,
        }
    }
    client, rec = make_client(json_response(200, body))

    result = client.imports.get("imp_1")

    assert rec.requests[0].url.path == f"{PATH}/imp_1"
    assert (result.id, result.status.value, result.cube_id) == ("imp_1", "provisioning", "cub_9")


def test_complete_sends_the_parts_and_the_config():
    client, rec = make_client(
        json_response(200, {"importId": "imp_1", "cubeId": "cub_9", "status": "provisioning"})
    )

    done = client.imports.complete(
        "imp_1",
        parts=[ImportPart(1, "etag1"), ImportPart(2, "etag2")],
        vcpus=2,
        ram_mb=2048,
        disk_limit_gb=20,
        image_id="ubuntu-24.04",
        user_data="#cloud-config",
    )

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", f"{PATH}/imp_1/complete")
    assert json.loads(request.content) == {
        "parts": [{"partNumber": 1, "etag": "etag1"}, {"partNumber": 2, "etag": "etag2"}],
        "config": {
            "vcpus": 2,
            "ramMb": 2048,
            "diskLimitGb": 20,
            "imageId": "ubuntu-24.04",
            "userData": "#cloud-config",
        },
    }
    assert (done.import_id, done.cube_id, done.status.value) == ("imp_1", "cub_9", "provisioning")


def test_complete_leaves_out_user_data_when_not_given():
    client, rec = make_client(
        json_response(200, {"importId": "imp_1", "cubeId": "cub_9", "status": "provisioning"})
    )

    client.imports.complete(
        "imp_1",
        parts=[ImportPart(1, "e")],
        vcpus=1,
        ram_mb=1024,
        disk_limit_gb=10,
        image_id="ubuntu-24.04",
    )

    assert "userData" not in json.loads(rec.requests[0].content)["config"]


def test_cancel_deletes_the_import():
    client, rec = make_client(json_response(200, {"success": True}))

    assert client.imports.cancel("imp_1") is None

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("DELETE", f"{PATH}/imp_1")


def test_an_import_not_in_uploading_state_raises_the_api_error():
    client, _ = make_client(json_response(409, {"error": "Import is not in uploading state"}))

    with pytest.raises(KrovaError) as caught:
        client.imports.complete(
            "imp_1",
            parts=[ImportPart(1, "e")],
            vcpus=1,
            ram_mb=1024,
            disk_limit_gb=10,
            image_id="ubuntu-24.04",
        )

    assert caught.value.status == 409


# upload_parts -----------------------------------------------------------------------------------


def storage_client(handler):
    """A client whose API calls and uploads both go to ``handler``."""
    from krova import Krova

    return Krova(api_key="kro_test", space_id="spc_1", transport=httpx.MockTransport(handler))


def test_upload_parts_puts_each_chunk_to_its_url_and_returns_the_etags():
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        n = request.url.path.rsplit("part", 1)[1]
        return httpx.Response(200, headers={"ETag": f'"etag-{n}"'})

    client = storage_client(handler)
    started = InitiatedImport.from_dict(initiated_json(parts=3, chunk=4))

    parts = client.imports.upload_parts(started, io.BytesIO(b"AAAABBBBCC"))

    assert [(r.method, r.url.host, r.url.path) for r in seen] == [
        ("PUT", "storage.example.test", f"/imports/part{n}") for n in (1, 2, 3)
    ]
    assert [r.content for r in seen] == [b"AAAA", b"BBBB", b"CC"]
    assert parts == [ImportPart(1, "etag-1"), ImportPart(2, "etag-2"), ImportPart(3, "etag-3")]


def test_upload_parts_never_sends_the_api_key_to_storage():
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, headers={"ETag": '"e"'})

    client = storage_client(handler)
    started = InitiatedImport.from_dict(initiated_json(parts=1, chunk=8))

    client.imports.upload_parts(started, io.BytesIO(b"AAAA"))

    assert "x-api-key" not in seen[0].headers
    assert "authorization" not in seen[0].headers


def test_upload_parts_reads_a_file_path(tmp_path):
    path = tmp_path / "box.cube"
    path.write_bytes(b"AAAABB")
    seen: list[bytes] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.content)
        return httpx.Response(200, headers={"ETag": '"e"'})

    client = storage_client(handler)
    started = InitiatedImport.from_dict(initiated_json(parts=2, chunk=4))

    client.imports.upload_parts(started, path)

    assert seen == [b"AAAA", b"BB"]


def test_upload_parts_fails_when_storage_rejects_a_part():
    client = storage_client(lambda request: httpx.Response(403, text="expired"))
    started = InitiatedImport.from_dict(initiated_json(parts=1, chunk=8))

    with pytest.raises(KrovaError) as caught:
        client.imports.upload_parts(started, io.BytesIO(b"AAAA"))

    assert caught.value.status == 403
    assert "part 1" in caught.value.message


def test_upload_parts_fails_when_storage_sends_no_etag():
    client = storage_client(lambda request: httpx.Response(200))
    started = InitiatedImport.from_dict(initiated_json(parts=1, chunk=8))

    with pytest.raises(KrovaError) as caught:
        client.imports.upload_parts(started, io.BytesIO(b"AAAA"))

    assert "ETag" in caught.value.message


def test_upload_parts_fails_when_the_file_is_shorter_than_the_parts():
    client = storage_client(lambda request: httpx.Response(200, headers={"ETag": '"e"'}))
    started = InitiatedImport.from_dict(initiated_json(parts=3, chunk=4))

    with pytest.raises(KrovaError) as caught:
        client.imports.upload_parts(started, io.BytesIO(b"AAAA"))

    assert "part 2" in caught.value.message
