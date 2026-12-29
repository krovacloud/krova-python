from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.delete_spaces_space_id_apps_previews_preview_id_response_200 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse200,
)
from ...models.delete_spaces_space_id_apps_previews_preview_id_response_400 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse400,
)
from ...models.delete_spaces_space_id_apps_previews_preview_id_response_401 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse401,
)
from ...models.delete_spaces_space_id_apps_previews_preview_id_response_403 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse403,
)
from ...models.delete_spaces_space_id_apps_previews_preview_id_response_404 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse404,
)
from ...models.delete_spaces_space_id_apps_previews_preview_id_response_409 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse409,
)
from ...models.delete_spaces_space_id_apps_previews_preview_id_response_422 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    preview_id: str,
    *,
    confirm: bool | Unset = False,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    params: dict[str, Any] = {}

    params["confirm"] = confirm

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/spaces/{space_id}/apps/previews/{preview_id}".format(
            space_id=quote(str(space_id), safe=""),
            preview_id=quote(str(preview_id), safe=""),
        ),
        "params": params,
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse200
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse400
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse401
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse403
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse404
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse409
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse422
    | None
):
    if response.status_code == 200:
        response_200 = DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse422.from_dict(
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
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse200
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse400
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse401
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse403
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse404
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse409
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse422
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    preview_id: str,
    *,
    client: AuthenticatedClient | Client,
    confirm: bool | Unset = False,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse200
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse400
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse401
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse403
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse404
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse409
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse422
]:
    """Delete a preview (confirm=true; never MCP).

     Delete a preview (confirm=true; never MCP). Requires the `Apps` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        preview_id (str):  Example: previewId_1.
        confirm (bool | Unset):  Default: False.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse200 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse400 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse401 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse403 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse404 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse409 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        preview_id=preview_id,
        confirm=confirm,
        idempotency_key=idempotency_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    preview_id: str,
    *,
    client: AuthenticatedClient | Client,
    confirm: bool | Unset = False,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse200
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse400
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse401
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse403
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse404
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse409
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse422
    | None
):
    """Delete a preview (confirm=true; never MCP).

     Delete a preview (confirm=true; never MCP). Requires the `Apps` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        preview_id (str):  Example: previewId_1.
        confirm (bool | Unset):  Default: False.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse200 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse400 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse401 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse403 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse404 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse409 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse422
    """

    return sync_detailed(
        space_id=space_id,
        preview_id=preview_id,
        client=client,
        confirm=confirm,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    preview_id: str,
    *,
    client: AuthenticatedClient | Client,
    confirm: bool | Unset = False,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse200
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse400
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse401
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse403
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse404
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse409
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse422
]:
    """Delete a preview (confirm=true; never MCP).

     Delete a preview (confirm=true; never MCP). Requires the `Apps` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        preview_id (str):  Example: previewId_1.
        confirm (bool | Unset):  Default: False.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse200 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse400 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse401 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse403 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse404 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse409 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        preview_id=preview_id,
        confirm=confirm,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    preview_id: str,
    *,
    client: AuthenticatedClient | Client,
    confirm: bool | Unset = False,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse200
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse400
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse401
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse403
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse404
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse409
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse422
    | None
):
    """Delete a preview (confirm=true; never MCP).

     Delete a preview (confirm=true; never MCP). Requires the `Apps` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        preview_id (str):  Example: previewId_1.
        confirm (bool | Unset):  Default: False.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse200 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse400 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse401 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse403 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse404 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse409 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            preview_id=preview_id,
            client=client,
            confirm=confirm,
            idempotency_key=idempotency_key,
        )
    ).parsed
