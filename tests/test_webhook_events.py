"""The WebhookEvent type must list exactly the events the API knows."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import get_args

import gen_webhook_events
import pytest

import krova
from krova import WEBHOOK_EVENTS, WebhookEvent, verify_webhook_request
from krova._generated.models.post_spaces_space_id_webhooks_body_events_item import (
    PostSpacesSpaceIdWebhooksBodyEventsItem,
)
from krova.webhook_verify import compute_webhook_signature

ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_EVENTS = ROOT.parent / "krova-cloud" / "lib" / "webhook-events.ts"


def enum_names() -> set[str]:
    return {member.value for member in PostSpacesSpaceIdWebhooksBodyEventsItem}


def spec_names() -> set[str]:
    spec = json.loads((ROOT / "openapi.json").read_text())
    schema = spec["paths"]["/spaces/{spaceId}/webhooks"]["post"]["requestBody"]["content"][
        "application/json"
    ]["schema"]
    return set(schema["properties"]["events"]["items"]["enum"])


def test_type_names_equal_the_generated_enum():
    assert set(get_args(WebhookEvent)) == enum_names()
    assert len(get_args(WebhookEvent)) == len(set(get_args(WebhookEvent)))


def test_type_names_equal_the_openapi_snapshot():
    assert set(get_args(WebhookEvent)) == spec_names()
    assert len(spec_names()) > 0


def test_the_runtime_tuple_matches_the_type():
    assert WEBHOOK_EVENTS == get_args(WebhookEvent)


def test_the_checked_in_file_is_what_the_script_writes():
    path = ROOT / "krova" / "webhook_events.py"
    assert path.read_text() == gen_webhook_events.render(), (
        "krova/webhook_events.py is out of date: run scripts/gen_webhook_events.py"
    )
    assert gen_webhook_events.main(["--check"]) == 0


def test_the_type_is_exported():
    assert "WebhookEvent" in krova.__all__
    assert "WEBHOOK_EVENTS" in krova.__all__


def test_the_server_list_matches_when_the_workspace_has_it():
    if not WORKSPACE_EVENTS.is_file():
        pytest.skip("the krova-cloud workspace file is not available here")
    # Each entry of the server's list is `value: "<event>",`.
    found = set(re.findall(r'value:\s*"([^"]+)"', WORKSPACE_EVENTS.read_text()))
    if not found:
        pytest.skip("could not read event names from the workspace file")
    assert set(get_args(WebhookEvent)) == found


def test_a_signed_body_event_this_sdk_does_not_list_still_verifies_as_text():
    body = b'{"event": "cube.brand_new_event", "id": "dlv_1", "x": 1}'
    now = 1_700_000_000
    signature = f"t={now},v1={compute_webhook_signature('s3cret', now, body)}"
    result = verify_webhook_request(
        payload=body,
        headers={
            "X-Krova-Signature": signature,
            "X-Krova-Event": "cube.brand_new_event",
            "X-Krova-Delivery": "dlv_1",
        },
        secret="s3cret",
        now=now,
    )
    assert result.valid
    assert not hasattr(result, "event")
    assert not hasattr(result, "delivery")
    # The signed body, not the unsigned headers, is what a receiver routes and dedupes on.
    parsed = json.loads(body)
    assert parsed["event"] == "cube.brand_new_event"
    assert parsed["event"] not in WEBHOOK_EVENTS
    assert parsed["id"] == "dlv_1"
