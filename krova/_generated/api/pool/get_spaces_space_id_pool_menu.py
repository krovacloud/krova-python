from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.get_spaces_space_id_pool_menu_response_200 import (
    GetSpacesSpaceIdPoolMenuResponse200,
)
from ...models.get_spaces_space_id_pool_menu_response_403 import (
    GetSpacesSpaceIdPoolMenuResponse403,
)
from ...models.get_spaces_space_id_pool_menu_response_404 import (
    GetSpacesSpaceIdPoolMenuResponse404,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/pool/menu".format(
            space_id=quote(str(space_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    Error
    | GetSpacesSpaceIdPoolMenuResponse200
    | GetSpacesSpaceIdPoolMenuResponse403
    | GetSpacesSpaceIdPoolMenuResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdPoolMenuResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 401:
        response_401 = Error.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdPoolMenuResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdPoolMenuResponse404.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    Error
    | GetSpacesSpaceIdPoolMenuResponse200
    | GetSpacesSpaceIdPoolMenuResponse403
    | GetSpacesSpaceIdPoolMenuResponse404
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
) -> Response[
    Error
    | GetSpacesSpaceIdPoolMenuResponse200
    | GetSpacesSpaceIdPoolMenuResponse403
    | GetSpacesSpaceIdPoolMenuResponse404
]:
    """List the fixed Sandbox Pool sizes

     The fixed sizes offered as a shortcut, each with its monthly price in US dollars and the largest
    Sandbox Cube it allows, and the bounds a custom size must stay within. Billing is still per
    resource: a custom size within the bounds costs the same per resource. Needs `billing.view`.

    Args:
        space_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GetSpacesSpaceIdPoolMenuResponse200 | GetSpacesSpaceIdPoolMenuResponse403 | GetSpacesSpaceIdPoolMenuResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    Error
    | GetSpacesSpaceIdPoolMenuResponse200
    | GetSpacesSpaceIdPoolMenuResponse403
    | GetSpacesSpaceIdPoolMenuResponse404
    | None
):
    """List the fixed Sandbox Pool sizes

     The fixed sizes offered as a shortcut, each with its monthly price in US dollars and the largest
    Sandbox Cube it allows, and the bounds a custom size must stay within. Billing is still per
    resource: a custom size within the bounds costs the same per resource. Needs `billing.view`.

    Args:
        space_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GetSpacesSpaceIdPoolMenuResponse200 | GetSpacesSpaceIdPoolMenuResponse403 | GetSpacesSpaceIdPoolMenuResponse404
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    Error
    | GetSpacesSpaceIdPoolMenuResponse200
    | GetSpacesSpaceIdPoolMenuResponse403
    | GetSpacesSpaceIdPoolMenuResponse404
]:
    """List the fixed Sandbox Pool sizes

     The fixed sizes offered as a shortcut, each with its monthly price in US dollars and the largest
    Sandbox Cube it allows, and the bounds a custom size must stay within. Billing is still per
    resource: a custom size within the bounds costs the same per resource. Needs `billing.view`.

    Args:
        space_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GetSpacesSpaceIdPoolMenuResponse200 | GetSpacesSpaceIdPoolMenuResponse403 | GetSpacesSpaceIdPoolMenuResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    Error
    | GetSpacesSpaceIdPoolMenuResponse200
    | GetSpacesSpaceIdPoolMenuResponse403
    | GetSpacesSpaceIdPoolMenuResponse404
    | None
):
    """List the fixed Sandbox Pool sizes

     The fixed sizes offered as a shortcut, each with its monthly price in US dollars and the largest
    Sandbox Cube it allows, and the bounds a custom size must stay within. Billing is still per
    resource: a custom size within the bounds costs the same per resource. Needs `billing.view`.

    Args:
        space_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GetSpacesSpaceIdPoolMenuResponse200 | GetSpacesSpaceIdPoolMenuResponse403 | GetSpacesSpaceIdPoolMenuResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
        )
    ).parsed
