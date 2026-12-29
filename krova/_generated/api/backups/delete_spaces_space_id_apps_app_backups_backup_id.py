from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.delete_spaces_space_id_apps_app_backups_backup_id_response_200 import (
    DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse200,
)
from ...models.delete_spaces_space_id_apps_app_backups_backup_id_response_400 import (
    DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse400,
)
from ...models.delete_spaces_space_id_apps_app_backups_backup_id_response_401 import (
    DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse401,
)
from ...models.delete_spaces_space_id_apps_app_backups_backup_id_response_403 import (
    DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse403,
)
from ...models.delete_spaces_space_id_apps_app_backups_backup_id_response_404 import (
    DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse404,
)
from ...models.delete_spaces_space_id_apps_app_backups_backup_id_response_409 import (
    DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse409,
)
from ...models.delete_spaces_space_id_apps_app_backups_backup_id_response_422 import (
    DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    backup_id: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/spaces/{space_id}/apps/{app}/backups/{backup_id}".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
            backup_id=quote(str(backup_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse200
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse400
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse401
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse403
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse404
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse409
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse422
    | None
):
    if response.status_code == 200:
        response_200 = DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse422.from_dict(
            response.json()
        )

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse200
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse400
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse401
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse403
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse404
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse409
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse422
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
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse200
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse400
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse401
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse403
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse404
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse409
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse422
]:
    """Delete a backup (confirm: true).

     Delete a backup (confirm: true). Requires the `Backups` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        backup_id (str):  Example: backupId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse200 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse400 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse401 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse403 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse404 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse409 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        backup_id=backup_id,
        idempotency_key=idempotency_key,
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
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse200
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse400
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse401
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse403
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse404
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse409
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse422
    | None
):
    """Delete a backup (confirm: true).

     Delete a backup (confirm: true). Requires the `Backups` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        backup_id (str):  Example: backupId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse200 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse400 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse401 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse403 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse404 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse409 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse422
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        backup_id=backup_id,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    backup_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse200
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse400
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse401
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse403
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse404
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse409
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse422
]:
    """Delete a backup (confirm: true).

     Delete a backup (confirm: true). Requires the `Backups` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        backup_id (str):  Example: backupId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse200 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse400 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse401 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse403 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse404 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse409 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        backup_id=backup_id,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    backup_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse200
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse400
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse401
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse403
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse404
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse409
    | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse422
    | None
):
    """Delete a backup (confirm: true).

     Delete a backup (confirm: true). Requires the `Backups` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        backup_id (str):  Example: backupId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse200 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse400 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse401 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse403 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse404 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse409 | DeleteSpacesSpaceIdAppsAppBackupsBackupIdResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            backup_id=backup_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
