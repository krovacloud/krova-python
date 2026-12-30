from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.delete_spaces_space_id_apps_app_mounts_mount_id_response_200 import (
    DeleteSpacesSpaceIdAppsAppMountsMountIdResponse200,
)
from ...models.delete_spaces_space_id_apps_app_mounts_mount_id_response_400 import (
    DeleteSpacesSpaceIdAppsAppMountsMountIdResponse400,
)
from ...models.delete_spaces_space_id_apps_app_mounts_mount_id_response_401 import (
    DeleteSpacesSpaceIdAppsAppMountsMountIdResponse401,
)
from ...models.delete_spaces_space_id_apps_app_mounts_mount_id_response_403 import (
    DeleteSpacesSpaceIdAppsAppMountsMountIdResponse403,
)
from ...models.delete_spaces_space_id_apps_app_mounts_mount_id_response_404 import (
    DeleteSpacesSpaceIdAppsAppMountsMountIdResponse404,
)
from ...models.delete_spaces_space_id_apps_app_mounts_mount_id_response_409 import (
    DeleteSpacesSpaceIdAppsAppMountsMountIdResponse409,
)
from ...models.delete_spaces_space_id_apps_app_mounts_mount_id_response_422 import (
    DeleteSpacesSpaceIdAppsAppMountsMountIdResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    mount_id: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/spaces/{space_id}/apps/{app}/mounts/{mount_id}".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
            mount_id=quote(str(mount_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    DeleteSpacesSpaceIdAppsAppMountsMountIdResponse200
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse400
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse401
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse403
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse404
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse409
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse422
    | None
):
    if response.status_code == 200:
        response_200 = DeleteSpacesSpaceIdAppsAppMountsMountIdResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = DeleteSpacesSpaceIdAppsAppMountsMountIdResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = DeleteSpacesSpaceIdAppsAppMountsMountIdResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = DeleteSpacesSpaceIdAppsAppMountsMountIdResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = DeleteSpacesSpaceIdAppsAppMountsMountIdResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = DeleteSpacesSpaceIdAppsAppMountsMountIdResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = DeleteSpacesSpaceIdAppsAppMountsMountIdResponse422.from_dict(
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
    DeleteSpacesSpaceIdAppsAppMountsMountIdResponse200
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse400
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse401
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse403
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse404
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse409
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse422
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
    mount_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsAppMountsMountIdResponse200
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse400
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse401
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse403
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse404
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse409
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse422
]:
    """Remove an app mount and its data (confirm: true).

     Remove an app mount and its data (confirm: true). Requires the `Apps` permissions and an API key
    scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        mount_id (str):  Example: mountId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsAppMountsMountIdResponse200 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse400 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse401 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse403 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse404 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse409 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        mount_id=mount_id,
        idempotency_key=idempotency_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    app: str,
    mount_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsAppMountsMountIdResponse200
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse400
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse401
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse403
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse404
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse409
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse422
    | None
):
    """Remove an app mount and its data (confirm: true).

     Remove an app mount and its data (confirm: true). Requires the `Apps` permissions and an API key
    scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        mount_id (str):  Example: mountId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsAppMountsMountIdResponse200 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse400 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse401 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse403 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse404 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse409 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse422
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        mount_id=mount_id,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    mount_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsAppMountsMountIdResponse200
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse400
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse401
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse403
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse404
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse409
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse422
]:
    """Remove an app mount and its data (confirm: true).

     Remove an app mount and its data (confirm: true). Requires the `Apps` permissions and an API key
    scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        mount_id (str):  Example: mountId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsAppMountsMountIdResponse200 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse400 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse401 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse403 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse404 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse409 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        mount_id=mount_id,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    mount_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsAppMountsMountIdResponse200
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse400
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse401
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse403
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse404
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse409
    | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse422
    | None
):
    """Remove an app mount and its data (confirm: true).

     Remove an app mount and its data (confirm: true). Requires the `Apps` permissions and an API key
    scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        mount_id (str):  Example: mountId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsAppMountsMountIdResponse200 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse400 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse401 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse403 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse404 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse409 | DeleteSpacesSpaceIdAppsAppMountsMountIdResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            mount_id=mount_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
