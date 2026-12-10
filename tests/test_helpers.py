"""The helpers the Node SDK has: extend_delete_after, TerminationProtectedError, a raw request
escape hatch and auth_scheme="bearer"."""

from __future__ import annotations

import datetime
import json

import httpx
import pytest
from test_cubes import BASE, Recorder, cube_json, json_response, make_client

from krova import ExtendRefusedError, Krova, KrovaError, TerminationProtectedError

NOW = datetime.datetime(2026, 12, 1, 12, 0, tzinfo=datetime.UTC)


@pytest.fixture(autouse=True)
def frozen_now(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("krova.cubes._now", lambda: NOW)


def with_deadline(minutes_from_now: float | None) -> dict:
    if minutes_from_now is None:
        return cube_json("running")
    when = NOW + datetime.timedelta(minutes=minutes_from_now)
    return {**cube_json("running"), "deleteAt": when.isoformat().replace("+00:00", "Z")}


# extend_delete_after ----------------------------------------------------------------------------


def test_extend_moves_a_deadline_later_with_one_read_and_one_patch():
    client, rec = make_client(
        json_response(200, {"cube": with_deadline(30)}),
        json_response(200, {"cube": {**with_deadline(120), "deleteAfter": 120}}),
    )

    cube = client.cubes.extend_delete_after("cub_1", 120)

    assert [(r.method, r.url.path.rsplit("/", 1)[-1]) for r in rec.requests] == [
        ("GET", "cub_1"),
        ("PATCH", "cub_1"),
    ]
    assert json.loads(rec.requests[1].content) == {"deleteAfter": 120}
    assert cube.delete_after == 120


def test_extend_to_exactly_the_current_deadline_is_allowed():
    client, rec = make_client(
        json_response(200, {"cube": with_deadline(60)}),
        json_response(200, {"cube": with_deadline(60)}),
    )

    client.cubes.extend_delete_after("cub_1", 60)

    assert len(rec.requests) == 2


def test_extend_refuses_to_shorten_a_deadline_and_sends_no_patch():
    client, rec = make_client(json_response(200, {"cube": with_deadline(120)}))

    with pytest.raises(ExtendRefusedError) as caught:
        client.cubes.extend_delete_after("cub_1", 30)

    assert caught.value.reason == "earlier"
    assert caught.value.delete_at == NOW + datetime.timedelta(minutes=120)
    assert "set_delete_after" in str(caught.value)
    assert [r.method for r in rec.requests] == ["GET"]


def test_extend_refuses_a_cube_with_no_deadline_and_sends_no_patch():
    client, rec = make_client(json_response(200, {"cube": with_deadline(None)}))

    with pytest.raises(ExtendRefusedError) as caught:
        client.cubes.extend_delete_after("cub_1", 30)

    assert (caught.value.reason, caught.value.delete_at) == ("no-deadline", None)
    assert [r.method for r in rec.requests] == ["GET"]


def test_a_refusal_is_a_krova_error():
    assert issubclass(ExtendRefusedError, KrovaError)


@pytest.mark.parametrize("minutes", [1.5, float("nan"), float("inf"), "30", None, True])
def test_extend_needs_a_whole_number_of_minutes_before_any_request(minutes):
    client, rec = make_client()

    with pytest.raises(TypeError, match="whole number of minutes"):
        client.cubes.extend_delete_after("cub_1", minutes)  # type: ignore[arg-type]

    assert rec.requests == []


def test_the_cube_handle_extends_and_updates_itself():
    client, _ = make_client(
        json_response(200, {"cube": with_deadline(30)}),
        json_response(200, {"cube": with_deadline(30)}),
        json_response(200, {"cube": {**with_deadline(90), "deleteAfter": 90}}),
    )
    cube = client.cubes.get("cub_1")

    assert cube.extend_delete_after(90) is cube
    assert cube.delete_after == 90


# TerminationProtectedError ----------------------------------------------------------------------

PROTECTED = {
    "error": {
        "code": "termination_protected",
        "message": "This Cube has termination protection on. Turn it off before deleting.",
        "cube": {
            "id": "cub_1",
            "terminationProtectionChangedAt": "2026-11-30T08:00:00.000Z",
            "terminationProtectionChangedBy": "user:ck9w3p0n5h2rj8t4yq6dbxe7",
        },
    }
}


def test_deleting_a_protected_cube_raises_the_typed_error_with_the_details():
    client, _ = make_client(json_response(409, PROTECTED))

    with pytest.raises(TerminationProtectedError) as caught:
        client.cubes.delete("cub_1")

    error = caught.value
    assert (error.cube_id, error.changed_at, error.changed_by) == (
        "cub_1",
        "2026-11-30T08:00:00.000Z",
        "user:ck9w3p0n5h2rj8t4yq6dbxe7",
    )
    assert (error.status, error.code) == (409, "termination_protected")
    assert error.message == PROTECTED["error"]["message"]


def test_it_is_still_a_krova_error_with_the_headers_and_body():
    client, _ = make_client(json_response(409, PROTECTED, {"X-Request-Id": "req_1"}))

    with pytest.raises(KrovaError) as caught:
        client.cubes.delete("cub_1")

    assert isinstance(caught.value, TerminationProtectedError)
    assert caught.value.request_id == "req_1"
    assert caught.value.headers["x-request-id"] == "req_1"
    assert caught.value.body == PROTECTED


def test_a_missing_cube_block_falls_back_to_the_id_passed_and_null_details():
    body = {"error": {"code": "termination_protected", "message": "Protected."}}
    client, _ = make_client(json_response(409, body))

    with pytest.raises(TerminationProtectedError) as caught:
        client.cubes.delete("cub_9")

    assert (caught.value.cube_id, caught.value.changed_at, caught.value.changed_by) == (
        "cub_9",
        None,
        None,
    )


def test_the_cube_handle_raises_it_too():
    client, _ = make_client(
        json_response(200, {"cube": cube_json("running")}), json_response(409, PROTECTED)
    )

    with pytest.raises(TerminationProtectedError):
        client.cubes.get("cub_1").delete()


def test_another_409_on_delete_stays_a_plain_krova_error():
    client, _ = make_client(json_response(409, {"error": "A resize is queued."}))

    with pytest.raises(KrovaError) as caught:
        client.cubes.delete("cub_1")

    assert not isinstance(caught.value, TerminationProtectedError)
    assert caught.value.status == 409


def test_a_termination_protected_code_on_another_status_is_not_the_typed_error():
    client, _ = make_client(json_response(403, PROTECTED))

    with pytest.raises(KrovaError) as caught:
        client.cubes.delete("cub_1")

    assert not isinstance(caught.value, TerminationProtectedError)


# request: the escape hatch ----------------------------------------------------------------------


def test_request_sends_through_the_client_with_auth_and_returns_the_response():
    client, rec = make_client(json_response(200, {"cube": cube_json("running")}))

    response = client.request("GET", "/spaces/spc_1/cubes/cub_1")

    assert isinstance(response, httpx.Response)
    assert response.json()["cube"]["id"] == "cub_1"
    assert str(rec.requests[0].url) == f"{BASE}/cub_1"
    assert rec.requests[0].headers["x-api-key"] == "kro_test"


def test_request_sends_params_json_and_headers():
    client, rec = make_client(json_response(200, {}))

    client.request(
        "post",
        "/spaces/spc_1/cubes/cub_1/restart",
        params={"a": "1"},
        json={"x": [1, 2]},
        headers={"Idempotency-Key": "once"},
    )

    request = rec.requests[0]
    assert request.method == "POST"
    assert request.url.params["a"] == "1"
    assert json.loads(request.content) == {"x": [1, 2]}
    assert request.headers["idempotency-key"] == "once"


def test_request_does_not_raise_on_a_failure_status():
    client, _ = make_client(json_response(404, {"error": "Cube not found"}))

    response = client.request("GET", "/spaces/spc_1/cubes/nope")

    assert response.status_code == 404
    assert response.json() == {"error": "Cube not found"}


def test_request_retries_a_429_like_every_other_call(monkeypatch):
    waited: list[float] = []
    monkeypatch.setattr("krova._http.time.sleep", waited.append)
    recorder = Recorder(
        json_response(429, {"error": "slow"}, {"Retry-After": "2"}), json_response(200, {})
    )
    client = Krova(api_key="k", space_id="s", transport=httpx.MockTransport(recorder))

    assert client.request("GET", "/space").status_code == 200
    assert waited == [2.0]


@pytest.mark.parametrize(
    "path",
    [
        "https://evil.example/steal",
        "//evil.example/steal",
        "http:/x",
        "spaces/spc_1",
        "",
        "/ok\nHost: evil",
    ],
)
def test_request_refuses_a_path_that_could_send_the_key_somewhere_else(path):
    client, rec = make_client()

    with pytest.raises(ValueError, match="path"):
        client.request("GET", path)

    assert rec.requests == []


@pytest.mark.parametrize(
    "path",
    [
        "/../../evil",
        "/spaces/../../admin",
        "/spaces/spc_1/..",
        "/./spaces",
        "/spaces/./spc_1",
        "/spaces/spc_1/.",
        "/..",
        "/spaces/%2e%2e/admin",
        "/%2E%2E/%2e/x",
        "/../x?a=1",
    ],
)
def test_request_refuses_a_path_with_dot_segments(path):
    client, rec = make_client()

    with pytest.raises(ValueError, match="path"):
        client.request("GET", path)

    assert rec.requests == []


def test_request_keeps_a_dot_inside_a_name():
    client, rec = make_client(json_response(200, {}))

    client.request("GET", "/spaces/spc.1/cubes/a..b/.hidden")

    assert rec.requests[0].url.path == "/api/v1/spaces/spc.1/cubes/a..b/.hidden"


def test_request_refuses_an_empty_method():
    client, _ = make_client()

    with pytest.raises(ValueError, match="method"):
        client.request("", "/space")


# auth_scheme ------------------------------------------------------------------------------------


def test_bearer_sends_authorization_instead_of_x_api_key():
    rec = Recorder(json_response(200, {"cube": cube_json("running")}))
    client = Krova(
        api_key="kro_test",
        space_id="spc_1",
        auth_scheme="bearer",
        transport=httpx.MockTransport(rec),
    )

    client.cubes.get("cub_1")

    headers = rec.requests[0].headers
    assert headers["authorization"] == "Bearer kro_test"
    assert "x-api-key" not in headers


def test_the_default_scheme_is_x_api_key():
    client, rec = make_client(json_response(200, {"cube": cube_json("running")}))

    client.cubes.get("cub_1")

    assert rec.requests[0].headers["x-api-key"] == "kro_test"
    assert "authorization" not in rec.requests[0].headers


def test_an_unknown_scheme_is_refused():
    with pytest.raises(ValueError, match="auth_scheme"):
        Krova(api_key="k", space_id="s", auth_scheme="basic")  # type: ignore[arg-type]
