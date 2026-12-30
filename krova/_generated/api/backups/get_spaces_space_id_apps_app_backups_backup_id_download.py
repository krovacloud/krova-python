from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_apps_app_backups_backup_id_download_response_200 import (
    GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse200,
)
from ...models.get_spaces_space_id_apps_app_backups_backup_id_download_response_400 import (
    GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse400,
)
from ...models.get_spaces_space_id_apps_app_backups_backup_id_download_response_401 import (
    GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse401,
)
from ...models.get_spaces_space_id_apps_app_backups_backup_id_download_response_403 import (
    GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse403,
)
from ...models.get_spaces_space_id_apps_app_backups_backup_id_download_response_404 import (
    GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse404,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    app: str,
    backup_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/apps/{app}/backups/{backup_id}/download".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
            backup_id=quote(str(backup_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse200
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse400
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse401
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse403
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse404
    | None
):
    if response.status_code == 200:
        response_200 = (
            GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse200.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 400:
        response_400 = (
            GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse400.from_dict(
                response.json()
            )
        )

        return response_400

    if response.status_code == 401:
        response_401 = (
            GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse401.from_dict(
                response.json()
            )
        )

        return response_401

    if response.status_code == 403:
        response_403 = (
            GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse403.from_dict(
                response.json()
            )
        )

        return response_403

    if response.status_code == 404:
        response_404 = (
            GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse404.from_dict(
                response.json()
            )
        )

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse200
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse400
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse401
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse403
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse404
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
    backup_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse200
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse400
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse401
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse403
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse404
]:
    """Short-lived (15 min) download URL for a succeeded app backup; recorded in the audit log.

     Short-lived (15 min) download URL for a succeeded app backup; recorded in the audit log. Requires
    the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        backup_id (str):  Example: backupId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse200 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse400 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse401 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse403 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        backup_id=backup_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    app: str,
    backup_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse200
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse400
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse401
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse403
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse404
    | None
):
    """Short-lived (15 min) download URL for a succeeded app backup; recorded in the audit log.

     Short-lived (15 min) download URL for a succeeded app backup; recorded in the audit log. Requires
    the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        backup_id (str):  Example: backupId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse200 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse400 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse401 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse403 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse404
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        backup_id=backup_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    backup_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse200
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse400
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse401
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse403
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse404
]:
    """Short-lived (15 min) download URL for a succeeded app backup; recorded in the audit log.

     Short-lived (15 min) download URL for a succeeded app backup; recorded in the audit log. Requires
    the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        backup_id (str):  Example: backupId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse200 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse400 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse401 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse403 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        backup_id=backup_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    backup_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse200
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse400
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse401
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse403
    | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse404
    | None
):
    """Short-lived (15 min) download URL for a succeeded app backup; recorded in the audit log.

     Short-lived (15 min) download URL for a succeeded app backup; recorded in the audit log. Requires
    the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        backup_id (str):  Example: backupId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse200 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse400 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse401 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse403 | GetSpacesSpaceIdAppsAppBackupsBackupIdDownloadResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            backup_id=backup_id,
            client=client,
        )
    ).parsed
