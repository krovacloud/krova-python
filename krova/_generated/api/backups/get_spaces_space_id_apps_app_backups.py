from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_apps_app_backups_response_200 import (
    GetSpacesSpaceIdAppsAppBackupsResponse200,
)
from ...models.get_spaces_space_id_apps_app_backups_response_400 import (
    GetSpacesSpaceIdAppsAppBackupsResponse400,
)
from ...models.get_spaces_space_id_apps_app_backups_response_401 import (
    GetSpacesSpaceIdAppsAppBackupsResponse401,
)
from ...models.get_spaces_space_id_apps_app_backups_response_403 import (
    GetSpacesSpaceIdAppsAppBackupsResponse403,
)
from ...models.get_spaces_space_id_apps_app_backups_response_404 import (
    GetSpacesSpaceIdAppsAppBackupsResponse404,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    app: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/apps/{app}/backups".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdAppsAppBackupsResponse200
    | GetSpacesSpaceIdAppsAppBackupsResponse400
    | GetSpacesSpaceIdAppsAppBackupsResponse401
    | GetSpacesSpaceIdAppsAppBackupsResponse403
    | GetSpacesSpaceIdAppsAppBackupsResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdAppsAppBackupsResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdAppsAppBackupsResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdAppsAppBackupsResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdAppsAppBackupsResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdAppsAppBackupsResponse404.from_dict(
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
    GetSpacesSpaceIdAppsAppBackupsResponse200
    | GetSpacesSpaceIdAppsAppBackupsResponse400
    | GetSpacesSpaceIdAppsAppBackupsResponse401
    | GetSpacesSpaceIdAppsAppBackupsResponse403
    | GetSpacesSpaceIdAppsAppBackupsResponse404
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
) -> Response[
    GetSpacesSpaceIdAppsAppBackupsResponse200
    | GetSpacesSpaceIdAppsAppBackupsResponse400
    | GetSpacesSpaceIdAppsAppBackupsResponse401
    | GetSpacesSpaceIdAppsAppBackupsResponse403
    | GetSpacesSpaceIdAppsAppBackupsResponse404
]:
    """List backups.

     List backups. Requires the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppBackupsResponse200 | GetSpacesSpaceIdAppsAppBackupsResponse400 | GetSpacesSpaceIdAppsAppBackupsResponse401 | GetSpacesSpaceIdAppsAppBackupsResponse403 | GetSpacesSpaceIdAppsAppBackupsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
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
) -> (
    GetSpacesSpaceIdAppsAppBackupsResponse200
    | GetSpacesSpaceIdAppsAppBackupsResponse400
    | GetSpacesSpaceIdAppsAppBackupsResponse401
    | GetSpacesSpaceIdAppsAppBackupsResponse403
    | GetSpacesSpaceIdAppsAppBackupsResponse404
    | None
):
    """List backups.

     List backups. Requires the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppBackupsResponse200 | GetSpacesSpaceIdAppsAppBackupsResponse400 | GetSpacesSpaceIdAppsAppBackupsResponse401 | GetSpacesSpaceIdAppsAppBackupsResponse403 | GetSpacesSpaceIdAppsAppBackupsResponse404
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        client=client,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    GetSpacesSpaceIdAppsAppBackupsResponse200
    | GetSpacesSpaceIdAppsAppBackupsResponse400
    | GetSpacesSpaceIdAppsAppBackupsResponse401
    | GetSpacesSpaceIdAppsAppBackupsResponse403
    | GetSpacesSpaceIdAppsAppBackupsResponse404
]:
    """List backups.

     List backups. Requires the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppBackupsResponse200 | GetSpacesSpaceIdAppsAppBackupsResponse400 | GetSpacesSpaceIdAppsAppBackupsResponse401 | GetSpacesSpaceIdAppsAppBackupsResponse403 | GetSpacesSpaceIdAppsAppBackupsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    GetSpacesSpaceIdAppsAppBackupsResponse200
    | GetSpacesSpaceIdAppsAppBackupsResponse400
    | GetSpacesSpaceIdAppsAppBackupsResponse401
    | GetSpacesSpaceIdAppsAppBackupsResponse403
    | GetSpacesSpaceIdAppsAppBackupsResponse404
    | None
):
    """List backups.

     List backups. Requires the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppBackupsResponse200 | GetSpacesSpaceIdAppsAppBackupsResponse400 | GetSpacesSpaceIdAppsAppBackupsResponse401 | GetSpacesSpaceIdAppsAppBackupsResponse403 | GetSpacesSpaceIdAppsAppBackupsResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
        )
    ).parsed
