from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.delete_spaces_space_id_apps_previews_preview_id_link_response_200 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse200,
)
from ...models.delete_spaces_space_id_apps_previews_preview_id_link_response_400 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse400,
)
from ...models.delete_spaces_space_id_apps_previews_preview_id_link_response_401 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse401,
)
from ...models.delete_spaces_space_id_apps_previews_preview_id_link_response_403 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse403,
)
from ...models.delete_spaces_space_id_apps_previews_preview_id_link_response_404 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse404,
)
from ...models.delete_spaces_space_id_apps_previews_preview_id_link_response_409 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse409,
)
from ...models.delete_spaces_space_id_apps_previews_preview_id_link_response_422 import (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    preview_id: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/spaces/{space_id}/apps/previews/{preview_id}/link".format(
            space_id=quote(str(space_id), safe=""),
            preview_id=quote(str(preview_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse200
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse400
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse401
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse403
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse404
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse409
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse422
    | None
):
    if response.status_code == 200:
        response_200 = (
            DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse200.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 400:
        response_400 = (
            DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse400.from_dict(
                response.json()
            )
        )

        return response_400

    if response.status_code == 401:
        response_401 = (
            DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse401.from_dict(
                response.json()
            )
        )

        return response_401

    if response.status_code == 403:
        response_403 = (
            DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse403.from_dict(
                response.json()
            )
        )

        return response_403

    if response.status_code == 404:
        response_404 = (
            DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse404.from_dict(
                response.json()
            )
        )

        return response_404

    if response.status_code == 409:
        response_409 = (
            DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse409.from_dict(
                response.json()
            )
        )

        return response_409

    if response.status_code == 422:
        response_422 = (
            DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse422.from_dict(
                response.json()
            )
        )

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse200
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse400
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse401
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse403
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse404
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse409
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse422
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
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse200
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse400
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse401
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse403
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse404
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse409
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse422
]:
    """Revoke the private preview link.

     Revoke the private preview link. Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        preview_id (str):  Example: previewId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse200 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse400 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse401 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse403 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse404 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse409 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        preview_id=preview_id,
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
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse200
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse400
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse401
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse403
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse404
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse409
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse422
    | None
):
    """Revoke the private preview link.

     Revoke the private preview link. Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        preview_id (str):  Example: previewId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse200 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse400 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse401 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse403 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse404 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse409 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse422
    """

    return sync_detailed(
        space_id=space_id,
        preview_id=preview_id,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    preview_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse200
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse400
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse401
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse403
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse404
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse409
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse422
]:
    """Revoke the private preview link.

     Revoke the private preview link. Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        preview_id (str):  Example: previewId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse200 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse400 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse401 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse403 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse404 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse409 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        preview_id=preview_id,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    preview_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse200
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse400
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse401
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse403
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse404
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse409
    | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse422
    | None
):
    """Revoke the private preview link.

     Revoke the private preview link. Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        preview_id (str):  Example: previewId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse200 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse400 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse401 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse403 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse404 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse409 | DeleteSpacesSpaceIdAppsPreviewsPreviewIdLinkResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            preview_id=preview_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
