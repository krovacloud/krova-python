from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.delete_spaces_space_id_apps_app_quick_tunnel_response_200 import (
    DeleteSpacesSpaceIdAppsAppQuickTunnelResponse200,
)
from ...models.delete_spaces_space_id_apps_app_quick_tunnel_response_400 import (
    DeleteSpacesSpaceIdAppsAppQuickTunnelResponse400,
)
from ...models.delete_spaces_space_id_apps_app_quick_tunnel_response_401 import (
    DeleteSpacesSpaceIdAppsAppQuickTunnelResponse401,
)
from ...models.delete_spaces_space_id_apps_app_quick_tunnel_response_403 import (
    DeleteSpacesSpaceIdAppsAppQuickTunnelResponse403,
)
from ...models.delete_spaces_space_id_apps_app_quick_tunnel_response_404 import (
    DeleteSpacesSpaceIdAppsAppQuickTunnelResponse404,
)
from ...models.delete_spaces_space_id_apps_app_quick_tunnel_response_409 import (
    DeleteSpacesSpaceIdAppsAppQuickTunnelResponse409,
)
from ...models.delete_spaces_space_id_apps_app_quick_tunnel_response_422 import (
    DeleteSpacesSpaceIdAppsAppQuickTunnelResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/spaces/{space_id}/apps/{app}/quick-tunnel".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    DeleteSpacesSpaceIdAppsAppQuickTunnelResponse200
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse400
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse401
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse403
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse404
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse409
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse422
    | None
):
    if response.status_code == 200:
        response_200 = DeleteSpacesSpaceIdAppsAppQuickTunnelResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = DeleteSpacesSpaceIdAppsAppQuickTunnelResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = DeleteSpacesSpaceIdAppsAppQuickTunnelResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = DeleteSpacesSpaceIdAppsAppQuickTunnelResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = DeleteSpacesSpaceIdAppsAppQuickTunnelResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = DeleteSpacesSpaceIdAppsAppQuickTunnelResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = DeleteSpacesSpaceIdAppsAppQuickTunnelResponse422.from_dict(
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
    DeleteSpacesSpaceIdAppsAppQuickTunnelResponse200
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse400
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse401
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse403
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse404
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse409
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse422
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
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsAppQuickTunnelResponse200
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse400
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse401
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse403
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse404
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse409
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse422
]:
    """Stop the temporary public link and remove it from the Cube.

     Stop the temporary public link and remove it from the Cube. Requires the `Domains` permissions and
    an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsAppQuickTunnelResponse200 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse400 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse401 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse403 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse404 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse409 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        idempotency_key=idempotency_key,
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
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsAppQuickTunnelResponse200
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse400
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse401
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse403
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse404
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse409
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse422
    | None
):
    """Stop the temporary public link and remove it from the Cube.

     Stop the temporary public link and remove it from the Cube. Requires the `Domains` permissions and
    an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsAppQuickTunnelResponse200 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse400 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse401 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse403 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse404 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse409 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse422
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsAppQuickTunnelResponse200
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse400
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse401
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse403
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse404
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse409
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse422
]:
    """Stop the temporary public link and remove it from the Cube.

     Stop the temporary public link and remove it from the Cube. Requires the `Domains` permissions and
    an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsAppQuickTunnelResponse200 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse400 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse401 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse403 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse404 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse409 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsAppQuickTunnelResponse200
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse400
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse401
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse403
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse404
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse409
    | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse422
    | None
):
    """Stop the temporary public link and remove it from the Cube.

     Stop the temporary public link and remove it from the Cube. Requires the `Domains` permissions and
    an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsAppQuickTunnelResponse200 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse400 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse401 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse403 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse404 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse409 | DeleteSpacesSpaceIdAppsAppQuickTunnelResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
