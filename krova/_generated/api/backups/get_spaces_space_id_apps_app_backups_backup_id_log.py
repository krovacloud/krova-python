from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_apps_app_backups_backup_id_log_response_200 import (
    GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse200,
)
from ...models.get_spaces_space_id_apps_app_backups_backup_id_log_response_400 import (
    GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse400,
)
from ...models.get_spaces_space_id_apps_app_backups_backup_id_log_response_401 import (
    GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse401,
)
from ...models.get_spaces_space_id_apps_app_backups_backup_id_log_response_403 import (
    GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse403,
)
from ...models.get_spaces_space_id_apps_app_backups_backup_id_log_response_404 import (
    GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse404,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    app: str,
    backup_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/apps/{app}/backups/{backup_id}/log".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
            backup_id=quote(str(backup_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse200
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse400
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse401
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse403
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse404.from_dict(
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
    GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse200
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse400
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse401
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse403
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse404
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
    GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse200
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse400
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse401
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse403
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse404
]:
    """Run log lines for an app backup job.

     Run log lines for an app backup job. Requires the `Backups` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        backup_id (str):  Example: backupId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse200 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse400 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse401 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse403 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse404]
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
    GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse200
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse400
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse401
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse403
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse404
    | None
):
    """Run log lines for an app backup job.

     Run log lines for an app backup job. Requires the `Backups` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        backup_id (str):  Example: backupId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse200 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse400 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse401 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse403 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse404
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
    GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse200
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse400
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse401
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse403
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse404
]:
    """Run log lines for an app backup job.

     Run log lines for an app backup job. Requires the `Backups` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        backup_id (str):  Example: backupId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse200 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse400 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse401 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse403 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse404]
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
    GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse200
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse400
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse401
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse403
    | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse404
    | None
):
    """Run log lines for an app backup job.

     Run log lines for an app backup job. Requires the `Backups` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        backup_id (str):  Example: backupId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse200 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse400 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse401 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse403 | GetSpacesSpaceIdAppsAppBackupsBackupIdLogResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            backup_id=backup_id,
            client=client,
        )
    ).parsed
