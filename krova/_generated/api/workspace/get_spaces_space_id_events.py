from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_events_response_200 import (
    GetSpacesSpaceIdEventsResponse200,
)
from ...models.get_spaces_space_id_events_response_400 import (
    GetSpacesSpaceIdEventsResponse400,
)
from ...models.get_spaces_space_id_events_response_401 import (
    GetSpacesSpaceIdEventsResponse401,
)
from ...models.get_spaces_space_id_events_response_403 import (
    GetSpacesSpaceIdEventsResponse403,
)
from ...models.get_spaces_space_id_events_response_404 import (
    GetSpacesSpaceIdEventsResponse404,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    *,
    app_id: str | Unset = UNSET,
    limit: int | Unset = 20,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["appId"] = app_id

    params["limit"] = limit

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/events".format(
            space_id=quote(str(space_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdEventsResponse200
    | GetSpacesSpaceIdEventsResponse400
    | GetSpacesSpaceIdEventsResponse401
    | GetSpacesSpaceIdEventsResponse403
    | GetSpacesSpaceIdEventsResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdEventsResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdEventsResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdEventsResponse401.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdEventsResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdEventsResponse404.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdEventsResponse200
    | GetSpacesSpaceIdEventsResponse400
    | GetSpacesSpaceIdEventsResponse401
    | GetSpacesSpaceIdEventsResponse403
    | GetSpacesSpaceIdEventsResponse404
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    app_id: str | Unset = UNSET,
    limit: int | Unset = 20,
) -> Response[
    GetSpacesSpaceIdEventsResponse200
    | GetSpacesSpaceIdEventsResponse400
    | GetSpacesSpaceIdEventsResponse401
    | GetSpacesSpaceIdEventsResponse403
    | GetSpacesSpaceIdEventsResponse404
]:
    """Recent customer-visible event names and targets (no actor emails or IPs).

     Recent customer-visible event names and targets (no actor emails or IPs). Requires the `Workspace`
    permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app_id (str | Unset):
        limit (int | Unset):  Default: 20.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdEventsResponse200 | GetSpacesSpaceIdEventsResponse400 | GetSpacesSpaceIdEventsResponse401 | GetSpacesSpaceIdEventsResponse403 | GetSpacesSpaceIdEventsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app_id=app_id,
        limit=limit,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    app_id: str | Unset = UNSET,
    limit: int | Unset = 20,
) -> (
    GetSpacesSpaceIdEventsResponse200
    | GetSpacesSpaceIdEventsResponse400
    | GetSpacesSpaceIdEventsResponse401
    | GetSpacesSpaceIdEventsResponse403
    | GetSpacesSpaceIdEventsResponse404
    | None
):
    """Recent customer-visible event names and targets (no actor emails or IPs).

     Recent customer-visible event names and targets (no actor emails or IPs). Requires the `Workspace`
    permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app_id (str | Unset):
        limit (int | Unset):  Default: 20.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdEventsResponse200 | GetSpacesSpaceIdEventsResponse400 | GetSpacesSpaceIdEventsResponse401 | GetSpacesSpaceIdEventsResponse403 | GetSpacesSpaceIdEventsResponse404
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
        app_id=app_id,
        limit=limit,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    app_id: str | Unset = UNSET,
    limit: int | Unset = 20,
) -> Response[
    GetSpacesSpaceIdEventsResponse200
    | GetSpacesSpaceIdEventsResponse400
    | GetSpacesSpaceIdEventsResponse401
    | GetSpacesSpaceIdEventsResponse403
    | GetSpacesSpaceIdEventsResponse404
]:
    """Recent customer-visible event names and targets (no actor emails or IPs).

     Recent customer-visible event names and targets (no actor emails or IPs). Requires the `Workspace`
    permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app_id (str | Unset):
        limit (int | Unset):  Default: 20.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdEventsResponse200 | GetSpacesSpaceIdEventsResponse400 | GetSpacesSpaceIdEventsResponse401 | GetSpacesSpaceIdEventsResponse403 | GetSpacesSpaceIdEventsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app_id=app_id,
        limit=limit,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    app_id: str | Unset = UNSET,
    limit: int | Unset = 20,
) -> (
    GetSpacesSpaceIdEventsResponse200
    | GetSpacesSpaceIdEventsResponse400
    | GetSpacesSpaceIdEventsResponse401
    | GetSpacesSpaceIdEventsResponse403
    | GetSpacesSpaceIdEventsResponse404
    | None
):
    """Recent customer-visible event names and targets (no actor emails or IPs).

     Recent customer-visible event names and targets (no actor emails or IPs). Requires the `Workspace`
    permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app_id (str | Unset):
        limit (int | Unset):  Default: 20.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdEventsResponse200 | GetSpacesSpaceIdEventsResponse400 | GetSpacesSpaceIdEventsResponse401 | GetSpacesSpaceIdEventsResponse403 | GetSpacesSpaceIdEventsResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            app_id=app_id,
            limit=limit,
        )
    ).parsed
