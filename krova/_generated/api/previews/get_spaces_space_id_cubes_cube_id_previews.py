from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.get_spaces_space_id_cubes_cube_id_previews_response_200 import (
    GetSpacesSpaceIdCubesCubeIdPreviewsResponse200,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    cube_id: str,
    *,
    page: int | Unset = 1,
    limit: int | Unset = 10,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["page"] = page

    params["limit"] = limit

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/cubes/{cube_id}/previews".format(
            space_id=quote(str(space_id), safe=""),
            cube_id=quote(str(cube_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Error | GetSpacesSpaceIdCubesCubeIdPreviewsResponse200 | None:
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdCubesCubeIdPreviewsResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Error | GetSpacesSpaceIdCubesCubeIdPreviewsResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    page: int | Unset = 1,
    limit: int | Unset = 10,
) -> Response[Error | GetSpacesSpaceIdCubesCubeIdPreviewsResponse200]:
    """List a Cube's preview links

     Newest first, paginated (`page`/`limit`, default 10, max 100). A read shows each preview's hostname
    and state; it cannot show the link, because only the SHA-256 of the token is stored.

    Args:
        space_id (str):
        cube_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GetSpacesSpaceIdCubesCubeIdPreviewsResponse200]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        cube_id=cube_id,
        page=page,
        limit=limit,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    page: int | Unset = 1,
    limit: int | Unset = 10,
) -> Error | GetSpacesSpaceIdCubesCubeIdPreviewsResponse200 | None:
    """List a Cube's preview links

     Newest first, paginated (`page`/`limit`, default 10, max 100). A read shows each preview's hostname
    and state; it cannot show the link, because only the SHA-256 of the token is stored.

    Args:
        space_id (str):
        cube_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GetSpacesSpaceIdCubesCubeIdPreviewsResponse200
    """

    return sync_detailed(
        space_id=space_id,
        cube_id=cube_id,
        client=client,
        page=page,
        limit=limit,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    page: int | Unset = 1,
    limit: int | Unset = 10,
) -> Response[Error | GetSpacesSpaceIdCubesCubeIdPreviewsResponse200]:
    """List a Cube's preview links

     Newest first, paginated (`page`/`limit`, default 10, max 100). A read shows each preview's hostname
    and state; it cannot show the link, because only the SHA-256 of the token is stored.

    Args:
        space_id (str):
        cube_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GetSpacesSpaceIdCubesCubeIdPreviewsResponse200]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        cube_id=cube_id,
        page=page,
        limit=limit,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    page: int | Unset = 1,
    limit: int | Unset = 10,
) -> Error | GetSpacesSpaceIdCubesCubeIdPreviewsResponse200 | None:
    """List a Cube's preview links

     Newest first, paginated (`page`/`limit`, default 10, max 100). A read shows each preview's hostname
    and state; it cannot show the link, because only the SHA-256 of the token is stored.

    Args:
        space_id (str):
        cube_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GetSpacesSpaceIdCubesCubeIdPreviewsResponse200
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            cube_id=cube_id,
            client=client,
            page=page,
            limit=limit,
        )
    ).parsed
