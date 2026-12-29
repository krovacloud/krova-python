from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_apps_app_files_response_200 import (
    GetSpacesSpaceIdAppsAppFilesResponse200,
)
from ...models.get_spaces_space_id_apps_app_files_response_400 import (
    GetSpacesSpaceIdAppsAppFilesResponse400,
)
from ...models.get_spaces_space_id_apps_app_files_response_401 import (
    GetSpacesSpaceIdAppsAppFilesResponse401,
)
from ...models.get_spaces_space_id_apps_app_files_response_403 import (
    GetSpacesSpaceIdAppsAppFilesResponse403,
)
from ...models.get_spaces_space_id_apps_app_files_response_404 import (
    GetSpacesSpaceIdAppsAppFilesResponse404,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    *,
    root: str | Unset = UNSET,
    path: str | Unset = UNSET,
    cursor: str | Unset = UNSET,
    hidden: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["root"] = root

    params["path"] = path

    params["cursor"] = cursor

    params["hidden"] = hidden

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/apps/{app}/files".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdAppsAppFilesResponse200
    | GetSpacesSpaceIdAppsAppFilesResponse400
    | GetSpacesSpaceIdAppsAppFilesResponse401
    | GetSpacesSpaceIdAppsAppFilesResponse403
    | GetSpacesSpaceIdAppsAppFilesResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdAppsAppFilesResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdAppsAppFilesResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdAppsAppFilesResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdAppsAppFilesResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdAppsAppFilesResponse404.from_dict(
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
    GetSpacesSpaceIdAppsAppFilesResponse200
    | GetSpacesSpaceIdAppsAppFilesResponse400
    | GetSpacesSpaceIdAppsAppFilesResponse401
    | GetSpacesSpaceIdAppsAppFilesResponse403
    | GetSpacesSpaceIdAppsAppFilesResponse404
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
    root: str | Unset = UNSET,
    path: str | Unset = UNSET,
    cursor: str | Unset = UNSET,
    hidden: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdAppsAppFilesResponse200
    | GetSpacesSpaceIdAppsAppFilesResponse400
    | GetSpacesSpaceIdAppsAppFilesResponse401
    | GetSpacesSpaceIdAppsAppFilesResponse403
    | GetSpacesSpaceIdAppsAppFilesResponse404
]:
    """List files or mounts in an app.

     List files or mounts in an app. Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        root (str | Unset):
        path (str | Unset):
        cursor (str | Unset):
        hidden (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppFilesResponse200 | GetSpacesSpaceIdAppsAppFilesResponse400 | GetSpacesSpaceIdAppsAppFilesResponse401 | GetSpacesSpaceIdAppsAppFilesResponse403 | GetSpacesSpaceIdAppsAppFilesResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        root=root,
        path=path,
        cursor=cursor,
        hidden=hidden,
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
    root: str | Unset = UNSET,
    path: str | Unset = UNSET,
    cursor: str | Unset = UNSET,
    hidden: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdAppsAppFilesResponse200
    | GetSpacesSpaceIdAppsAppFilesResponse400
    | GetSpacesSpaceIdAppsAppFilesResponse401
    | GetSpacesSpaceIdAppsAppFilesResponse403
    | GetSpacesSpaceIdAppsAppFilesResponse404
    | None
):
    """List files or mounts in an app.

     List files or mounts in an app. Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        root (str | Unset):
        path (str | Unset):
        cursor (str | Unset):
        hidden (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppFilesResponse200 | GetSpacesSpaceIdAppsAppFilesResponse400 | GetSpacesSpaceIdAppsAppFilesResponse401 | GetSpacesSpaceIdAppsAppFilesResponse403 | GetSpacesSpaceIdAppsAppFilesResponse404
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        client=client,
        root=root,
        path=path,
        cursor=cursor,
        hidden=hidden,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    root: str | Unset = UNSET,
    path: str | Unset = UNSET,
    cursor: str | Unset = UNSET,
    hidden: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdAppsAppFilesResponse200
    | GetSpacesSpaceIdAppsAppFilesResponse400
    | GetSpacesSpaceIdAppsAppFilesResponse401
    | GetSpacesSpaceIdAppsAppFilesResponse403
    | GetSpacesSpaceIdAppsAppFilesResponse404
]:
    """List files or mounts in an app.

     List files or mounts in an app. Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        root (str | Unset):
        path (str | Unset):
        cursor (str | Unset):
        hidden (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppFilesResponse200 | GetSpacesSpaceIdAppsAppFilesResponse400 | GetSpacesSpaceIdAppsAppFilesResponse401 | GetSpacesSpaceIdAppsAppFilesResponse403 | GetSpacesSpaceIdAppsAppFilesResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        root=root,
        path=path,
        cursor=cursor,
        hidden=hidden,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    root: str | Unset = UNSET,
    path: str | Unset = UNSET,
    cursor: str | Unset = UNSET,
    hidden: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdAppsAppFilesResponse200
    | GetSpacesSpaceIdAppsAppFilesResponse400
    | GetSpacesSpaceIdAppsAppFilesResponse401
    | GetSpacesSpaceIdAppsAppFilesResponse403
    | GetSpacesSpaceIdAppsAppFilesResponse404
    | None
):
    """List files or mounts in an app.

     List files or mounts in an app. Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        root (str | Unset):
        path (str | Unset):
        cursor (str | Unset):
        hidden (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppFilesResponse200 | GetSpacesSpaceIdAppsAppFilesResponse400 | GetSpacesSpaceIdAppsAppFilesResponse401 | GetSpacesSpaceIdAppsAppFilesResponse403 | GetSpacesSpaceIdAppsAppFilesResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            root=root,
            path=path,
            cursor=cursor,
            hidden=hidden,
        )
    ).parsed
