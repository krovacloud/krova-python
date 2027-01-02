"""The ``X-Krova-Signature`` verifier. The cases mirror packages/webhook/test/verify.test.ts of the
Node SDK, so both verifiers accept and refuse the same deliveries."""

from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import asdict

import httpx
import pytest

from krova import (
    KrovaWebhookError,
    compute_webhook_signature,
    parse_webhook_signature,
    verify_webhook,
    verify_webhook_or_raise,
    verify_webhook_request,
)

SECRET = "whsec_test_krova_cloud_secret"
BODY = '{"event":"cube.provisioned","data":{"id":"cube_123"}}'
NOW = 1_700_000_000


def sign(body: str | bytes, secret: str, timestamp: int) -> str:
    raw = body.encode() if isinstance(body, str) else body
    digest = hmac.new(secret.encode(), f"{timestamp}.".encode() + raw, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={digest}"


def check(header: str, *, payload: str | bytes = BODY, secret: str = SECRET, now: int = NOW, **kw):
    return verify_webhook(payload=payload, signature=header, secret=secret, now=now, **kw)


def test_a_valid_signature_passes_with_its_timestamp():
    result = check(sign(BODY, SECRET, NOW))

    assert result.valid is True
    assert result.timestamp == NOW
    assert result.reason is None


def test_a_valid_signature_passes_with_a_bytes_payload():
    assert check(sign(BODY, SECRET, NOW), payload=BODY.encode()).valid is True


def test_a_payload_with_non_ascii_text_is_signed_over_its_utf8_bytes():
    body = '{"name":"café"}'

    assert check(sign(body, SECRET, NOW), payload=body).valid is True
    assert check(sign(body, SECRET, NOW), payload=body.encode("utf-8")).valid is True


def test_a_tampered_body_fails_with_invalid_signature():
    result = check(sign(BODY, SECRET, NOW), payload=BODY + " ")

    assert (result.valid, result.reason) == (False, "invalid_signature")


def test_the_wrong_secret_fails_with_invalid_signature():
    result = check(sign(BODY, SECRET, NOW), secret="whsec_the_wrong_secret")

    assert (result.valid, result.reason) == (False, "invalid_signature")


def test_a_timestamp_past_the_window_fails_and_still_reports_it():
    signed_at = NOW - 301

    result = check(sign(BODY, SECRET, signed_at))

    assert (result.valid, result.reason, result.timestamp) == (
        False,
        "timestamp_out_of_tolerance",
        signed_at,
    )


def test_a_timestamp_in_the_future_beyond_the_window_fails_too():
    result = check(sign(BODY, SECRET, NOW + 301))

    assert (result.valid, result.reason) == (False, "timestamp_out_of_tolerance")


def test_a_timestamp_exactly_at_the_boundary_passes():
    assert check(sign(BODY, SECRET, NOW - 300)).valid is True
    assert check(sign(BODY, SECRET, NOW + 300)).valid is True


def test_a_custom_tolerance_is_honored():
    result = check(sign(BODY, SECRET, NOW - 11), tolerance_seconds=10)

    assert (result.valid, result.reason) == (False, "timestamp_out_of_tolerance")


def test_a_stale_delivery_is_refused_even_though_its_signature_is_genuine():
    """The replay check runs before the signature, so a recorded delivery cannot be reused."""
    header = sign(BODY, SECRET, NOW - 3600)

    assert verify_webhook(payload=BODY, signature=header, secret=SECRET, now=NOW).valid is False
    assert verify_webhook(payload=BODY, signature=header, secret=SECRET, now=NOW - 3600).valid


def test_now_defaults_to_the_clock(monkeypatch):
    monkeypatch.setattr("krova.webhook_verify.time.time", lambda: NOW + 0.9)

    assert verify_webhook(payload=BODY, signature=sign(BODY, SECRET, NOW), secret=SECRET).valid


@pytest.mark.parametrize(
    "bad", ["", "garbage", "t=123", "v1=abcdef", "t=,v1=", "t=notanumber,v1=deadbeef"]
)
def test_a_malformed_header_fails_with_malformed_header(bad):
    result = check(bad)

    assert (result.valid, result.reason) == (False, "malformed_header")


@pytest.mark.parametrize(
    "header",
    [
        "t=1e9,v1=deadbeef",
        "t=0x10,v1=deadbeef",
        "t=0b101,v1=deadbeef",
        "t=+5,v1=deadbeef",
        "t=-5,v1=deadbeef",
        "t=01700000000,v1=deadbeef",
        "t=1.0,v1=deadbeef",
        "t=Infinity,v1=deadbeef",
        "t=١٧٠٠٠٠٠٠٠٠,v1=deadbeef",
        "t=9007199254740993,v1=deadbeef",
    ],
)
def test_a_timestamp_that_is_not_plain_unix_seconds_is_malformed(header):
    with pytest.raises(KrovaWebhookError) as caught:
        parse_webhook_signature(header)

    assert caught.value.reason == "malformed_header"


def test_the_header_parses_in_any_order_and_ignores_unknown_fields():
    parsed = parse_webhook_signature("v1=deadbeef, foo=bar ,t=1700000000")

    assert (parsed.timestamp, parsed.signature) == (1_700_000_000, "deadbeef")


def test_a_plain_integer_timestamp_still_parses():
    parsed = parse_webhook_signature("t=1700000000,v1=deadbeef")

    assert (parsed.timestamp, parsed.signature) == (1_700_000_000, "deadbeef")


def test_compute_signature_matches_a_known_answer_made_outside_python():
    # Computed with OpenSSL, as in the Node test, so the scheme is exactly
    # HMAC_SHA256(secret, "<t>.<rawBody>") as lowercase hex and not just self-consistent:
    #   printf '%s' '1700000000.{"event":"cube.provisioned","data":{"id":"cube_123"}}' \
    #     | openssl dgst -sha256 -hmac 'whsec_known_answer' -r
    secret = "whsec_known_answer"
    body = '{"event":"cube.provisioned","data":{"id":"cube_123"}}'
    expected = "e00e4fd213fa93a87418c9f522d46be2100a3abd9ce8e535b5388185a06b7ac8"

    assert compute_webhook_signature(secret, NOW, body) == expected
    assert compute_webhook_signature(secret, NOW, body.encode()) == expected
    result = verify_webhook(
        payload=body, signature=f"t={NOW},v1={expected}", secret=secret, now=NOW
    )
    assert result.valid is True


def test_or_raise_returns_the_timestamp_on_success():
    assert verify_webhook_or_raise(
        payload=BODY, signature=sign(BODY, SECRET, NOW), secret=SECRET, now=NOW
    ) == NOW


def test_or_raise_raises_with_the_reason():
    with pytest.raises(KrovaWebhookError) as caught:
        verify_webhook_or_raise(
            payload="tampered", signature=sign(BODY, SECRET, NOW), secret=SECRET, now=NOW
        )

    assert caught.value.reason == "invalid_signature"
    assert str(caught.value) == "invalid_signature"


def test_a_signature_off_by_one_character_is_refused():
    header = sign(BODY, SECRET, NOW)
    near_miss = header[:-1] + ("1" if header.endswith("0") else "0")
    assert len(near_miss) == len(header)

    assert check(near_miss).reason == "invalid_signature"


@pytest.mark.parametrize("v1", ["abcd", "zz" * 32, "", "ab cd" + "0" * 59, "0" * 63])
def test_signatures_of_the_wrong_length_or_not_hex_are_refused_without_raising(v1):
    result = check(f"t={NOW},v1={v1}")

    assert result.valid is False
    assert result.reason in ("invalid_signature", "malformed_header")


def test_an_uppercase_hex_signature_is_accepted_as_in_node():
    header = sign(BODY, SECRET, NOW)
    prefix, digest = header.split("v1=")

    assert check(f"{prefix}v1={digest.upper()}").valid is True


def test_the_comparison_is_constant_time(monkeypatch):
    calls: list[tuple[bytes, bytes]] = []
    real = hmac.compare_digest

    def spy(a, b):
        calls.append((a, b))
        return real(a, b)

    monkeypatch.setattr("krova.webhook_verify.hmac.compare_digest", spy)

    check(sign(BODY, SECRET, NOW))

    assert len(calls) == 1


# The request helper: only the signature-bound fields, never the unsigned headers. --------------


def test_verify_request_returns_only_valid_timestamp_and_reason_from_httpx_headers():
    headers = httpx.Headers(
        {
            "X-Krova-Signature": sign(BODY, SECRET, NOW),
            "X-Krova-Event": "cube.running",
            "X-Krova-Delivery": "dlv_abc123",
        }
    )

    result = verify_webhook_request(payload=BODY, headers=headers, secret=SECRET, now=NOW)

    assert result.valid is True
    assert (result.valid, result.reason, result.timestamp) == (True, None, NOW)
    assert asdict(result) == {"valid": True, "reason": None, "timestamp": NOW}
    assert not hasattr(result, "event")
    assert not hasattr(result, "delivery")


def test_verify_request_matches_the_signature_header_in_any_case():
    headers = {"x-krova-signature": sign(BODY, SECRET, NOW), "X-KROVA-EVENT": "space.credit_low"}

    result = verify_webhook_request(payload=BODY, headers=headers, secret=SECRET, now=NOW)

    assert (result.valid, result.timestamp) == (True, NOW)
    assert asdict(result) == {"valid": True, "reason": None, "timestamp": NOW}


def test_verify_request_without_a_signature_header_is_malformed():
    result = verify_webhook_request(payload=BODY, headers={}, secret=SECRET)

    assert (result.valid, result.reason) == (False, "malformed_header")


def test_verify_request_does_not_return_header_fields_for_a_failed_check():
    headers = {"X-Krova-Signature": sign(BODY, SECRET, NOW), "X-Krova-Event": "cube.running"}

    result = verify_webhook_request(payload="tampered", headers=headers, secret=SECRET, now=NOW)

    assert (result.valid, result.reason) == (False, "invalid_signature")
    assert not hasattr(result, "event")
    assert not hasattr(result, "delivery")


def test_unsigned_event_and_delivery_headers_cannot_change_a_verified_delivery():
    """Regression: captured deliveries could be replayed under new unsigned header values."""
    header = sign(BODY, SECRET, NOW)
    first = verify_webhook_request(
        payload=BODY,
        headers={
            "X-Krova-Signature": header,
            "X-Krova-Event": "cube.provisioned",
            "X-Krova-Delivery": "dlv_original",
        },
        secret=SECRET,
        now=NOW,
    )
    replayed = verify_webhook_request(
        payload=BODY,
        headers={
            "X-Krova-Signature": header,
            "X-Krova-Event": "space.credit_low",
            "X-Krova-Delivery": "dlv_forged",
        },
        secret=SECRET,
        now=NOW,
    )

    assert first.valid is True
    assert replayed == first
    assert asdict(replayed) == {"valid": True, "reason": None, "timestamp": NOW}
    assert not hasattr(replayed, "event")
    assert not hasattr(replayed, "delivery")


def test_a_changed_body_with_the_same_headers_is_still_invalid_signature():
    headers = {
        "X-Krova-Signature": sign(BODY, SECRET, NOW),
        "X-Krova-Event": "cube.provisioned",
        "X-Krova-Delivery": "dlv_original",
    }
    changed = BODY.replace("cube.provisioned", "space.credit_low")

    result = verify_webhook_request(payload=changed, headers=headers, secret=SECRET, now=NOW)

    assert (result.valid, result.reason, result.timestamp) == (
        False,
        "invalid_signature",
        NOW,
    )


def test_an_exact_replay_keeps_the_same_verified_timestamp_and_signed_body_key():
    """The timestamp window is not dedupe: an exact replay passes, so dedupe on the signed id."""
    cloud_body = '{"event":"cube.provisioned","id":"dlv_original","data":{"id":"cube_123"}}'
    header = sign(cloud_body, SECRET, NOW)
    headers = {"X-Krova-Signature": header, "X-Krova-Delivery": "dlv_forged"}

    first = verify_webhook_request(payload=cloud_body, headers=headers, secret=SECRET, now=NOW)
    replay = verify_webhook_request(payload=cloud_body, headers=headers, secret=SECRET, now=NOW)
    body = json.loads(cloud_body)

    assert first.valid is True and replay == first
    assert first.timestamp == replay.timestamp == NOW
    assert body["id"] == "dlv_original"  # signed body field for dedupe, not X-Krova-Delivery
    assert body["event"] == "cube.provisioned"  # signed body field for routing, not X-Krova-Event


def test_signed_body_fields_are_independent_of_changed_unsigned_headers():
    header = sign(BODY, SECRET, NOW)
    headers = {
        "X-Krova-Signature": header,
        "X-Krova-Event": "forged.event",
        "X-Krova-Delivery": "dlv_forged",
    }

    result = verify_webhook_request(payload=BODY, headers=headers, secret=SECRET, now=NOW)
    body = json.loads(BODY)

    assert result.valid is True
    assert (body["event"], body["data"]["id"]) == ("cube.provisioned", "cube_123")


def test_a_huge_timestamp_is_malformed_and_never_raises():
    """int() refuses a run of more than 4300 digits, which must not escape as a ValueError."""
    header = f"t={'9' * 5000},v1={'0' * 64}"

    result = verify_webhook(payload=BODY, signature=header, secret=SECRET, now=NOW)
    request = verify_webhook_request(
        payload=BODY, headers={"X-Krova-Signature": header}, secret=SECRET, now=NOW
    )

    assert (result.valid, result.reason) == (False, "malformed_header")
    assert (request.valid, request.reason) == (False, "malformed_header")
    with pytest.raises(KrovaWebhookError):
        parse_webhook_signature(header)


# payload types, tolerance edges and header spacing ----------------------------------------------


@pytest.mark.parametrize("wrap", [bytearray, memoryview])
def test_a_bytearray_or_memoryview_payload_is_signed_as_its_bytes(wrap):
    raw = BODY.encode()

    result = verify_webhook(
        payload=wrap(raw), signature=sign(BODY, SECRET, NOW), secret=SECRET, now=NOW
    )

    assert (result.valid, result.timestamp) == (True, NOW)


def test_a_tolerance_of_zero_accepts_only_the_exact_second():
    header = sign(BODY, SECRET, NOW)

    assert check(header, tolerance_seconds=0).valid is True
    assert check(header, now=NOW + 1, tolerance_seconds=0).reason == "timestamp_out_of_tolerance"
    assert check(header, now=NOW - 1, tolerance_seconds=0).reason == "timestamp_out_of_tolerance"


def test_spaces_around_the_fields_of_the_header_are_ignored():
    digest = sign(BODY, SECRET, NOW).split("v1=")[1]

    result = check(f"v1 = {digest} , t = {NOW}")

    assert (result.valid, result.timestamp) == (True, NOW)


def test_the_timestamp_is_checked_before_the_signature():
    """A stale delivery with a wrong signature reports the age, as the Node verifier does."""
    result = check(f"t={NOW - 1000},v1={'0' * 64}")

    assert (result.valid, result.reason) == (False, "timestamp_out_of_tolerance")


def test_an_empty_secret_does_not_verify_a_delivery_signed_with_a_real_one():
    result = check(sign(BODY, SECRET, NOW), secret="")

    assert (result.valid, result.reason) == (False, "invalid_signature")


@pytest.mark.parametrize("header", [None, 5, b"t=1,v1=ab"])
def test_a_header_that_is_not_text_is_malformed_and_never_raises(header):
    result = verify_webhook(payload=BODY, signature=header, secret=SECRET, now=NOW)

    assert (result.valid, result.reason) == (False, "malformed_header")


def test_verify_request_passes_the_tolerance_through():
    headers = {"X-Krova-Signature": sign(BODY, SECRET, NOW - 11)}

    refused = verify_webhook_request(
        payload=BODY, headers=headers, secret=SECRET, now=NOW, tolerance_seconds=10
    )
    allowed = verify_webhook_request(
        payload=BODY, headers=headers, secret=SECRET, now=NOW, tolerance_seconds=11
    )

    assert refused.reason == "timestamp_out_of_tolerance"
    assert allowed.valid is True


def test_or_raise_reports_the_timestamp_reason_for_a_stale_delivery():
    with pytest.raises(KrovaWebhookError) as caught:
        verify_webhook_or_raise(
            payload=BODY, signature=sign(BODY, SECRET, NOW - 301), secret=SECRET, now=NOW
        )

    assert caught.value.reason == "timestamp_out_of_tolerance"
