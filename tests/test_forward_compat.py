"""What the SDK does with answers and sends it was not written for: new response values, and a
create that is sent again."""

from __future__ import annotations

import json
from enum import Enum
from pathlib import Path

import httpx
import pytest
from test_cubes import Recorder, cube_json, json_response, make_client

from krova import Krova
from krova._generated import models as generated_models
from krova._generated.models.cube_billing import CubeBilling
from krova._generated.models.cube_state import CubeState
from krova._generated.models.post_spaces_space_id_cubes_body_billing import (
    PostSpacesSpaceIdCubesBodyBilling,
)

MODELS = Path(generated_models.__file__).parent


def test_a_cube_in_a_state_the_sdk_does_not_know_still_reads():
    body = {"cube": {**cube_json("running"), "state": "archived"}}
    client, _ = make_client(json_response(200, body))

    cube = client.cubes.get("cub_1")

    assert cube.state == "archived"
    assert cube.data.state != CubeState.RUNNING
    assert cube.data.state.value == "archived"


def test_a_list_with_one_new_state_and_one_new_billing_kind_still_lists_every_cube():
    cubes = [
        cube_json("running", "cub_1"),
        {**cube_json("running", "cub_2"), "state": "archived", "billing": "reserved"},
    ]
    pagination = {"page": 1, "limit": 100, "total": 2, "totalPages": 1}
    client, _ = make_client(json_response(200, {"cubes": cubes, "pagination": pagination}))

    listed = client.cubes.list()

    assert [(c.id, c.state, c.billing) for c in listed] == [
        ("cub_1", "running", "pool"),
        ("cub_2", "archived", "reserved"),
    ]


def test_a_new_field_beside_the_known_ones_is_kept_and_read():
    client, _ = make_client(json_response(200, {"cube": {**cube_json("running"), "tier": "x"}}))

    cube = client.cubes.get("cub_1")

    assert cube.state == "running"
    assert cube.data.additional_properties["tier"] == "x"


def test_a_value_that_is_not_text_is_still_refused_by_an_enum():
    with pytest.raises(ValueError):
        CubeState(5)


def test_an_enum_that_only_the_request_uses_stays_closed():
    with pytest.raises(ValueError):
        PostSpacesSpaceIdCubesBodyBilling("hourly")
    assert CubeBilling("hourly").value == "hourly"


def test_every_generated_enum_is_open_unless_it_belongs_to_a_request_body():
    """``scripts/open_enums.py`` ran over the committed tree: a response enum accepts a new value
    and a request-body enum refuses it."""
    checked = {"open": 0, "closed": 0}
    for path in sorted(MODELS.glob("*.py")):
        module = __import__(f"krova._generated.models.{path.stem}", fromlist=["x"])
        for value in vars(module).values():
            if not (isinstance(value, type) and issubclass(value, Enum) and value is not Enum):
                continue
            if value.__module__ != module.__name__:
                continue
            if "_body" in path.stem:
                with pytest.raises(ValueError):
                    value("a-value-from-the-future")
                checked["closed"] += 1
            else:
                assert value("a-value-from-the-future").value == "a-value-from-the-future"
                checked["open"] += 1
    assert checked["open"] > 50
    assert checked["closed"] > 5


# A create sent again after a 429 or a 503. -----------------------------------------------------


def client_with(*responses: httpx.Response, **options) -> tuple[Krova, Recorder]:
    recorder = Recorder(*responses)
    client = Krova(
        api_key="kro_test",
        space_id="spc_1",
        transport=httpx.MockTransport(recorder),
        **options,
    )
    return client, recorder


def create(client: Krova, **extra):
    return client.cubes.create(
        name="db",
        image="ubuntu-24.04",
        vcpu=2,
        ram_gb=4,
        disk_gb=80,
        ssh_public_key="ssh-ed25519 AAAA test",
        billing="monthly",
        **extra,
    )


def test_a_create_with_no_key_sends_one_and_the_retry_after_a_503_sends_the_same(monkeypatch):
    monkeypatch.setattr("krova._http.time.sleep", lambda _seconds: None)
    client, rec = client_with(
        json_response(503, {"error": "busy"}),
        json_response(201, {"cube": cube_json()}),
    )

    create(client)

    first, second = rec.requests
    assert first.headers["idempotency-key"]
    assert first.headers["idempotency-key"] == second.headers["idempotency-key"]
    assert first.content == second.content


def test_two_creates_with_no_key_do_not_share_one():
    client, rec = client_with(
        json_response(201, {"cube": cube_json()}),
        json_response(201, {"cube": cube_json(cube_id="cub_2")}),
    )

    create(client)
    create(client)

    assert rec.requests[0].headers["idempotency-key"] != rec.requests[1].headers["idempotency-key"]


def test_a_create_keeps_the_key_the_caller_gave():
    client, rec = client_with(json_response(201, {"cube": cube_json()}))

    create(client, idempotency_key="mine")

    assert rec.requests[0].headers["idempotency-key"] == "mine"
    assert json.loads(rec.requests[0].content)["billing"] == "monthly"
