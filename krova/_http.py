"""The one place the SDK touches the generated client."""

from __future__ import annotations

import datetime
import email.utils
import json
import math
import re
import time
from typing import Any, Literal, Protocol
from urllib.parse import unquote, urlsplit

import httpx

from ._generated.client import AuthenticatedClient
from ._generated.types import UNSET
from .errors import error_from_response

API_PATH = "/api/v1"

# The same numbers as retryMiddleware in the Node SDK (packages/sdk/src/client.ts).
RETRYABLE_STATUSES = frozenset({429, 503})
# The calls that create a Cube or move money: create, set the Sandbox Pool, promote, convert,
# migrate and resize (MONEY_PATH in the Node SDK).
_MONEY_PATH = re.compile(
    r"/spaces/[^/]+/(?:cubes|pool)/?$"
    r"|/spaces/[^/]+/cubes/[^/]+/(?:promote|convert|migrate|resize)/?$"
)
DEFAULT_MAX_RETRIES = 2
BASE_BACKOFF_SECONDS = 0.5
MAX_BACKOFF_SECONDS = 10.0


def may_retry(request: httpx.Request, status: int) -> bool:
    """Whether to send ``request`` again after ``status``, by the Node SDK's ``mayRetry`` rule.

    A 429 is answered before anything runs, so it is always safe. A 503 is not proof that nothing
    was done, so a call that creates a Cube or moves money is repeated only when the server can
    recognize the repeat: an ``Idempotency-Key``, or the ``requestId`` of a pool change.
    """
    if status not in RETRYABLE_STATUSES:
        return False
    if status == 429 or request.method in ("GET", "HEAD"):
        return True
    if not _MONEY_PATH.search(request.url.path):
        return True
    if request.headers.get("idempotency-key", "").strip():
        return True
    if request.method != "PUT":
        return False
    try:
        request_id = json.loads(request.content).get("requestId")
    except (ValueError, AttributeError):
        return False
    return isinstance(request_id, str) and request_id != ""


def parse_retry_after(value: str | None) -> float | None:
    """The seconds a ``Retry-After`` header asks for: whole seconds or an HTTP date (RFC 9110).

    ``None`` when the header is missing or unreadable, so the caller backs off on its own. A date
    in the past is 0.
    """
    if not value or not value.strip():
        return None
    text = value.strip()
    if "_" not in text:
        try:
            seconds = float(text)
        except ValueError:
            pass
        else:
            return max(0.0, seconds) if math.isfinite(seconds) else None
    try:
        when = email.utils.parsedate_to_datetime(text)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=datetime.UTC)
    return max(0.0, when.timestamp() - time.time())


class Operation(Protocol):
    """A generated ``krova._generated.api.*`` module: all we use is its request builder."""

    def _get_kwargs(self, *args: Any, **kwargs: Any) -> dict[str, Any]: ...


def api_url(base_url: str) -> str:
    """Add ``/api/v1`` to a site origin; a URL that already ends in it passes through."""
    base = base_url.rstrip("/")
    return base if base.endswith(API_PATH) else base + API_PATH


def camel(name: str) -> str:
    """``max_request_body_mb`` becomes ``maxRequestBodyMb``, the name the API uses."""
    head, *rest = name.split("_")
    return head + "".join(part.capitalize() for part in rest)


def complete_page(items: object) -> dict[str, int]:
    """Pagination for a complete list from an API that has not deployed paging yet.

    The older API returned every item and no ``pagination`` field. Reading it as one complete
    page at the API's maximum size keeps ``list`` from asking for a page the old API cannot
    serve, and gives ``list_page`` the whole list with page 1 and one total page.
    """
    total = len(items) if isinstance(items, (list, tuple)) else 0
    return {"page": 1, "limit": 100, "total": total, "totalPages": 1}


def body_dict(**fields: Any) -> dict[str, Any]:
    """The request body for the fields that were given, under their API names.

    A field left as ``UNSET`` is dropped; ``None`` stays, because for the nullable fields it is
    the API's way to clear a setting.
    """
    return {camel(name): value for name, value in fields.items() if value is not UNSET}


class JsonBody:
    """A request body that is already a JSON-ready dict.

    The generated request builders only call ``to_dict()`` on a body. Domains and imports use this
    because they take many optional settings, nested mappings and ``None`` (which clears a
    setting), and ``body_dict`` already drops the ones left unset.
    """

    def __init__(self, data: dict[str, Any]) -> None:
        self._data = data

    def to_dict(self) -> dict[str, Any]:
        return dict(self._data)


class Transport:
    """Sends the requests the generated modules describe and turns failures into ``KrovaError``.

    The generated ``sync_detailed`` helpers parse the response before we can see it, and break on
    error bodies the spec does not describe. So we use only the generated request builders and
    models, and own the status check ourselves.
    """

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        timeout: float,
        transport: httpx.BaseTransport | None = None,
        max_retries: int = DEFAULT_MAX_RETRIES,
        auth_scheme: Literal["x-api-key", "bearer"] = "x-api-key",
    ) -> None:
        if auth_scheme not in ("x-api-key", "bearer"):
            raise ValueError('auth_scheme must be "x-api-key" or "bearer"')
        self._max_retries = max(0, max_retries)
        httpx_args: dict[str, Any] = {}
        if transport is not None:
            httpx_args["transport"] = transport
        self._client = AuthenticatedClient(
            base_url=api_url(base_url),
            token=api_key,
            prefix="Bearer" if auth_scheme == "bearer" else "",
            auth_header_name="Authorization" if auth_scheme == "bearer" else "X-API-KEY",
            timeout=httpx.Timeout(timeout),
            httpx_args=httpx_args,
        )

    def call(self, operation: Operation, *args: Any, **kwargs: Any) -> httpx.Response:
        request = operation._get_kwargs(*args, **kwargs)
        response = self._send(request)
        if not response.is_success:
            raise error_from_response(response)
        return response

    def request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        """Send any request to the API with the key, the base URL and the retries, and return the
        response whatever its status. ``path`` is relative to ``/api/v1`` and starts with ``/``:
        an absolute URL or one that starts with ``//`` is refused, so the key cannot be sent to
        another host, and so is a path with a ``.`` or ``..`` segment (also written ``%2e``),
        which would leave ``/api/v1``."""
        if not method.strip():
            raise ValueError("method must not be empty")
        parts = urlsplit(path)
        if (
            not path.startswith("/")
            or path.startswith("//")
            or parts.scheme
            or parts.netloc
            or any(ord(char) < 32 or ord(char) == 127 for char in path)
            or any(unquote(segment) in (".", "..") for segment in parts.path.split("/"))
        ):
            raise ValueError(
                "path must be relative to the API, start with a single / and have no . or .. "
                f"segment, like /spaces/<id>/cubes; got {path[:60]!r}"
            )
        return self._send({"method": method.upper(), "url": path, **kwargs})

    def _send(self, request: dict[str, Any]) -> httpx.Response:
        """Send the request, and send it again after a 429 or 503 when ``may_retry`` allows it.

        A request sent again is the same request, with the same body and ``Idempotency-Key``.
        Network errors are not retried.
        """
        client = self._client.get_httpx_client()
        response = client.request(**request)
        for attempt in range(1, self._max_retries + 1):
            if not may_retry(response.request, response.status_code):
                break
            backoff = min(BASE_BACKOFF_SECONDS * 2 ** (attempt - 1), MAX_BACKOFF_SECONDS)
            retry_after = parse_retry_after(response.headers.get("retry-after"))
            # The cap also holds for a server-sent Retry-After, so a bad server cannot park us.
            time.sleep(min(backoff if retry_after is None else retry_after, MAX_BACKOFF_SECONDS))
            response = client.request(**request)
        return response

    def close(self) -> None:
        self._client.get_httpx_client().close()
