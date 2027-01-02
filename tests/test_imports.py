"""Cube imports: start, upload the parts, complete, read and cancel."""

from __future__ import annotations

import io
import json
import threading
import time

import httpx
import pytest
from test_cubes import json_response, make_client

import krova.imports as imports_module
from krova import ImportPart, KrovaError
from krova.imports import Imports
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


def test_initiate_forwards_the_auto_region_unchanged():
    client, rec = make_client(json_response(201, initiated_json()))

    client.imports.initiate(name="legacy-box", file_size_bytes=5_000_000, region="auto")

    assert json.loads(rec.requests[0].content)["region"] == "auto"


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


COMPLETE_ARGS = dict(
    parts=[ImportPart(1, "e")], vcpus=2, ram_mb=2048, disk_limit_gb=20, image_id="ubuntu-24.04"
)


def images_json(*ids: str) -> dict:
    return {
        "images": [
            {"id": i, "name": i, "version": "1", "description": "d", "defaultUser": "ubuntu"}
            for i in ids
        ]
    }


@pytest.mark.parametrize(
    "bad",
    [
        {"vcpus": 0},
        {"vcpus": 33},
        {"ram_mb": 512},
        {"ram_mb": 1500},
        {"ram_mb": 131_072 + 1024},
        {"disk_limit_gb": 4},
        {"disk_limit_gb": 22},
        {"disk_limit_gb": 505},
    ],
)
def test_complete_refuses_a_size_the_api_would_refuse_before_sending_anything(bad: dict):
    client, rec = make_client()

    with pytest.raises(ValueError):
        client.imports.complete("imp_1", **{**COMPLETE_ARGS, **bad})

    assert rec.requests == []


def test_complete_accepts_the_edges_of_the_ranges():
    client, rec = make_client(
        json_response(200, {"importId": "imp_1", "cubeId": "cub_9", "status": "provisioning"})
    )

    client.imports.complete(
        "imp_1", **{**COMPLETE_ARGS, "vcpus": 32, "ram_mb": 131_072, "disk_limit_gb": 500}
    )

    assert len(rec.requests) == 1


def test_check_config_passes_a_good_config_after_asking_the_catalog():
    client, rec = make_client(json_response(200, images_json("ubuntu-24.04", "debian-12")))

    client.imports.check_config(vcpus=2, ram_mb=2048, disk_limit_gb=20, image_id="debian-12")

    assert [(r.method, r.url.path) for r in rec.requests] == [("GET", "/api/v1/images")]


def test_check_config_names_the_images_the_api_accepts():
    client, _ = make_client(json_response(200, images_json("ubuntu-24.04", "debian-12")))

    with pytest.raises(ValueError, match="ubuntu-24.04, debian-12"):
        client.imports.check_config(vcpus=2, ram_mb=2048, disk_limit_gb=20, image_id="arch")


def test_check_config_checks_the_sizes_before_asking_the_catalog():
    client, rec = make_client()

    with pytest.raises(ValueError):
        client.imports.check_config(vcpus=64, ram_mb=2048, disk_limit_gb=20, image_id="x")

    assert rec.requests == []


def test_check_config_refuses_a_disk_above_the_500_gb_cap_before_asking_the_catalog():
    client, rec = make_client()

    with pytest.raises(ValueError):
        client.imports.check_config(
            vcpus=2, ram_mb=2048, disk_limit_gb=505, image_id="ubuntu-24.04"
        )

    assert rec.requests == []


@pytest.mark.parametrize(
    "status,message",
    [
        (400, "config.vcpus out of range"),
        (403, "Verification required"),
        (409, "Import is not in uploading state"),
        (422, "Not enough credit"),
        (429, "Too many requests"),
    ],
)
def test_a_refused_complete_leaves_the_import_alone_so_it_can_be_retried(status, message):
    """A refusal before the import is claimed leaves it uploading, and one after it marks the
    import failed (and a cancel would answer 409), so a cancel only destroys retryable uploads."""
    client, rec = make_client(json_response(status, {"error": message}))

    with pytest.raises(KrovaError) as caught:
        client.imports.complete("imp_1", **COMPLETE_ARGS)

    assert caught.value.status == status
    assert [(r.method, r.url.path) for r in rec.requests] == [("POST", f"{PATH}/imp_1/complete")]


def test_complete_can_be_called_again_after_a_refusal():
    client, rec = make_client(
        json_response(429, {"error": "Too many requests"}),
        json_response(200, {"importId": "imp_1", "cubeId": "cub_9", "status": "provisioning"}),
    )

    with pytest.raises(KrovaError):
        client.imports.complete("imp_1", **COMPLETE_ARGS)
    done = client.imports.complete("imp_1", **COMPLETE_ARGS)

    assert done.cube_id == "cub_9"
    assert [r.method for r in rec.requests] == ["POST", "POST"]


def test_complete_has_no_cancel_option():
    import inspect

    assert "cancel_on_failure" not in inspect.signature(Imports.complete).parameters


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

    seen.sort(key=lambda r: r.url.path)  # parts go up in parallel, so arrival order is not fixed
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
    seen: dict[str, bytes] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen[request.url.path] = request.content
        return httpx.Response(200, headers={"ETag": '"e"'})

    client = storage_client(handler)
    started = InitiatedImport.from_dict(initiated_json(parts=2, chunk=4))

    client.imports.upload_parts(started, path)

    assert seen == {"/imports/part1": b"AAAA", "/imports/part2": b"BB"}


# Failures, retries and cleanup ------------------------------------------------------------------


@pytest.fixture(autouse=True)
def no_retry_delay(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(imports_module, "_RETRY_DELAYS", (0.0, 0.0))


class Storage:
    """Answers storage PUTs from a script and records every request, DELETE included."""

    def __init__(self, put=None) -> None:
        self.put = put or (lambda request: httpx.Response(200, headers={"ETag": '"e"'}))
        self.requests: list[httpx.Request] = []
        self.delete_status = 200
        self._lock = threading.Lock()

    def __call__(self, request: httpx.Request) -> httpx.Response:
        with self._lock:
            self.requests.append(request)
        if request.method == "DELETE":
            return httpx.Response(self.delete_status, json={"success": True})
        return self.put(request)

    def puts(self, part: str | None = None) -> list[httpx.Request]:
        return [
            r
            for r in self.requests
            if r.method == "PUT" and (part is None or r.url.path.endswith(part))
        ]

    def deletes(self) -> list[httpx.Request]:
        return [r for r in self.requests if r.method == "DELETE"]


def test_upload_parts_fails_when_storage_rejects_a_part_and_cancels_the_import():
    storage = Storage(lambda request: httpx.Response(403, text="expired"))
    client = storage_client(storage)
    started = InitiatedImport.from_dict(initiated_json(parts=1, chunk=8))

    with pytest.raises(KrovaError) as caught:
        client.imports.upload_parts(started, io.BytesIO(b"AAAA"))

    assert caught.value.status == 403
    assert "part 1" in caught.value.message
    assert len(storage.puts()) == 1  # a refused URL does not get better by asking again
    assert [(r.method, r.url.path) for r in storage.deletes()] == [("DELETE", f"{PATH}/imp_1")]


def test_upload_parts_can_leave_the_import_open_on_failure():
    storage = Storage(lambda request: httpx.Response(403))
    client = storage_client(storage)
    started = InitiatedImport.from_dict(initiated_json(parts=1, chunk=8))

    with pytest.raises(KrovaError):
        client.imports.upload_parts(started, io.BytesIO(b"AAAA"), cancel_on_failure=False)

    assert storage.deletes() == []


def test_a_failed_cancel_does_not_hide_the_upload_error():
    storage = Storage(lambda request: httpx.Response(403))
    storage.delete_status = 500
    client = storage_client(storage)
    started = InitiatedImport.from_dict(initiated_json(parts=1, chunk=8))

    with pytest.raises(KrovaError) as caught:
        client.imports.upload_parts(started, io.BytesIO(b"AAAA"))

    assert caught.value.status == 403
    assert len(storage.deletes()) == 1


def test_upload_parts_fails_when_storage_sends_no_etag():
    storage = Storage(lambda request: httpx.Response(200))
    client = storage_client(storage)
    started = InitiatedImport.from_dict(initiated_json(parts=1, chunk=8))

    with pytest.raises(KrovaError) as caught:
        client.imports.upload_parts(started, io.BytesIO(b"AAAA"))

    assert "ETag" in caught.value.message
    assert len(storage.puts()) == 1


def test_upload_parts_tries_a_part_three_times_when_storage_answers_5xx():
    answers = iter([503, 502, 200])
    storage = Storage(lambda request: httpx.Response(next(answers), headers={"ETag": '"ok"'}))
    client = storage_client(storage)
    started = InitiatedImport.from_dict(initiated_json(parts=1, chunk=8))

    parts = client.imports.upload_parts(started, io.BytesIO(b"AAAA"))

    assert parts == [ImportPart(1, "ok")]
    assert len(storage.puts()) == 3
    assert storage.deletes() == []


def test_upload_parts_gives_up_after_three_5xx_answers_and_cancels():
    storage = Storage(lambda request: httpx.Response(503))
    client = storage_client(storage)
    started = InitiatedImport.from_dict(initiated_json(parts=1, chunk=8))

    with pytest.raises(KrovaError) as caught:
        client.imports.upload_parts(started, io.BytesIO(b"AAAA"))

    assert caught.value.status == 503
    assert len(storage.puts()) == 3
    assert len(storage.deletes()) == 1


def test_upload_parts_retries_a_dropped_connection():
    calls = {"n": 0}

    def put(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] == 1:
            raise httpx.ConnectError("connection reset", request=request)
        return httpx.Response(200, headers={"ETag": '"ok"'})

    client = storage_client(Storage(put))
    started = InitiatedImport.from_dict(initiated_json(parts=1, chunk=8))

    assert client.imports.upload_parts(started, io.BytesIO(b"AAAA")) == [ImportPart(1, "ok")]
    assert calls["n"] == 2


def test_upload_parts_sends_four_parts_at_a_time():
    lock = threading.Lock()
    state = {"now": 0, "most": 0}

    def put(request: httpx.Request) -> httpx.Response:
        with lock:
            state["now"] += 1
            state["most"] = max(state["most"], state["now"])
        time.sleep(0.05)
        with lock:
            state["now"] -= 1
        return httpx.Response(200, headers={"ETag": '"e"'})

    client = storage_client(Storage(put))
    started = InitiatedImport.from_dict(initiated_json(parts=10, chunk=2))

    parts = client.imports.upload_parts(started, io.BytesIO(b"x" * 20))

    assert state["most"] == 4
    assert [p.part_number for p in parts] == list(range(1, 11))


def test_upload_parts_stops_starting_parts_after_a_failure():
    storage = Storage(lambda request: httpx.Response(403))
    client = storage_client(storage)
    started = InitiatedImport.from_dict(initiated_json(parts=30, chunk=2))

    with pytest.raises(KrovaError):
        client.imports.upload_parts(started, io.BytesIO(b"x" * 60))

    assert len(storage.puts()) < 30


def test_upload_parts_fails_when_the_file_is_shorter_than_the_parts():
    storage = Storage()
    client = storage_client(storage)
    started = InitiatedImport.from_dict(initiated_json(parts=3, chunk=4))

    with pytest.raises(KrovaError) as caught:
        client.imports.upload_parts(started, io.BytesIO(b"AAAA"))

    assert "part 2" in caught.value.message
    assert len(storage.deletes()) == 1


def test_upload_parts_fails_when_a_part_in_the_middle_would_be_short():
    storage = Storage()
    client = storage_client(storage)
    started = InitiatedImport.from_dict(initiated_json(parts=3, chunk=4))

    with pytest.raises(KrovaError) as caught:
        client.imports.upload_parts(started, io.BytesIO(b"AAAABB"))

    assert "part 2" in caught.value.message


def test_upload_parts_fails_when_the_file_is_longer_than_the_size_declared():
    """A 12-byte file started as 8 bytes: part 1 is the first 8, and 4 bytes are left over."""
    storage = Storage()
    client = storage_client(storage)
    started = InitiatedImport.from_dict(initiated_json(parts=1, chunk=8))

    with pytest.raises(KrovaError) as caught:
        client.imports.upload_parts(started, io.BytesIO(b"AAAAAAAABBBB"))

    assert "longer" in caught.value.message
    assert len(storage.deletes()) == 1


class Trickle(io.RawIOBase):
    """A stream that returns at most ``step`` bytes per read, like a pipe or a socket."""

    def __init__(self, data: bytes, step: int) -> None:
        self._data = io.BytesIO(data)
        self._step = step

    def readable(self) -> bool:
        return True

    def read(self, size: int = -1) -> bytes:
        return self._data.read(min(size, self._step) if size >= 0 else self._step)


def test_upload_parts_fills_every_part_even_when_reads_come_back_short():
    storage = Storage()
    client = storage_client(storage)
    started = InitiatedImport.from_dict(initiated_json(parts=3, chunk=4))

    client.imports.upload_parts(started, Trickle(b"AAAABBBBCC", step=3))

    assert {r.url.path: r.content for r in storage.puts()} == {
        "/imports/part1": b"AAAA",
        "/imports/part2": b"BBBB",
        "/imports/part3": b"CC",
    }


def test_the_timeout_limits_each_part_request():
    seen: list[dict] = []

    def put(request: httpx.Request) -> httpx.Response:
        seen.append(request.extensions["timeout"])
        return httpx.Response(200, headers={"ETag": '"e"'})

    client = storage_client(Storage(put))
    started = InitiatedImport.from_dict(initiated_json(parts=2, chunk=4))

    client.imports.upload_parts(started, io.BytesIO(b"AAAABB"), timeout=12)

    assert seen == [{"connect": 12, "read": 12, "write": 12, "pool": 12}] * 2


def test_the_upload_urls_expire_after_an_hour_and_the_docstring_says_so():
    doc = Imports.upload_parts.__doc__ or ""

    assert "hour" in doc
