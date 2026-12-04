"""Custom domains on a Cube: list, add, update, DNS records and delete."""

from __future__ import annotations

import json

import pytest
from test_cubes import json_response, make_client

from krova import KrovaError

PATH = "/api/v1/spaces/spc_1/cubes/cub_1/domains"


def domain_json(mapping_id: str = "dom_1", **overrides: object) -> dict:
    return {
        "id": mapping_id,
        "cubeId": "cub_1",
        "domain": "app.example.com",
        "port": 3000,
        "status": "active",
        "ingressStatus": None,
        "securityHeadersMode": "enforced",
        "responseHeaderTimeoutSecs": 60,
        "responseHeaderOverrides": None,
        "requestHeaderOverrides": None,
        "maxRequestBodyMb": None,
        "responseCompression": False,
        "ipAllowList": None,
        "ipDenyList": None,
        "basicAuthUser": None,
        "basicAuthEnabled": False,
        "corsConfig": None,
        "originScheme": "http",
        "proxyProtocol": None,
        "isWildcard": False,
        "wildcardCertState": None,
        "acmeDelegationTarget": None,
        "createdAt": "2026-11-01T09:00:00.000Z",
        "updatedAt": "2026-11-01T09:00:00.000Z",
        **overrides,
    }


RECORD = {
    "id": "routing",
    "type": "CNAME",
    "host": "app.example.com",
    "value": "cub-1.krova.cloud",
    "purpose": "routing",
    "mustBeGrey": False,
    "proxyOk": True,
}

ALL_SETTINGS = dict(
    security_headers_mode="app_managed",
    response_header_timeout_secs=120,
    response_header_overrides={"set": {"X-App": "1"}, "remove": ["Server"]},
    request_header_overrides={"set": {"X-Edge": "krova"}},
    max_request_body_mb=50,
    cors_config={"allowedOrigins": ["https://example.com"], "maxAgeSeconds": 600},
    origin_scheme="https",
    proxy_protocol="v2",
    confirm_mixed_proxy_protocol=True,
    response_compression=True,
    ip_allow_list=["203.0.113.0/24"],
    ip_deny_list=["198.51.100.7"],
    basic_auth_user="admin",
    basic_auth_password="s3cret",
)

ALL_SETTINGS_ON_THE_WIRE = {
    "securityHeadersMode": "app_managed",
    "responseHeaderTimeoutSecs": 120,
    "responseHeaderOverrides": {"set": {"X-App": "1"}, "remove": ["Server"]},
    "requestHeaderOverrides": {"set": {"X-Edge": "krova"}},
    "maxRequestBodyMb": 50,
    "corsConfig": {"allowedOrigins": ["https://example.com"], "maxAgeSeconds": 600},
    "originScheme": "https",
    "proxyProtocol": "v2",
    "confirmMixedProxyProtocol": True,
    "responseCompression": True,
    "ipAllowList": ["203.0.113.0/24"],
    "ipDenyList": ["198.51.100.7"],
    "basicAuthUser": "admin",
    "basicAuthPassword": "s3cret",
}


def test_list_returns_the_domains_of_the_cube():
    client, rec = make_client(json_response(200, {"domains": [domain_json(), domain_json("d2")]}))

    domains = client.domains.list("cub_1")

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("GET", PATH)
    assert [d.id for d in domains] == ["dom_1", "d2"]
    assert domains[0].domain == "app.example.com"


def test_a_domain_with_a_null_proxy_protocol_and_cert_state_parses():
    """The API sends null for both when they are off or do not apply, which the spec's
    nullable enums do not allow the generated model to hold."""
    client, _ = make_client(json_response(200, {"domains": [domain_json()]}))

    domain = client.domains.list("cub_1")[0]

    assert domain.proxy_protocol is None
    assert domain.wildcard_cert_state is None
    assert domain.origin_scheme.value == "http"


def test_a_parsed_domain_with_null_enums_can_be_turned_back_into_json():
    """to_dict on the generated model raises on a null enum; the SDK's Domain must not."""
    client, _ = make_client(json_response(200, {"domains": [domain_json()]}))

    domain = client.domains.list("cub_1")[0]
    data = domain.to_dict()

    assert data["proxyProtocol"] is None
    assert data["wildcardCertState"] is None
    assert data["originScheme"] == "http"
    assert domain.proxy_protocol is None  # the null is still there afterwards


def test_a_parsed_domain_round_trips_through_its_own_dict():
    client, _ = make_client(
        json_response(
            200,
            {"domains": [domain_json(proxyProtocol="v2", wildcardCertState="issuing")]},
        )
    )
    domain = client.domains.list("cub_1")[0]

    again = type(domain).from_dict(domain.to_dict())

    assert again == domain


def test_a_domain_with_null_enums_round_trips_through_its_own_dict():
    client, _ = make_client(json_response(200, {"domains": [domain_json(extraField=1)]}))
    domain = client.domains.list("cub_1")[0]

    again = type(domain).from_dict(domain.to_dict())

    assert again == domain
    assert again.proxy_protocol is None
    assert again.additional_properties == {"extraField": 1}


def test_to_dict_does_not_change_the_domain():
    client, _ = make_client(json_response(200, {"domains": [domain_json()]}))
    domain = client.domains.list("cub_1")[0]

    domain.to_dict()

    assert (domain.proxy_protocol, domain.wildcard_cert_state) == (None, None)


def test_a_parsed_domain_is_still_a_generated_domain():
    from krova.models import Domain

    client, _ = make_client(json_response(200, {"domains": [domain_json()]}))

    assert isinstance(client.domains.list("cub_1")[0], Domain)


def test_a_domain_with_proxy_protocol_and_cert_state_keeps_them():
    body = domain_json(proxyProtocol="v1", wildcardCertState="ready", isWildcard=True)
    client, _ = make_client(json_response(200, {"domains": [body]}))

    domain = client.domains.list("cub_1")[0]

    assert domain.proxy_protocol.value == "v1"
    assert domain.wildcard_cert_state.value == "ready"


def test_create_sends_domain_and_port_only_by_default():
    client, rec = make_client(
        json_response(201, {"domain": domain_json(), "records": [RECORD]})
    )

    created = client.domains.create("cub_1", domain="app.example.com", port=3000)

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", PATH)
    assert "idempotency-key" not in request.headers
    assert json.loads(request.content) == {"domain": "app.example.com", "port": 3000}
    assert created.domain.id == "dom_1"
    assert [r.host for r in created.records] == ["app.example.com"]


def test_create_sends_every_domain_setting_in_the_api_names():
    client, rec = make_client(
        json_response(201, {"domain": domain_json(), "records": [RECORD]})
    )

    client.domains.create(
        "cub_1", domain="app.example.com", port=3000, idempotency_key="once", **ALL_SETTINGS
    )

    request = rec.requests[0]
    assert request.headers["idempotency-key"] == "once"
    assert json.loads(request.content) == {
        "domain": "app.example.com",
        "port": 3000,
        **ALL_SETTINGS_ON_THE_WIRE,
    }


def test_create_sends_null_to_clear_a_nullable_setting():
    client, rec = make_client(
        json_response(201, {"domain": domain_json(), "records": [RECORD]})
    )

    client.domains.create(
        "cub_1", domain="a.example.com", port=80, cors_config=None, max_request_body_mb=None
    )

    assert json.loads(rec.requests[0].content) == {
        "domain": "a.example.com",
        "port": 80,
        "corsConfig": None,
        "maxRequestBodyMb": None,
    }


def test_create_rejects_an_unknown_setting_value_before_sending():
    client, rec = make_client()

    with pytest.raises(ValueError):
        client.domains.create(
            "cub_1",
            domain="a.example.com",
            port=80,
            origin_scheme="ftp",  # type: ignore[arg-type]
        )

    assert rec.requests == []


def test_update_sends_only_the_settings_given():
    client, rec = make_client(json_response(200, {"domain": domain_json(responseCompression=True)}))

    domain = client.domains.update("cub_1", "dom_1", response_compression=True)

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("PATCH", f"{PATH}/dom_1")
    assert json.loads(request.content) == {"responseCompression": True}
    assert domain.response_compression is True


def test_update_sends_every_domain_setting_in_the_api_names():
    client, rec = make_client(json_response(200, {"domain": domain_json()}))

    client.domains.update("cub_1", "dom_1", **ALL_SETTINGS)

    assert json.loads(rec.requests[0].content) == ALL_SETTINGS_ON_THE_WIRE


def test_update_with_none_clears_basic_auth_and_the_lists():
    client, rec = make_client(json_response(200, {"domain": domain_json()}))

    client.domains.update(
        "cub_1", "dom_1", basic_auth_user=None, ip_allow_list=None, proxy_protocol=None
    )

    assert json.loads(rec.requests[0].content) == {
        "basicAuthUser": None,
        "ipAllowList": None,
        "proxyProtocol": None,
    }


def test_records_returns_the_dns_records_and_what_krova_sees():
    body = {
        "domain": "app.example.com",
        "isWildcard": False,
        "records": [
            {
                "id": "routing",
                "type": "CNAME",
                "host": "app.example.com",
                "value": "cub-1.krova.cloud",
                "purpose": "routing",
                "state": "missing",
                "detail": "Not published yet",
            }
        ],
        "summary": {"found": 0, "total": 1, "complete": False},
        "checkedAt": "2026-11-01T09:05:00.000Z",
    }
    client, rec = make_client(json_response(200, body))

    result = client.domains.records("cub_1", "dom_1")

    assert rec.requests[0].url.path == f"{PATH}/dom_1/records"
    assert result.summary.complete is False
    assert [(r.host, r.state.value) for r in result.records] == [("app.example.com", "missing")]


def test_delete_removes_the_domain():
    client, rec = make_client(json_response(200, {"success": True}))

    assert client.domains.delete("cub_1", "dom_1") is None

    assert (rec.requests[0].method, rec.requests[0].url.path) == ("DELETE", f"{PATH}/dom_1")


def test_a_rejected_domain_raises_the_api_error():
    client, _ = make_client(json_response(409, {"error": "Domain already attached"}))

    with pytest.raises(KrovaError) as caught:
        client.domains.create("cub_1", domain="app.example.com", port=80)

    assert caught.value.status == 409
