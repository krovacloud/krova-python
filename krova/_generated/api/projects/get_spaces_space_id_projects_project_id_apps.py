from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_projects_project_id_apps_response_200 import (
    GetSpacesSpaceIdProjectsProjectIdAppsResponse200,
)
from ...models.get_spaces_space_id_projects_project_id_apps_response_400 import (
    GetSpacesSpaceIdProjectsProjectIdAppsResponse400,
)
from ...models.get_spaces_space_id_projects_project_id_apps_response_401 import (
    GetSpacesSpaceIdProjectsProjectIdAppsResponse401,
)
from ...models.get_spaces_space_id_projects_project_id_apps_response_403 import (
    GetSpacesSpaceIdProjectsProjectIdAppsResponse403,
)
from ...models.get_spaces_space_id_projects_project_id_apps_response_404 import (
    GetSpacesSpaceIdProjectsProjectIdAppsResponse404,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    project_id: str,
    *,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
    kind: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["limit"] = limit

    params["cursor"] = cursor

    params["kind"] = kind

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/projects/{project_id}/apps".format(
            space_id=quote(str(space_id), safe=""),
            project_id=quote(str(project_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdProjectsProjectIdAppsResponse200
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse400
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse401
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse403
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdProjectsProjectIdAppsResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdProjectsProjectIdAppsResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdProjectsProjectIdAppsResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdProjectsProjectIdAppsResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdProjectsProjectIdAppsResponse404.from_dict(
            response.json()
        )

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdProjectsProjectIdAppsResponse200
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse400
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse401
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse403
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse404
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    project_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
    kind: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdProjectsProjectIdAppsResponse200
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse400
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse401
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse403
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse404
]:
    """Apps in a project.

     Apps in a project. Requires the `cube` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str):  Example: projectId_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):
        kind (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdProjectsProjectIdAppsResponse200 | GetSpacesSpaceIdProjectsProjectIdAppsResponse400 | GetSpacesSpaceIdProjectsProjectIdAppsResponse401 | GetSpacesSpaceIdProjectsProjectIdAppsResponse403 | GetSpacesSpaceIdProjectsProjectIdAppsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        project_id=project_id,
        limit=limit,
        cursor=cursor,
        kind=kind,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    project_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
    kind: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdProjectsProjectIdAppsResponse200
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse400
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse401
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse403
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse404
    | None
):
    """Apps in a project.

     Apps in a project. Requires the `cube` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str):  Example: projectId_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):
        kind (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdProjectsProjectIdAppsResponse200 | GetSpacesSpaceIdProjectsProjectIdAppsResponse400 | GetSpacesSpaceIdProjectsProjectIdAppsResponse401 | GetSpacesSpaceIdProjectsProjectIdAppsResponse403 | GetSpacesSpaceIdProjectsProjectIdAppsResponse404
    """

    return sync_detailed(
        space_id=space_id,
        project_id=project_id,
        client=client,
        limit=limit,
        cursor=cursor,
        kind=kind,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    project_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
    kind: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdProjectsProjectIdAppsResponse200
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse400
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse401
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse403
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse404
]:
    """Apps in a project.

     Apps in a project. Requires the `cube` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str):  Example: projectId_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):
        kind (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdProjectsProjectIdAppsResponse200 | GetSpacesSpaceIdProjectsProjectIdAppsResponse400 | GetSpacesSpaceIdProjectsProjectIdAppsResponse401 | GetSpacesSpaceIdProjectsProjectIdAppsResponse403 | GetSpacesSpaceIdProjectsProjectIdAppsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        project_id=project_id,
        limit=limit,
        cursor=cursor,
        kind=kind,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    project_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
    kind: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdProjectsProjectIdAppsResponse200
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse400
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse401
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse403
    | GetSpacesSpaceIdProjectsProjectIdAppsResponse404
    | None
):
    """Apps in a project.

     Apps in a project. Requires the `cube` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str):  Example: projectId_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):
        kind (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdProjectsProjectIdAppsResponse200 | GetSpacesSpaceIdProjectsProjectIdAppsResponse400 | GetSpacesSpaceIdProjectsProjectIdAppsResponse401 | GetSpacesSpaceIdProjectsProjectIdAppsResponse403 | GetSpacesSpaceIdProjectsProjectIdAppsResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            project_id=project_id,
            client=client,
            limit=limit,
            cursor=cursor,
            kind=kind,
        )
    ).parsed
