from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_apps_app_files_download_response_200 import (
    GetSpacesSpaceIdAppsAppFilesDownloadResponse200,
)
from ...models.get_spaces_space_id_apps_app_files_download_response_400 import (
    GetSpacesSpaceIdAppsAppFilesDownloadResponse400,
)
from ...models.get_spaces_space_id_apps_app_files_download_response_401 import (
    GetSpacesSpaceIdAppsAppFilesDownloadResponse401,
)
from ...models.get_spaces_space_id_apps_app_files_download_response_403 import (
    GetSpacesSpaceIdAppsAppFilesDownloadResponse403,
)
from ...models.get_spaces_space_id_apps_app_files_download_response_404 import (
    GetSpacesSpaceIdAppsAppFilesDownloadResponse404,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    *,
    root: str | Unset = UNSET,
    path: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["root"] = root

    params["path"] = path

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/apps/{app}/files/download".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdAppsAppFilesDownloadResponse200
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse400
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse401
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse403
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdAppsAppFilesDownloadResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdAppsAppFilesDownloadResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdAppsAppFilesDownloadResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdAppsAppFilesDownloadResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdAppsAppFilesDownloadResponse404.from_dict(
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
    GetSpacesSpaceIdAppsAppFilesDownloadResponse200
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse400
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse401
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse403
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse404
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
) -> Response[
    GetSpacesSpaceIdAppsAppFilesDownloadResponse200
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse400
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse401
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse403
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse404
]:
    """Download a file.

     Download a file. Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        root (str | Unset):
        path (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppFilesDownloadResponse200 | GetSpacesSpaceIdAppsAppFilesDownloadResponse400 | GetSpacesSpaceIdAppsAppFilesDownloadResponse401 | GetSpacesSpaceIdAppsAppFilesDownloadResponse403 | GetSpacesSpaceIdAppsAppFilesDownloadResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        root=root,
        path=path,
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
) -> (
    GetSpacesSpaceIdAppsAppFilesDownloadResponse200
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse400
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse401
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse403
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse404
    | None
):
    """Download a file.

     Download a file. Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        root (str | Unset):
        path (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppFilesDownloadResponse200 | GetSpacesSpaceIdAppsAppFilesDownloadResponse400 | GetSpacesSpaceIdAppsAppFilesDownloadResponse401 | GetSpacesSpaceIdAppsAppFilesDownloadResponse403 | GetSpacesSpaceIdAppsAppFilesDownloadResponse404
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        client=client,
        root=root,
        path=path,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    root: str | Unset = UNSET,
    path: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdAppsAppFilesDownloadResponse200
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse400
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse401
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse403
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse404
]:
    """Download a file.

     Download a file. Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        root (str | Unset):
        path (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppFilesDownloadResponse200 | GetSpacesSpaceIdAppsAppFilesDownloadResponse400 | GetSpacesSpaceIdAppsAppFilesDownloadResponse401 | GetSpacesSpaceIdAppsAppFilesDownloadResponse403 | GetSpacesSpaceIdAppsAppFilesDownloadResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        root=root,
        path=path,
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
) -> (
    GetSpacesSpaceIdAppsAppFilesDownloadResponse200
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse400
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse401
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse403
    | GetSpacesSpaceIdAppsAppFilesDownloadResponse404
    | None
):
    """Download a file.

     Download a file. Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        root (str | Unset):
        path (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppFilesDownloadResponse200 | GetSpacesSpaceIdAppsAppFilesDownloadResponse400 | GetSpacesSpaceIdAppsAppFilesDownloadResponse401 | GetSpacesSpaceIdAppsAppFilesDownloadResponse403 | GetSpacesSpaceIdAppsAppFilesDownloadResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            root=root,
            path=path,
        )
    ).parsed
