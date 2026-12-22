"""Retries: 429 and 503 are tried again with backoff or Retry-After, as in the Node SDK."""

from __future__ import annotations

import email.utils
import json
import time

import httpx
import pytest
from test_cubes import Recorder, cube_json, json_response

from krova import Krova, KrovaError


@pytest.fixture
def sleeps(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Record the waits instead of sitting through them."""
    waited: list[float] = []
    monkeypatch.setattr("krova._http.time.sleep", waited.append)
    return waited


def client_for(*responses: httpx.Response, **options) -> tuple[Krova, Recorder]:
    recorder = Recorder(*responses)
    client = Krova(
        api_key="kro_test",
        space_id="spc_1",
        transport=httpx.MockTransport(recorder),
        **options,
    )
    return client, recorder


def ok() -> httpx.Response:
    return json_response(200, {"cube": cube_json("running")})


def test_a_429_is_retried_after_the_seconds_in_retry_after(sleeps):
    client, rec = client_for(
        json_response(429, {"error": "slow down"}, {"Retry-After": "3"}),
        ok(),
    )

    assert client.cubes.get("cub_1").state == "running"

    assert len(rec.requests) == 2
    assert sleeps == [3.0]


def test_a_503_without_retry_after_backs_off_from_half_a_second_and_doubles(sleeps):
    client, rec = client_for(
        json_response(503, {"error": "busy"}),
        json_response(503, {"error": "busy"}),
        ok(),
    )

    client.cubes.get("cub_1")

    assert len(rec.requests) == 3
    assert sleeps == [0.5, 1.0]


def test_the_default_is_two_retries_then_the_last_answer_is_the_error(sleeps):
    client, rec = client_for(
        json_response(429, {"error": "one"}),
        json_response(429, {"error": "two"}),
        json_response(429, {"error": "three"}, {"Retry-After": "7"}),
    )

    with pytest.raises(KrovaError) as caught:
        client.cubes.get("cub_1")

    assert len(rec.requests) == 3
    assert (caught.value.status, caught.value.message) == (429, "three")
    assert caught.value.headers["Retry-After"] == "7"


def test_max_retries_sets_how_many_times_a_call_is_tried_again(sleeps):
    client, rec = client_for(
        *[json_response(503, {"error": "busy"}) for _ in range(5)],
        max_retries=4,
    )

    with pytest.raises(KrovaError):
        client.cubes.get("cub_1")

    assert len(rec.requests) == 5
    assert sleeps == [0.5, 1.0, 2.0, 4.0]


def test_max_retries_zero_turns_retries_off(sleeps):
    client, rec = client_for(json_response(429, {"error": "slow down"}), max_retries=0)

    with pytest.raises(KrovaError) as caught:
        client.cubes.get("cub_1")

    assert caught.value.status == 429
    assert len(rec.requests) == 1
    assert sleeps == []


def test_a_wait_is_capped_at_ten_seconds_even_when_the_server_asks_for_more(sleeps):
    client, _ = client_for(
        json_response(429, {"error": "slow"}, {"Retry-After": "3600"}),
        ok(),
    )

    client.cubes.get("cub_1")

    assert sleeps == [10.0]


def test_the_backoff_is_capped_at_ten_seconds(sleeps):
    client, _ = client_for(
        *[json_response(503, {"error": "busy"}) for _ in range(7)],
        ok(),
        max_retries=7,
    )

    client.cubes.get("cub_1")

    assert sleeps == [0.5, 1.0, 2.0, 4.0, 8.0, 10.0, 10.0]


def test_retry_after_may_be_an_http_date(sleeps):
    when = email.utils.formatdate(time.time() + 6, usegmt=True)
    client, _ = client_for(json_response(429, {"error": "slow"}, {"Retry-After": when}), ok())

    client.cubes.get("cub_1")

    assert len(sleeps) == 1
    assert 3 < sleeps[0] <= 6


def test_a_retry_after_date_in_the_past_waits_nothing(sleeps):
    when = email.utils.formatdate(time.time() - 60, usegmt=True)
    client, _ = client_for(json_response(429, {"error": "slow"}, {"Retry-After": when}), ok())

    client.cubes.get("cub_1")

    assert sleeps == [0.0]


@pytest.mark.parametrize("value", ["soon", "", "nan", "inf", "1_0"])
def test_an_unreadable_retry_after_falls_back_to_the_backoff(sleeps, value):
    client, _ = client_for(json_response(503, {"error": "busy"}, {"Retry-After": value}), ok())

    client.cubes.get("cub_1")

    assert sleeps == [0.5]


@pytest.mark.parametrize("status", [400, 401, 403, 404, 409, 422, 500, 502])
def test_other_failures_are_not_retried(sleeps, status):
    client, rec = client_for(json_response(status, {"error": "no"}))

    with pytest.raises(KrovaError) as caught:
        client.cubes.get("cub_1")

    assert caught.value.status == status
    assert len(rec.requests) == 1
    assert sleeps == []


def test_a_retried_post_sends_the_same_body_and_idempotency_key(sleeps):
    client, rec = client_for(
        json_response(429, {"error": "slow"}, {"Retry-After": "1"}),
        json_response(201, {"cube": cube_json()}),
    )

    client.cubes.create(
        name="a",
        image="ubuntu-24.04",
        vcpu=1,
        ram_gb=1,
        disk_gb=10,
        ssh_public_key="k",
        idempotency_key="once",
    )

    first, second = rec.requests
    assert (first.method, first.url, first.content) == (second.method, second.url, second.content)
    assert first.headers["idempotency-key"] == second.headers["idempotency-key"] == "once"
    assert json.loads(second.content)["name"] == "a"


def test_a_network_error_is_not_retried(sleeps):
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        raise httpx.ConnectError("down")

    client = Krova(api_key="kro_test", space_id="spc_1", transport=httpx.MockTransport(handler))

    with pytest.raises(httpx.ConnectError):
        client.cubes.get("cub_1")

    assert len(calls) == 1


def test_an_error_keeps_the_response_headers_in_any_case(sleeps):
    client, _ = client_for(
        json_response(
            422,
            {"error": "Key used for another request", "code": "idempotency_key_reused"},
            {"Idempotency-Replayed": "true", "X-Request-Id": "req_9"},
        )
    )

    with pytest.raises(KrovaError) as caught:
        client.cubes.get("cub_1")

    assert caught.value.headers["idempotency-replayed"] == "true"
    assert caught.value.headers["Idempotency-Replayed"] == "true"
    assert caught.value.request_id == "req_9"


def test_an_error_the_sdk_raises_itself_has_empty_headers():
    assert len(KrovaError("no response").headers) == 0


# A 503 is not proof that nothing was done, so a call that creates a Cube or moves money is sent
# again only when the server can recognize the repeat (mayRetry in the Node SDK).

MONEY_CALLS = [
    ("POST", "/spaces/spc_1/cubes"),
    ("PUT", "/spaces/spc_1/pool"),
    ("POST", "/spaces/spc_1/cubes/cub_1/promote"),
    ("POST", "/spaces/spc_1/cubes/cub_1/convert"),
    ("POST", "/spaces/spc_1/cubes/cub_1/migrate"),
    ("POST", "/spaces/spc_1/cubes/cub_1/resize"),
]


def busy_then_ok(status: int = 503) -> tuple[Krova, Recorder]:
    return client_for(json_response(status, {"error": "busy"}), ok())


@pytest.mark.parametrize(("method", "path"), MONEY_CALLS)
def test_a_503_on_a_money_call_without_a_key_is_not_sent_again(sleeps, method, path):
    client, rec = busy_then_ok()

    assert client.request(method, path, json={}).status_code == 503

    assert len(rec.requests) == 1


@pytest.mark.parametrize(("method", "path"), MONEY_CALLS)
def test_a_503_on_a_money_call_with_a_key_is_sent_again(sleeps, method, path):
    client, rec = busy_then_ok()

    client.request(method, path, json={}, headers={"Idempotency-Key": "k1"})

    assert len(rec.requests) == 2


@pytest.mark.parametrize(("method", "path"), MONEY_CALLS)
def test_a_429_on_a_money_call_is_still_sent_again(sleeps, method, path):
    client, rec = busy_then_ok(429)

    client.request(method, path, json={})

    assert len(rec.requests) == 2


def test_a_pool_change_with_a_request_id_is_sent_again_after_a_503(sleeps):
    client, rec = busy_then_ok()

    client.request("PUT", "/spaces/spc_1/pool", json={"vcpu": 2, "requestId": "request-1"})

    assert len(rec.requests) == 2


def test_the_typed_calls_follow_the_same_rule(sleeps):
    client, rec = busy_then_ok()

    with pytest.raises(KrovaError):
        client.cubes.promote("cub_1")

    assert len(rec.requests) == 1


def test_a_503_on_a_read_of_the_cube_list_or_pool_is_sent_again(sleeps):
    client, rec = busy_then_ok()

    client.request("GET", "/spaces/spc_1/pool")

    assert len(rec.requests) == 2
