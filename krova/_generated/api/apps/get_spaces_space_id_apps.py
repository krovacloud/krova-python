from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_apps_response_200 import (
    GetSpacesSpaceIdAppsResponse200,
)
from ...models.get_spaces_space_id_apps_response_400 import (
    GetSpacesSpaceIdAppsResponse400,
)
from ...models.get_spaces_space_id_apps_response_401 import (
    GetSpacesSpaceIdAppsResponse401,
)
from ...models.get_spaces_space_id_apps_response_403 import (
    GetSpacesSpaceIdAppsResponse403,
)
from ...models.get_spaces_space_id_apps_response_404 import (
    GetSpacesSpaceIdAppsResponse404,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    *,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
    kind: str | Unset = UNSET,
    status: str | Unset = UNSET,
    project_id: str | Unset = UNSET,
    name: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["limit"] = limit

    params["cursor"] = cursor

    params["kind"] = kind

    params["status"] = status

    params["projectId"] = project_id

    params["name"] = name

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/apps".format(
            space_id=quote(str(space_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdAppsResponse200
    | GetSpacesSpaceIdAppsResponse400
    | GetSpacesSpaceIdAppsResponse401
    | GetSpacesSpaceIdAppsResponse403
    | GetSpacesSpaceIdAppsResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdAppsResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdAppsResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdAppsResponse401.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdAppsResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdAppsResponse404.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdAppsResponse200
    | GetSpacesSpaceIdAppsResponse400
    | GetSpacesSpaceIdAppsResponse401
    | GetSpacesSpaceIdAppsResponse403
    | GetSpacesSpaceIdAppsResponse404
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
    kind: str | Unset = UNSET,
    status: str | Unset = UNSET,
    project_id: str | Unset = UNSET,
    name: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdAppsResponse200
    | GetSpacesSpaceIdAppsResponse400
    | GetSpacesSpaceIdAppsResponse401
    | GetSpacesSpaceIdAppsResponse403
    | GetSpacesSpaceIdAppsResponse404
]:
    """List app summaries (cursor pagination, filters).

     List app summaries (cursor pagination, filters). Requires the `Apps` permissions and an API key
    scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):
        kind (str | Unset):
        status (str | Unset):
        project_id (str | Unset):
        name (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsResponse200 | GetSpacesSpaceIdAppsResponse400 | GetSpacesSpaceIdAppsResponse401 | GetSpacesSpaceIdAppsResponse403 | GetSpacesSpaceIdAppsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        limit=limit,
        cursor=cursor,
        kind=kind,
        status=status,
        project_id=project_id,
        name=name,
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
    kind: str | Unset = UNSET,
    status: str | Unset = UNSET,
    project_id: str | Unset = UNSET,
    name: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdAppsResponse200
    | GetSpacesSpaceIdAppsResponse400
    | GetSpacesSpaceIdAppsResponse401
    | GetSpacesSpaceIdAppsResponse403
    | GetSpacesSpaceIdAppsResponse404
    | None
):
    """List app summaries (cursor pagination, filters).

     List app summaries (cursor pagination, filters). Requires the `Apps` permissions and an API key
    scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):
        kind (str | Unset):
        status (str | Unset):
        project_id (str | Unset):
        name (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsResponse200 | GetSpacesSpaceIdAppsResponse400 | GetSpacesSpaceIdAppsResponse401 | GetSpacesSpaceIdAppsResponse403 | GetSpacesSpaceIdAppsResponse404
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
        limit=limit,
        cursor=cursor,
        kind=kind,
        status=status,
        project_id=project_id,
        name=name,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
    kind: str | Unset = UNSET,
    status: str | Unset = UNSET,
    project_id: str | Unset = UNSET,
    name: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdAppsResponse200
    | GetSpacesSpaceIdAppsResponse400
    | GetSpacesSpaceIdAppsResponse401
    | GetSpacesSpaceIdAppsResponse403
    | GetSpacesSpaceIdAppsResponse404
]:
    """List app summaries (cursor pagination, filters).

     List app summaries (cursor pagination, filters). Requires the `Apps` permissions and an API key
    scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):
        kind (str | Unset):
        status (str | Unset):
        project_id (str | Unset):
        name (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsResponse200 | GetSpacesSpaceIdAppsResponse400 | GetSpacesSpaceIdAppsResponse401 | GetSpacesSpaceIdAppsResponse403 | GetSpacesSpaceIdAppsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        limit=limit,
        cursor=cursor,
        kind=kind,
        status=status,
        project_id=project_id,
        name=name,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
    kind: str | Unset = UNSET,
    status: str | Unset = UNSET,
    project_id: str | Unset = UNSET,
    name: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdAppsResponse200
    | GetSpacesSpaceIdAppsResponse400
    | GetSpacesSpaceIdAppsResponse401
    | GetSpacesSpaceIdAppsResponse403
    | GetSpacesSpaceIdAppsResponse404
    | None
):
    """List app summaries (cursor pagination, filters).

     List app summaries (cursor pagination, filters). Requires the `Apps` permissions and an API key
    scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):
        kind (str | Unset):
        status (str | Unset):
        project_id (str | Unset):
        name (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsResponse200 | GetSpacesSpaceIdAppsResponse400 | GetSpacesSpaceIdAppsResponse401 | GetSpacesSpaceIdAppsResponse403 | GetSpacesSpaceIdAppsResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            limit=limit,
            cursor=cursor,
            kind=kind,
            status=status,
            project_id=project_id,
            name=name,
        )
    ).parsed
