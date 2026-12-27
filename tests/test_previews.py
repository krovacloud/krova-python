"""Private preview links of a Cube port: list, create, get and revoke."""

from __future__ import annotations

import json

import pytest
from test_cubes import json_response, make_client

from krova import KrovaError
from krova.models import Preview, PreviewMode, PreviewStatus

PATH = "/api/v1/spaces/spc_1/cubes/cub_1/previews"
LINK = "https://3000-abcdefghijklmnopqrst.s03.2sc.dev/?krova_token=Zm9vYmFy"


def preview_json(preview_id: str = "prv_1", **overrides: object) -> dict:
    return {
        "id": preview_id,
        "cubeId": "cub_1",
        "port": 3000,
        "mode": "view",
        "status": "creating",
        "hostname": "3000-abcdefghijklmnopqrst.s03.2sc.dev",
        "expiresAt": "2026-12-01T01:00:00Z",
        "createdAt": "2026-12-01T00:00:00Z",
        "readyAt": None,
        "endedAt": None,
        "endReason": None,
        **overrides,
    }


def test_list_returns_the_previews_newest_first_as_the_api_sends_them():
    client, rec = make_client(
        json_response(
            200,
            {"previews": [preview_json("b", status="ready"), preview_json("a")]},
        )
    )

    previews = client.previews.list("cub_1")

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", PATH)
    assert [p.id for p in previews] == ["b", "a"]
    assert isinstance(previews[0], Preview)
    assert previews[0].status is PreviewStatus.READY
    assert previews[0].mode is PreviewMode.VIEW


def test_create_sends_only_the_port_by_default_and_returns_the_link_once():
    client, rec = make_client(
        json_response(202, {"preview": preview_json(), "link": LINK}),
    )

    created = client.previews.create("cub_1", port=3000)

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", PATH)
    assert json.loads(request.content) == {"port": 3000}
    assert "idempotency-key" not in request.headers
    assert created.link == LINK
    assert created.link_shown_once is False
    assert created.preview.id == "prv_1"
    assert created.preview.status is PreviewStatus.CREATING


def test_create_sends_mode_ttl_and_the_idempotency_key():
    client, rec = make_client(
        json_response(202, {"preview": preview_json(mode="control"), "link": LINK}),
    )

    created = client.previews.create(
        "cub_1", port=8080, mode="control", ttl_seconds=7200, idempotency_key="once"
    )

    request = rec.requests[0]
    assert json.loads(request.content) == {"port": 8080, "mode": "control", "ttlSeconds": 7200}
    assert request.headers["idempotency-key"] == "once"
    assert created.preview.mode is PreviewMode.CONTROL


def test_create_rejects_an_unknown_mode_before_sending():
    client, rec = make_client()

    with pytest.raises(ValueError):
        client.previews.create("cub_1", port=3000, mode="admin")  # type: ignore[arg-type]

    assert rec.requests == []


def test_a_replayed_create_has_no_link_and_says_it_was_shown_once():
    client, _ = make_client(
        json_response(
            202,
            {"preview": preview_json(status="ready"), "link": None, "linkShownOnce": True},
            {"Idempotency-Replayed": "true"},
        )
    )

    created = client.previews.create("cub_1", port=3000, idempotency_key="once")

    assert created.link is None
    assert created.link_shown_once is True


def test_the_link_is_a_bearer_token_so_it_stays_out_of_repr():
    client, _ = make_client(json_response(202, {"preview": preview_json(), "link": LINK}))

    created = client.previews.create("cub_1", port=3000)

    assert "krova_token" not in repr(created)
    assert "Zm9vYmFy" not in repr(created)


def test_get_returns_one_preview():
    body = {"preview": preview_json(status="ready", readyAt="2026-12-01T00:00:20Z")}
    client, rec = make_client(json_response(200, body))

    preview = client.previews.get("cub_1", "prv_1")

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", f"{PATH}/prv_1")
    assert preview.status is PreviewStatus.READY
    assert preview.ready_at is not None


def test_delete_revokes_and_returns_the_preview_while_the_host_confirms():
    client, rec = make_client(json_response(202, {"preview": preview_json(status="revoking")}))

    preview = client.previews.delete("cub_1", "prv_1")

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("DELETE", f"{PATH}/prv_1")
    assert preview.status is PreviewStatus.REVOKING


@pytest.mark.parametrize(
    ("status", "code", "message"),
    [
        (403, "abuse_notice", "An abuse notice blocks new preview links."),
        (409, "disabled", "Previews are not available right now."),
        (409, "cube_pending_deletion", "The Cube is being deleted."),
        (503, "unavailable", "The preview service is not available right now."),
    ],
)
def test_create_refusals_carry_the_status_and_the_code(status, code, message):
    client, _ = make_client(json_response(status, {"error": message, "code": code}))

    with pytest.raises(KrovaError) as caught:
        client.previews.create("cub_1", port=3000)

    assert (caught.value.status, caught.value.code, caught.value.message) == (
        status,
        code,
        message,
    )


def test_a_preview_that_does_not_exist_raises_404():
    client, _ = make_client(json_response(404, {"error": "Preview not found"}))

    with pytest.raises(KrovaError) as caught:
        client.previews.get("cub_1", "nope")

    assert caught.value.status == 404


def test_the_preview_webhook_events_are_accepted_by_webhooks_create():
    body = {
        "webhook": {
            "id": "wh_1",
            "url": "https://example.com/hook",
            "events": ["cube.preview.created", "cube.preview.expired", "cube.preview.revoked"],
            "enabled": True,
            "description": None,
            "secret": "whsec_x",
            "createdAt": "2026-12-01T00:00:00Z",
            "updatedAt": "2026-12-01T00:00:00Z",
        }
    }
    client, rec = make_client(json_response(201, body))

    client.webhooks.create(
        url="https://example.com/hook",
        events=["cube.preview.created", "cube.preview.expired", "cube.preview.revoked"],
    )

    assert json.loads(rec.requests[0].content)["events"] == [
        "cube.preview.created",
        "cube.preview.expired",
        "cube.preview.revoked",
    ]


REFUSED_PORTS = [22, 2019, 2822, 2823, 2824, 2825, 2826]


def _refused_ports(text: str) -> list[int]:
    """Read the ports out of 'ports 22, 2019, ... and N are refused' (line breaks allowed)."""
    import re

    match = re.search(r"ports\s+([\d,\s]+?\s+and\s+\d+)\s+are\s+refused", text, re.I)
    assert match, "the refused-port sentence is missing"
    return [int(n) for n in re.findall(r"\d+", match.group(1))]


def test_the_refused_port_list_matches_in_the_docstring_and_the_committed_openapi():
    import inspect
    import json
    from pathlib import Path

    from krova.previews import Previews

    spec = json.loads((Path(__file__).parent.parent / "openapi.json").read_text())
    description = spec["paths"]["/spaces/{spaceId}/cubes/{cubeId}/previews"]["post"]["description"]

    assert _refused_ports(inspect.getdoc(Previews.create)) == REFUSED_PORTS
    assert _refused_ports(description) == REFUSED_PORTS
