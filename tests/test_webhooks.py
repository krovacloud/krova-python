"""Webhook endpoints: list, get, create, delete and deliveries."""

from __future__ import annotations

import json

import pytest
from test_cubes import json_response, make_client, pagination_json

from krova import KrovaError, WebhookPage

PATH = "/api/v1/spaces/spc_1/webhooks"


def webhook_json(endpoint_id: str = "whk_1", **overrides: object) -> dict:
    return {
        "id": endpoint_id,
        "url": "https://example.com/hook",
        "events": ["cube.running", "cube.deleted"],
        "enabled": True,
        "createdAt": "2026-11-01T09:00:00.000Z",
        "updatedAt": "2026-11-01T09:00:00.000Z",
        **overrides,
    }


def delivery_json(delivery_id: str = "dlv_1", **overrides: object) -> dict:
    return {
        "id": delivery_id,
        "event": "cube.running",
        "status": "delivered",
        "attempts": 1,
        "lastAttemptAt": "2026-11-01T09:01:00.000Z",
        "responseStatus": 200,
        "createdAt": "2026-11-01T09:00:30.000Z",
        **overrides,
    }


def webhooks_body(
    webhooks: list[dict],
    *,
    page: int = 1,
    limit: int = 100,
    total: int | None = None,
    total_pages: int = 1,
) -> dict:
    return {
        "webhooks": webhooks,
        "pagination": pagination_json(
            len(webhooks) if total is None else total,
            page=page,
            limit=limit,
            total_pages=total_pages,
        ),
    }


def test_list_returns_the_endpoints():
    client, rec = make_client(
        json_response(200, webhooks_body([webhook_json(), webhook_json("whk_2")]))
    )

    webhooks = client.webhooks.list()

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", PATH)
    assert [w.id for w in webhooks] == ["whk_1", "whk_2"]
    assert webhooks[0].events == ["cube.running", "cube.deleted"]


def test_webhooks_list_walks_every_page_at_limit_100():
    client, rec = make_client(
        json_response(200, webhooks_body([webhook_json("a")], total_pages=2)),
        json_response(
            200, webhooks_body([webhook_json("b")], page=2, total_pages=2)
        ),
    )

    webhooks = client.webhooks.list()

    assert [w.id for w in webhooks] == ["a", "b"]
    assert [r.url.params["page"] for r in rec.requests] == ["1", "2"]
    assert {r.url.params["limit"] for r in rec.requests} == {"100"}


def test_webhooks_list_of_an_empty_space_makes_one_request():
    client, rec = make_client(json_response(200, webhooks_body([], total_pages=0)))

    assert client.webhooks.list() == []
    assert len(rec.requests) == 1


def test_webhooks_list_page_returns_one_page_with_its_pagination():
    body = webhooks_body([webhook_json("b")], page=2, limit=2, total=7, total_pages=4)
    client, rec = make_client(json_response(200, body))

    result = client.webhooks.list_page(page=2, limit=2)

    request = rec.requests[0]
    assert (request.url.params["page"], request.url.params["limit"]) == ("2", "2")
    assert isinstance(result, WebhookPage)
    assert [w.id for w in result.webhooks] == ["b"]
    assert (result.page, result.limit, result.total, result.total_pages) == (2, 2, 7, 4)


def test_webhooks_list_page_leaves_page_and_limit_to_the_api_when_not_given():
    client, rec = make_client(json_response(200, webhooks_body([], total_pages=0)))

    client.webhooks.list_page()

    assert "page" not in rec.requests[0].url.params
    assert "limit" not in rec.requests[0].url.params


def test_webhooks_list_reads_a_pre_deploy_response_without_pagination_as_one_page():
    body = {"webhooks": [webhook_json(), webhook_json("whk_2")]}
    client, rec = make_client(json_response(200, body))

    webhooks = client.webhooks.list()

    assert [w.id for w in webhooks] == ["whk_1", "whk_2"]
    assert len(rec.requests) == 1

    client, _ = make_client(json_response(200, body))
    page = client.webhooks.list_page()
    assert [w.id for w in page.webhooks] == ["whk_1", "whk_2"]
    assert (page.page, page.limit, page.total, page.total_pages) == (1, 100, 2, 1)


def test_get_returns_one_endpoint_with_its_description():
    client, rec = make_client(
        json_response(200, {"webhook": webhook_json(description="CI hook")})
    )

    webhook = client.webhooks.get("whk_1")

    assert rec.requests[0].url.path == f"{PATH}/whk_1"
    assert webhook.description == "CI hook"


def test_create_sends_url_events_and_description_and_returns_the_secret():
    body = {"webhook": {**webhook_json(description="CI hook"), "secret": "whsec_abc"}}
    client, rec = make_client(json_response(201, body))

    created = client.webhooks.create(
        url="https://example.com/hook",
        events=["cube.running", "cube.deleted"],
        description="CI hook",
    )

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", PATH)
    assert json.loads(request.content) == {
        "url": "https://example.com/hook",
        "events": ["cube.running", "cube.deleted"],
        "description": "CI hook",
    }
    assert created.secret == "whsec_abc"
    assert created.webhook.id == "whk_1"


def test_the_secret_never_shows_in_a_repr_or_on_the_webhook():
    body = {"webhook": {**webhook_json(description=None), "secret": "whsec_abc123"}}
    client, _ = make_client(json_response(201, body))

    created = client.webhooks.create(url="https://example.com/hook", events=["cube.running"])

    assert created.secret == "whsec_abc123"
    assert "whsec_abc123" not in repr(created)
    assert "whsec_abc123" not in str(created)
    assert "whsec_abc123" not in repr(created.webhook)
    assert "secret" not in created.webhook.additional_properties
    assert "secret" not in created.webhook.to_dict()


def test_create_without_a_description_does_not_send_one():
    body = {"webhook": {**webhook_json(description=None), "secret": "whsec_abc"}}
    client, rec = make_client(json_response(201, body))

    client.webhooks.create(url="https://example.com/hook", events=["cube.running"])

    assert "description" not in json.loads(rec.requests[0].content)


def test_create_rejects_an_unknown_event_before_sending():
    client, rec = make_client()

    with pytest.raises(ValueError):
        client.webhooks.create(url="https://example.com/hook", events=["cube.exploded"])

    assert rec.requests == []


def test_delete_removes_the_endpoint():
    client, rec = make_client(json_response(200, {"success": True}))

    assert client.webhooks.delete("whk_1") is None

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("DELETE", f"{PATH}/whk_1")


def test_deliveries_returns_the_recent_deliveries_newest_first():
    failed = delivery_json("dlv_2", status="failed", responseStatus=500)
    body = {"deliveries": [delivery_json(), failed]}
    client, rec = make_client(json_response(200, body))

    deliveries = client.webhooks.deliveries("whk_1")

    request = rec.requests[0]
    assert request.url.path == f"{PATH}/whk_1/deliveries"
    assert "limit" not in request.url.params
    assert [(d.id, d.status.value, d.response_status) for d in deliveries] == [
        ("dlv_1", "delivered", 200),
        ("dlv_2", "failed", 500),
    ]


def test_deliveries_sends_the_limit():
    client, rec = make_client(json_response(200, {"deliveries": []}))

    assert client.webhooks.deliveries("whk_1", limit=5) == []

    assert rec.requests[0].url.params["limit"] == "5"


def test_a_delivery_that_never_got_an_answer_has_null_status_fields():
    pending = delivery_json(status="pending", lastAttemptAt=None, responseStatus=None)
    body = {"deliveries": [pending]}
    client, _ = make_client(json_response(200, body))

    delivery = client.webhooks.deliveries("whk_1")[0]

    assert (delivery.last_attempt_at, delivery.response_status) == (None, None)


def test_a_missing_endpoint_raises_the_api_error():
    client, _ = make_client(json_response(404, {"error": "Webhook not found"}))

    with pytest.raises(KrovaError) as caught:
        client.webhooks.get("nope")

    assert caught.value.status == 404
