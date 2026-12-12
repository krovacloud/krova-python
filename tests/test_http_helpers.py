"""The small pure helpers under the transport: Retry-After parsing, URL and field naming, and the
loopback test behind the cleartext base-URL refusal."""

from __future__ import annotations

import email.utils
import time

import pytest

from krova._generated.types import UNSET
from krova._http import JsonBody, api_url, body_dict, camel, parse_retry_after
from krova.client import _is_loopback

# parse_retry_after ------------------------------------------------------------------------------


@pytest.mark.parametrize("value", [None, "", "   ", "\t"])
def test_a_missing_or_blank_retry_after_is_none(value):
    assert parse_retry_after(value) is None


@pytest.mark.parametrize(
    ("value", "seconds"),
    [("3", 3.0), (" 7 ", 7.0), ("2.5", 2.5), ("0", 0.0), ("1e1", 10.0)],
)
def test_seconds_are_read_as_a_number_after_trimming(value, seconds):
    assert parse_retry_after(value) == seconds


def test_a_negative_number_of_seconds_is_zero():
    assert parse_retry_after("-5") == 0.0


@pytest.mark.parametrize("value", ["nan", "inf", "-inf", "1_0", "soon", "0x10"])
def test_a_value_that_is_not_a_finite_plain_number_or_a_date_is_none(value):
    assert parse_retry_after(value) is None


def test_an_http_date_is_the_seconds_from_now():
    when = email.utils.formatdate(time.time() + 30, usegmt=True)

    seconds = parse_retry_after(when)

    assert seconds is not None
    assert 25 < seconds <= 30


def test_a_date_with_no_zone_is_read_as_utc():
    when = email.utils.formatdate(time.time() + 30, usegmt=True).removesuffix(" GMT")

    seconds = parse_retry_after(when)

    assert seconds is not None
    assert 25 < seconds <= 30


def test_a_date_in_the_past_is_zero():
    assert parse_retry_after(email.utils.formatdate(time.time() - 3600, usegmt=True)) == 0.0


# api_url ----------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "given",
    [
        "https://krova.cloud",
        "https://krova.cloud/",
        "https://krova.cloud/api/v1",
        "https://krova.cloud/api/v1/",
    ],
)
def test_api_url_adds_the_path_once(given):
    assert api_url(given) == "https://krova.cloud/api/v1"


def test_api_url_keeps_a_prefix_in_front_of_the_api_path():
    assert api_url("https://gateway.example/krova") == "https://gateway.example/krova/api/v1"


# camel and body_dict ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("snake", "camelcase"),
    [
        ("name", "name"),
        ("ram_gb", "ramGb"),
        ("max_request_body_mb", "maxRequestBodyMb"),
        ("delete_when_stopped", "deleteWhenStopped"),
    ],
)
def test_camel_turns_a_python_name_into_the_api_name(snake, camelcase):
    assert camel(snake) == camelcase


def test_body_dict_drops_unset_fields_and_keeps_none():
    body = body_dict(idle_timeout_minutes=None, name="box", delete_after=UNSET)

    assert body == {"idleTimeoutMinutes": None, "name": "box"}


def test_body_dict_with_every_field_unset_is_empty():
    assert body_dict(a_b=UNSET, c=UNSET) == {}


def test_json_body_hands_out_a_copy():
    data = {"a": 1}
    body = JsonBody(data)

    out = body.to_dict()
    out["a"] = 2

    assert body.to_dict() == {"a": 1}
    assert data == {"a": 1}


# _is_loopback -----------------------------------------------------------------------------------


@pytest.mark.parametrize("host", ["localhost", "LOCALHOST", "127.0.0.1", "127.5.5.5", "::1"])
def test_loopback_hosts(host):
    assert _is_loopback(host) is True


@pytest.mark.parametrize(
    "host",
    [
        None,
        "",
        "10.0.0.1",
        "0.0.0.0",
        "example.com",
        "localhost.evil.example",
        "127.0.0.1.evil.example",
    ],
)
def test_hosts_that_are_not_loopback(host):
    assert _is_loopback(host) is False
