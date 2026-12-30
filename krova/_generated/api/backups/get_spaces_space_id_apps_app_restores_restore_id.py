from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_apps_app_restores_restore_id_response_200 import (
    GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse200,
)
from ...models.get_spaces_space_id_apps_app_restores_restore_id_response_400 import (
    GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse400,
)
from ...models.get_spaces_space_id_apps_app_restores_restore_id_response_401 import (
    GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse401,
)
from ...models.get_spaces_space_id_apps_app_restores_restore_id_response_403 import (
    GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse403,
)
from ...models.get_spaces_space_id_apps_app_restores_restore_id_response_404 import (
    GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse404,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    app: str,
    restore_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/apps/{app}/restores/{restore_id}".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
            restore_id=quote(str(restore_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse200
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse400
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse401
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse403
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse404.from_dict(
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
    GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse200
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse400
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse401
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse403
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse404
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
    restore_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse200
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse400
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse401
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse403
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse404
]:
    """Restore run status.

     Restore run status. Requires the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        restore_id (str):  Example: restoreId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse200 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse400 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse401 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse403 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        restore_id=restore_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    app: str,
    restore_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse200
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse400
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse401
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse403
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse404
    | None
):
    """Restore run status.

     Restore run status. Requires the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        restore_id (str):  Example: restoreId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse200 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse400 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse401 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse403 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse404
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        restore_id=restore_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    restore_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse200
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse400
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse401
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse403
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse404
]:
    """Restore run status.

     Restore run status. Requires the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        restore_id (str):  Example: restoreId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse200 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse400 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse401 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse403 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        restore_id=restore_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    restore_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse200
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse400
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse401
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse403
    | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse404
    | None
):
    """Restore run status.

     Restore run status. Requires the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        restore_id (str):  Example: restoreId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse200 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse400 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse401 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse403 | GetSpacesSpaceIdAppsAppRestoresRestoreIdResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            restore_id=restore_id,
            client=client,
        )
    ).parsed
