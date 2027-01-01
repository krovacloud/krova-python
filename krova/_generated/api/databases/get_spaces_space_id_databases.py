from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_databases_response_200 import (
    GetSpacesSpaceIdDatabasesResponse200,
)
from ...models.get_spaces_space_id_databases_response_400 import (
    GetSpacesSpaceIdDatabasesResponse400,
)
from ...models.get_spaces_space_id_databases_response_401 import (
    GetSpacesSpaceIdDatabasesResponse401,
)
from ...models.get_spaces_space_id_databases_response_403 import (
    GetSpacesSpaceIdDatabasesResponse403,
)
from ...models.get_spaces_space_id_databases_response_404 import (
    GetSpacesSpaceIdDatabasesResponse404,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    *,
    project_id: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["projectId"] = project_id

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/databases".format(
            space_id=quote(str(space_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdDatabasesResponse200
    | GetSpacesSpaceIdDatabasesResponse400
    | GetSpacesSpaceIdDatabasesResponse401
    | GetSpacesSpaceIdDatabasesResponse403
    | GetSpacesSpaceIdDatabasesResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdDatabasesResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdDatabasesResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdDatabasesResponse401.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdDatabasesResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdDatabasesResponse404.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdDatabasesResponse200
    | GetSpacesSpaceIdDatabasesResponse400
    | GetSpacesSpaceIdDatabasesResponse401
    | GetSpacesSpaceIdDatabasesResponse403
    | GetSpacesSpaceIdDatabasesResponse404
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
    project_id: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdDatabasesResponse200
    | GetSpacesSpaceIdDatabasesResponse400
    | GetSpacesSpaceIdDatabasesResponse401
    | GetSpacesSpaceIdDatabasesResponse403
    | GetSpacesSpaceIdDatabasesResponse404
]:
    """Database apps in the Space (engine, status, host/port, database name, external flag, linked apps; no
    credentials or allowlist).

     Database apps in the Space (engine, status, host/port, database name, external flag, linked apps; no
    credentials or allowlist). Requires the `Databases` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdDatabasesResponse200 | GetSpacesSpaceIdDatabasesResponse400 | GetSpacesSpaceIdDatabasesResponse401 | GetSpacesSpaceIdDatabasesResponse403 | GetSpacesSpaceIdDatabasesResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        project_id=project_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    project_id: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdDatabasesResponse200
    | GetSpacesSpaceIdDatabasesResponse400
    | GetSpacesSpaceIdDatabasesResponse401
    | GetSpacesSpaceIdDatabasesResponse403
    | GetSpacesSpaceIdDatabasesResponse404
    | None
):
    """Database apps in the Space (engine, status, host/port, database name, external flag, linked apps; no
    credentials or allowlist).

     Database apps in the Space (engine, status, host/port, database name, external flag, linked apps; no
    credentials or allowlist). Requires the `Databases` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdDatabasesResponse200 | GetSpacesSpaceIdDatabasesResponse400 | GetSpacesSpaceIdDatabasesResponse401 | GetSpacesSpaceIdDatabasesResponse403 | GetSpacesSpaceIdDatabasesResponse404
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
        project_id=project_id,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    project_id: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdDatabasesResponse200
    | GetSpacesSpaceIdDatabasesResponse400
    | GetSpacesSpaceIdDatabasesResponse401
    | GetSpacesSpaceIdDatabasesResponse403
    | GetSpacesSpaceIdDatabasesResponse404
]:
    """Database apps in the Space (engine, status, host/port, database name, external flag, linked apps; no
    credentials or allowlist).

     Database apps in the Space (engine, status, host/port, database name, external flag, linked apps; no
    credentials or allowlist). Requires the `Databases` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdDatabasesResponse200 | GetSpacesSpaceIdDatabasesResponse400 | GetSpacesSpaceIdDatabasesResponse401 | GetSpacesSpaceIdDatabasesResponse403 | GetSpacesSpaceIdDatabasesResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        project_id=project_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    project_id: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdDatabasesResponse200
    | GetSpacesSpaceIdDatabasesResponse400
    | GetSpacesSpaceIdDatabasesResponse401
    | GetSpacesSpaceIdDatabasesResponse403
    | GetSpacesSpaceIdDatabasesResponse404
    | None
):
    """Database apps in the Space (engine, status, host/port, database name, external flag, linked apps; no
    credentials or allowlist).

     Database apps in the Space (engine, status, host/port, database name, external flag, linked apps; no
    credentials or allowlist). Requires the `Databases` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdDatabasesResponse200 | GetSpacesSpaceIdDatabasesResponse400 | GetSpacesSpaceIdDatabasesResponse401 | GetSpacesSpaceIdDatabasesResponse403 | GetSpacesSpaceIdDatabasesResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            project_id=project_id,
        )
    ).parsed
