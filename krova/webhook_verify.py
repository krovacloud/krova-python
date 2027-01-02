"""Verify the ``X-Krova-Signature`` header of a webhook Krova sends to you.

Krova signs each delivery with HMAC-SHA256 over ``"<timestamp>.<raw body>"`` and sends the result
as ``X-Krova-Signature: t=<unix seconds>,v1=<lowercase hex>``. These helpers recompute it, compare
it in constant time and refuse a timestamp more than 300 seconds from now. They follow
``verify.ts`` of ``@krovacloud/webhook``, and use only the standard library.

The signature covers the timestamp and the raw body, nothing else. The ``X-Krova-Event`` and
``X-Krova-Delivery`` headers are informational metadata, not covered by the signature, so never
route or deduplicate on them: read the signed JSON body instead (``event`` and ``id`` for Cloud
webhooks, ``processId`` with process hooks). The timestamp tolerance bounds how long a captured
delivery stays fresh; it is not deduplication, so a delivery replayed inside the window still
verifies and you must deduplicate on the signed body's id.

Always verify the raw body exactly as it arrived. A body that was parsed and written out again no
longer matches its signature.
"""

from __future__ import annotations

import hashlib
import hmac
import re
import time
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal

DEFAULT_TOLERANCE_SECONDS = 300

SIGNATURE_HEADER = "x-krova-signature"
# Informational metadata Krova sends beside the signature. The signature does not cover these
# headers and nothing here returns them as verified: route and deduplicate on the signed JSON body
# (``event`` and ``id`` for Cloud webhooks, ``processId`` for process hooks).
EVENT_HEADER = "x-krova-event"
DELIVERY_HEADER = "x-krova-delivery"

WebhookErrorReason = Literal["malformed_header", "timestamp_out_of_tolerance", "invalid_signature"]

# JavaScript's Number.MAX_SAFE_INTEGER, the bound the Node verifier puts on the timestamp.
_MAX_SAFE_INTEGER = 2**53 - 1
_MAX_TIMESTAMP_DIGITS = len(str(_MAX_SAFE_INTEGER))
# A canonical UNIX-seconds timestamp: ASCII digits, no sign, no leading zero, no exponent.
_TIMESTAMP = re.compile(r"[1-9][0-9]*")
_HEX = re.compile(r"[0-9a-fA-F]+")


class KrovaWebhookError(Exception):
    """A webhook failed verification. ``reason`` is ``"malformed_header"`` (the header has no
    usable ``t`` and ``v1``), ``"timestamp_out_of_tolerance"`` (too old or too far ahead, likely a
    replay) or ``"invalid_signature"`` (the recomputed HMAC did not match)."""

    def __init__(self, reason: WebhookErrorReason, message: str | None = None) -> None:
        super().__init__(message or reason)
        self.reason = reason


@dataclass(frozen=True)
class ParsedSignature:
    """The two parts of an ``X-Krova-Signature`` header."""

    timestamp: int
    """The signed UNIX time in seconds, from ``t=``."""
    signature: str
    """The hex HMAC-SHA256, from ``v1=``."""


@dataclass(frozen=True)
class VerifyResult:
    """The answer of a check that does not raise. Trust the payload only when ``valid`` is true.

    The signature covers only the timestamp and the raw body, so these are the only facts a pass
    attests to: ``timestamp`` is the signed time, set when the header parsed, and ``reason`` is
    set when ``valid`` is false. Read the event name and delivery id from the verified raw body,
    never from the unsigned ``X-Krova-Event`` or ``X-Krova-Delivery`` headers.
    """

    valid: bool
    reason: WebhookErrorReason | None = None
    timestamp: int | None = None


def parse_webhook_signature(header: str) -> ParsedSignature:
    """Split ``t=<unix seconds>,v1=<hex>`` into its parts. Fields may come in any order and
    unknown ones are ignored, so a later signature version does not break this one.

    The timestamp must be plain digits with no leading zero (``1e9``, ``0x10``, ``+5``, ``1.0``
    and ``01700000000`` are refused) and fit in 2**53 - 1. Raises ``KrovaWebhookError`` with
    reason ``malformed_header`` if either field is missing or the timestamp is not valid.
    """
    if not isinstance(header, str) or not header:
        raise KrovaWebhookError("malformed_header", "Signature header is empty")

    timestamp: int | None = None
    signature: str | None = None
    for part in header.split(","):
        key, equals, value = part.partition("=")
        if not equals:
            continue
        key, value = key.strip(), value.strip()
        if key == "t":
            # The length check comes first: int() raises ValueError on a run of more than 4300
            # digits, and 2**53 - 1 has 16.
            if (
                len(value) <= _MAX_TIMESTAMP_DIGITS
                and _TIMESTAMP.fullmatch(value)
                and int(value) <= _MAX_SAFE_INTEGER
            ):
                timestamp = int(value)
        elif key == "v1" and value:
            signature = value

    if timestamp is None or signature is None:
        raise KrovaWebhookError(
            "malformed_header", "Signature header must contain both 't' and 'v1' fields"
        )
    return ParsedSignature(timestamp=timestamp, signature=signature)


def _as_bytes(payload: str | bytes | bytearray | memoryview) -> bytes:
    return payload.encode("utf-8") if isinstance(payload, str) else bytes(payload)


def compute_webhook_signature(
    secret: str, timestamp: int, payload: str | bytes | bytearray | memoryview
) -> str:
    """The signature Krova sends for this delivery: ``HMAC_SHA256(secret, "<t>." + body)`` as
    lowercase hex. A string payload is signed as its UTF-8 bytes."""
    mac = hmac.new(secret.encode("utf-8"), f"{timestamp}.".encode(), hashlib.sha256)
    mac.update(_as_bytes(payload))
    return mac.hexdigest()


def _equal_hex(expected: str, given: str) -> bool:
    """Constant-time comparison of two hex strings; ``False`` for a different length or text that
    is not hex."""
    if len(expected) != len(given) or not _HEX.fullmatch(given):
        return False
    return hmac.compare_digest(bytes.fromhex(expected), bytes.fromhex(given))


def verify_webhook(
    *,
    payload: str | bytes | bytearray | memoryview,
    signature: str,
    secret: str,
    tolerance_seconds: int = DEFAULT_TOLERANCE_SECONDS,
    now: int | None = None,
) -> VerifyResult:
    """Check a delivery without raising; read ``valid`` before trusting ``payload``.

    ``payload`` is the raw request body, ``signature`` the whole ``X-Krova-Signature`` value and
    ``secret`` the signing secret returned when the endpoint was created. The signed time must be
    within ``tolerance_seconds`` of ``now`` (default 300 seconds, in either direction).
    ``now`` is seconds since the epoch and defaults to the clock; set it in tests.
    """
    try:
        parsed = parse_webhook_signature(signature)
    except KrovaWebhookError as error:
        return VerifyResult(valid=False, reason=error.reason)

    current = int(time.time()) if now is None else now
    if abs(current - parsed.timestamp) > tolerance_seconds:
        return VerifyResult(
            valid=False, reason="timestamp_out_of_tolerance", timestamp=parsed.timestamp
        )

    expected = compute_webhook_signature(secret, parsed.timestamp, payload)
    if not _equal_hex(expected, parsed.signature):
        return VerifyResult(valid=False, reason="invalid_signature", timestamp=parsed.timestamp)
    return VerifyResult(valid=True, timestamp=parsed.timestamp)


def verify_webhook_or_raise(
    *,
    payload: str | bytes | bytearray | memoryview,
    signature: str,
    secret: str,
    tolerance_seconds: int = DEFAULT_TOLERANCE_SECONDS,
    now: int | None = None,
) -> int:
    """The same checks as ``verify_webhook``, raising ``KrovaWebhookError`` (with its ``reason``)
    on failure. Returns the signed timestamp."""
    result = verify_webhook(
        payload=payload,
        signature=signature,
        secret=secret,
        tolerance_seconds=tolerance_seconds,
        now=now,
    )
    if result.reason is not None or result.timestamp is None:
        raise KrovaWebhookError(result.reason or "invalid_signature")
    return result.timestamp


def verify_webhook_request(
    *,
    payload: str | bytes | bytearray | memoryview,
    headers: Mapping[str, str],
    secret: str,
    tolerance_seconds: int = DEFAULT_TOLERANCE_SECONDS,
    now: int | None = None,
) -> VerifyResult:
    """Verify a delivery from its headers, returning only the signature-bound fields.

    ``headers`` is anything that has ``items()`` with string values: a dict, ``httpx.Headers``,
    Flask's ``request.headers`` or Starlette's ``request.headers``. Names are matched without
    regard to case. A missing ``X-Krova-Signature`` is ``malformed_header``. Only
    ``X-Krova-Signature`` is read: the unsigned ``X-Krova-Event`` and ``X-Krova-Delivery`` headers
    are ignored, so on a pass parse the verified raw body and use its signed fields (``event`` and
    ``id`` for Cloud webhooks, ``processId`` with process hooks), and deduplicate on the signed id.
    """
    lowered = {str(name).lower(): value for name, value in headers.items()}
    get = lowered.get

    return verify_webhook(
        payload=payload,
        signature=get(SIGNATURE_HEADER) or "",
        secret=secret,
        tolerance_seconds=tolerance_seconds,
        now=now,
    )
