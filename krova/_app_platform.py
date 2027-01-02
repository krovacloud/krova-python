"""Shared plumbing for the app-platform resources.

The app-platform routes answer with cursor pages and hand-written JSON objects rather than the
generated models, so these resources send requests through ``Transport.request`` (which keeps the
auth header, base URL and 429/503 retries) and turn a non-2xx answer into a ``KrovaError`` with
``error_from_response``, as every other call does.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Any, TypeVar
from urllib.parse import quote

from ._generated.types import UNSET
from ._http import Transport, body_dict
from .errors import error_from_response

T = TypeVar("T")

__all__ = [
    "call",
    "clean_params",
    "cursor_page",
    "env_write_body",
    "space_path",
    "walk_cursor",
]


def _segment(value: object) -> str:
    return quote(str(value), safe="")


def space_path(space_id: str, *parts: object) -> str:
    """``/spaces/{spaceId}/...`` with each path segment percent-encoded."""
    path = f"/spaces/{_segment(space_id)}"
    for part in parts:
        path += f"/{_segment(part)}"
    return path


def clean_params(**params: Any) -> dict[str, Any]:
    """Drop ``None`` and ``UNSET`` and render booleans as the API's ``true``/``false``."""
    result: dict[str, Any] = {}
    for name, value in params.items():
        if value is None or value is UNSET:
            continue
        if isinstance(value, bool):
            result[name] = "true" if value else "false"
        else:
            result[name] = value
    return result


def env_write_body(
    *,
    set: Mapping[str, str] | None = None,
    unset: Sequence[str] | None = None,
    secret: bool | None = None,
    secret_flags: Mapping[str, bool] | None = None,
    scope: str | None = None,
    scope_flags: Mapping[str, str] | None = None,
    descriptions: Mapping[str, str | None] | None = None,
) -> dict[str, Any]:
    """The merge-only env write body for the app and workspace-shared env routes."""
    return body_dict(
        set=UNSET if set is None else dict(set),
        unset=UNSET if unset is None else list(unset),
        secret=UNSET if secret is None else secret,
        secret_flags=UNSET if secret_flags is None else dict(secret_flags),
        scope=UNSET if scope is None else scope,
        scope_flags=UNSET if scope_flags is None else dict(scope_flags),
        descriptions=UNSET if descriptions is None else dict(descriptions),
    )


def call(
    transport: Transport,
    method: str,
    path: str,
    *,
    params: Mapping[str, Any] | None = None,
    body: Mapping[str, Any] | None = None,
    idempotency_key: str | None = None,
) -> Any:
    """Send one app-platform request and return its decoded JSON body.

    A non-2xx response raises through ``error_from_response``, so a refusal keeps the status,
    machine ``code``, ``X-Request-Id`` and parsed body the rest of the SDK gives.
    """
    kwargs: dict[str, Any] = {}
    if params:
        query = {
            key: value for key, value in params.items() if value is not None and value is not UNSET
        }
        if query:
            kwargs["params"] = query
    if body is not None:
        kwargs["json"] = dict(body)
    if idempotency_key is not None:
        kwargs["headers"] = {"Idempotency-Key": idempotency_key}
    response = transport.request(method, path, **kwargs)
    if not response.is_success:
        raise error_from_response(response)
    if not response.content:
        return {}
    try:
        data = response.json()
    except ValueError:
        return {}
    return data if data is not None else {}


def cursor_page(
    data: Any,
    parse: Callable[[Mapping[str, Any]], Any],
    page_cls: Any,
) -> Any:
    """Build a cursor page from ``{"items": [...], "nextCursor": ...}``."""
    if not isinstance(data, Mapping):
        data = {}
    raw_items = data.get("items")
    items = (
        [parse(entry) for entry in raw_items if isinstance(entry, Mapping)]
        if isinstance(raw_items, list)
        else []
    )
    next_cursor = data.get("nextCursor")
    return page_cls(
        items=items,
        next_cursor=next_cursor if isinstance(next_cursor, str) else None,
    )


def walk_cursor(
    fetch_page: Callable[[str | None, int], Any],
    *,
    limit: int,
) -> list[Any]:
    """Read every cursor page, passing each ``nextCursor`` until the server returns ``None``.

    Items are de-duplicated by ``id`` so one that shifts down a page during the walk is returned
    once. A repeated cursor stops the walk instead of looping forever.
    """
    items: list[Any] = []
    seen_ids: set[Any] = set()
    seen_cursors: set[str] = set()
    cursor: str | None = None
    while True:
        page = fetch_page(cursor, limit)
        for item in page.items:
            ident = getattr(item, "id", None)
            if ident is not None:
                if ident in seen_ids:
                    continue
                seen_ids.add(ident)
            items.append(item)
        next_cursor = page.next_cursor
        if not next_cursor or next_cursor in seen_cursors:
            return items
        seen_cursors.add(next_cursor)
        cursor = next_cursor
