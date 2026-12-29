from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_projects_response_200 import (
    GetSpacesSpaceIdProjectsResponse200,
)
from ...models.get_spaces_space_id_projects_response_400 import (
    GetSpacesSpaceIdProjectsResponse400,
)
from ...models.get_spaces_space_id_projects_response_401 import (
    GetSpacesSpaceIdProjectsResponse401,
)
from ...models.get_spaces_space_id_projects_response_403 import (
    GetSpacesSpaceIdProjectsResponse403,
)
from ...models.get_spaces_space_id_projects_response_404 import (
    GetSpacesSpaceIdProjectsResponse404,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    *,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
    q: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["limit"] = limit

    params["cursor"] = cursor

    params["q"] = q

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/projects".format(
            space_id=quote(str(space_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdProjectsResponse200
    | GetSpacesSpaceIdProjectsResponse400
    | GetSpacesSpaceIdProjectsResponse401
    | GetSpacesSpaceIdProjectsResponse403
    | GetSpacesSpaceIdProjectsResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdProjectsResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdProjectsResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdProjectsResponse401.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdProjectsResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdProjectsResponse404.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdProjectsResponse200
    | GetSpacesSpaceIdProjectsResponse400
    | GetSpacesSpaceIdProjectsResponse401
    | GetSpacesSpaceIdProjectsResponse403
    | GetSpacesSpaceIdProjectsResponse404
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
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
    q: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdProjectsResponse200
    | GetSpacesSpaceIdProjectsResponse400
    | GetSpacesSpaceIdProjectsResponse401
    | GetSpacesSpaceIdProjectsResponse403
    | GetSpacesSpaceIdProjectsResponse404
]:
    """List projects with counts.

     List projects with counts. Requires the `cube` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):
        q (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdProjectsResponse200 | GetSpacesSpaceIdProjectsResponse400 | GetSpacesSpaceIdProjectsResponse401 | GetSpacesSpaceIdProjectsResponse403 | GetSpacesSpaceIdProjectsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        limit=limit,
        cursor=cursor,
        q=q,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
    q: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdProjectsResponse200
    | GetSpacesSpaceIdProjectsResponse400
    | GetSpacesSpaceIdProjectsResponse401
    | GetSpacesSpaceIdProjectsResponse403
    | GetSpacesSpaceIdProjectsResponse404
    | None
):
    """List projects with counts.

     List projects with counts. Requires the `cube` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):
        q (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdProjectsResponse200 | GetSpacesSpaceIdProjectsResponse400 | GetSpacesSpaceIdProjectsResponse401 | GetSpacesSpaceIdProjectsResponse403 | GetSpacesSpaceIdProjectsResponse404
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
        limit=limit,
        cursor=cursor,
        q=q,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
    q: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdProjectsResponse200
    | GetSpacesSpaceIdProjectsResponse400
    | GetSpacesSpaceIdProjectsResponse401
    | GetSpacesSpaceIdProjectsResponse403
    | GetSpacesSpaceIdProjectsResponse404
]:
    """List projects with counts.

     List projects with counts. Requires the `cube` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):
        q (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdProjectsResponse200 | GetSpacesSpaceIdProjectsResponse400 | GetSpacesSpaceIdProjectsResponse401 | GetSpacesSpaceIdProjectsResponse403 | GetSpacesSpaceIdProjectsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        limit=limit,
        cursor=cursor,
        q=q,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
    q: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdProjectsResponse200
    | GetSpacesSpaceIdProjectsResponse400
    | GetSpacesSpaceIdProjectsResponse401
    | GetSpacesSpaceIdProjectsResponse403
    | GetSpacesSpaceIdProjectsResponse404
    | None
):
    """List projects with counts.

     List projects with counts. Requires the `cube` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):
        q (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdProjectsResponse200 | GetSpacesSpaceIdProjectsResponse400 | GetSpacesSpaceIdProjectsResponse401 | GetSpacesSpaceIdProjectsResponse403 | GetSpacesSpaceIdProjectsResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            limit=limit,
            cursor=cursor,
            q=q,
        )
    ).parsed
