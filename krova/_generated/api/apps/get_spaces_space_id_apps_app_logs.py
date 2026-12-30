from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_apps_app_logs_response_200 import (
    GetSpacesSpaceIdAppsAppLogsResponse200,
)
from ...models.get_spaces_space_id_apps_app_logs_response_400 import (
    GetSpacesSpaceIdAppsAppLogsResponse400,
)
from ...models.get_spaces_space_id_apps_app_logs_response_401 import (
    GetSpacesSpaceIdAppsAppLogsResponse401,
)
from ...models.get_spaces_space_id_apps_app_logs_response_403 import (
    GetSpacesSpaceIdAppsAppLogsResponse403,
)
from ...models.get_spaces_space_id_apps_app_logs_response_404 import (
    GetSpacesSpaceIdAppsAppLogsResponse404,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    *,
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
    before_line: int | Unset = UNSET,
    max_chars: int | Unset = 100000,
    since: str | Unset = UNSET,
    until: str | Unset = UNSET,
    service: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["tail"] = tail

    params["afterLine"] = after_line

    params["beforeLine"] = before_line

    params["maxChars"] = max_chars

    params["since"] = since

    params["until"] = until

    params["service"] = service

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/apps/{app}/logs".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdAppsAppLogsResponse200
    | GetSpacesSpaceIdAppsAppLogsResponse400
    | GetSpacesSpaceIdAppsAppLogsResponse401
    | GetSpacesSpaceIdAppsAppLogsResponse403
    | GetSpacesSpaceIdAppsAppLogsResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdAppsAppLogsResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdAppsAppLogsResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdAppsAppLogsResponse401.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdAppsAppLogsResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdAppsAppLogsResponse404.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdAppsAppLogsResponse200
    | GetSpacesSpaceIdAppsAppLogsResponse400
    | GetSpacesSpaceIdAppsAppLogsResponse401
    | GetSpacesSpaceIdAppsAppLogsResponse403
    | GetSpacesSpaceIdAppsAppLogsResponse404
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
    before_line: int | Unset = UNSET,
    max_chars: int | Unset = 100000,
    since: str | Unset = UNSET,
    until: str | Unset = UNSET,
    service: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdAppsAppLogsResponse200
    | GetSpacesSpaceIdAppsAppLogsResponse400
    | GetSpacesSpaceIdAppsAppLogsResponse401
    | GetSpacesSpaceIdAppsAppLogsResponse403
    | GetSpacesSpaceIdAppsAppLogsResponse404
]:
    """Runtime log page (structured lines with timestamps and streams; poll, no stream; 100k character
    cap).

     Runtime log page (structured lines with timestamps and streams; poll, no stream; 100k character
    cap). Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        tail (int | Unset):  Default: 200.
        after_line (int | Unset):  Default: 0.
        before_line (int | Unset):
        max_chars (int | Unset):  Default: 100000.
        since (str | Unset):
        until (str | Unset):
        service (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppLogsResponse200 | GetSpacesSpaceIdAppsAppLogsResponse400 | GetSpacesSpaceIdAppsAppLogsResponse401 | GetSpacesSpaceIdAppsAppLogsResponse403 | GetSpacesSpaceIdAppsAppLogsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        tail=tail,
        after_line=after_line,
        before_line=before_line,
        max_chars=max_chars,
        since=since,
        until=until,
        service=service,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
    before_line: int | Unset = UNSET,
    max_chars: int | Unset = 100000,
    since: str | Unset = UNSET,
    until: str | Unset = UNSET,
    service: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdAppsAppLogsResponse200
    | GetSpacesSpaceIdAppsAppLogsResponse400
    | GetSpacesSpaceIdAppsAppLogsResponse401
    | GetSpacesSpaceIdAppsAppLogsResponse403
    | GetSpacesSpaceIdAppsAppLogsResponse404
    | None
):
    """Runtime log page (structured lines with timestamps and streams; poll, no stream; 100k character
    cap).

     Runtime log page (structured lines with timestamps and streams; poll, no stream; 100k character
    cap). Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        tail (int | Unset):  Default: 200.
        after_line (int | Unset):  Default: 0.
        before_line (int | Unset):
        max_chars (int | Unset):  Default: 100000.
        since (str | Unset):
        until (str | Unset):
        service (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppLogsResponse200 | GetSpacesSpaceIdAppsAppLogsResponse400 | GetSpacesSpaceIdAppsAppLogsResponse401 | GetSpacesSpaceIdAppsAppLogsResponse403 | GetSpacesSpaceIdAppsAppLogsResponse404
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        client=client,
        tail=tail,
        after_line=after_line,
        before_line=before_line,
        max_chars=max_chars,
        since=since,
        until=until,
        service=service,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
    before_line: int | Unset = UNSET,
    max_chars: int | Unset = 100000,
    since: str | Unset = UNSET,
    until: str | Unset = UNSET,
    service: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdAppsAppLogsResponse200
    | GetSpacesSpaceIdAppsAppLogsResponse400
    | GetSpacesSpaceIdAppsAppLogsResponse401
    | GetSpacesSpaceIdAppsAppLogsResponse403
    | GetSpacesSpaceIdAppsAppLogsResponse404
]:
    """Runtime log page (structured lines with timestamps and streams; poll, no stream; 100k character
    cap).

     Runtime log page (structured lines with timestamps and streams; poll, no stream; 100k character
    cap). Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        tail (int | Unset):  Default: 200.
        after_line (int | Unset):  Default: 0.
        before_line (int | Unset):
        max_chars (int | Unset):  Default: 100000.
        since (str | Unset):
        until (str | Unset):
        service (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppLogsResponse200 | GetSpacesSpaceIdAppsAppLogsResponse400 | GetSpacesSpaceIdAppsAppLogsResponse401 | GetSpacesSpaceIdAppsAppLogsResponse403 | GetSpacesSpaceIdAppsAppLogsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        tail=tail,
        after_line=after_line,
        before_line=before_line,
        max_chars=max_chars,
        since=since,
        until=until,
        service=service,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
    before_line: int | Unset = UNSET,
    max_chars: int | Unset = 100000,
    since: str | Unset = UNSET,
    until: str | Unset = UNSET,
    service: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdAppsAppLogsResponse200
    | GetSpacesSpaceIdAppsAppLogsResponse400
    | GetSpacesSpaceIdAppsAppLogsResponse401
    | GetSpacesSpaceIdAppsAppLogsResponse403
    | GetSpacesSpaceIdAppsAppLogsResponse404
    | None
):
    """Runtime log page (structured lines with timestamps and streams; poll, no stream; 100k character
    cap).

     Runtime log page (structured lines with timestamps and streams; poll, no stream; 100k character
    cap). Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        tail (int | Unset):  Default: 200.
        after_line (int | Unset):  Default: 0.
        before_line (int | Unset):
        max_chars (int | Unset):  Default: 100000.
        since (str | Unset):
        until (str | Unset):
        service (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppLogsResponse200 | GetSpacesSpaceIdAppsAppLogsResponse400 | GetSpacesSpaceIdAppsAppLogsResponse401 | GetSpacesSpaceIdAppsAppLogsResponse403 | GetSpacesSpaceIdAppsAppLogsResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            tail=tail,
            after_line=after_line,
            before_line=before_line,
            max_chars=max_chars,
            since=since,
            until=until,
            service=service,
        )
    ).parsed
