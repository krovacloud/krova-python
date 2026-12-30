from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_apps_app_backups_response_200 import (
    PostSpacesSpaceIdAppsAppBackupsResponse200,
)
from ...models.post_spaces_space_id_apps_app_backups_response_400 import (
    PostSpacesSpaceIdAppsAppBackupsResponse400,
)
from ...models.post_spaces_space_id_apps_app_backups_response_401 import (
    PostSpacesSpaceIdAppsAppBackupsResponse401,
)
from ...models.post_spaces_space_id_apps_app_backups_response_403 import (
    PostSpacesSpaceIdAppsAppBackupsResponse403,
)
from ...models.post_spaces_space_id_apps_app_backups_response_404 import (
    PostSpacesSpaceIdAppsAppBackupsResponse404,
)
from ...models.post_spaces_space_id_apps_app_backups_response_409 import (
    PostSpacesSpaceIdAppsAppBackupsResponse409,
)
from ...models.post_spaces_space_id_apps_app_backups_response_422 import (
    PostSpacesSpaceIdAppsAppBackupsResponse422,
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
        "method": "post",
        "url": "/spaces/{space_id}/apps/{app}/backups".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdAppsAppBackupsResponse200
    | PostSpacesSpaceIdAppsAppBackupsResponse400
    | PostSpacesSpaceIdAppsAppBackupsResponse401
    | PostSpacesSpaceIdAppsAppBackupsResponse403
    | PostSpacesSpaceIdAppsAppBackupsResponse404
    | PostSpacesSpaceIdAppsAppBackupsResponse409
    | PostSpacesSpaceIdAppsAppBackupsResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdAppsAppBackupsResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = PostSpacesSpaceIdAppsAppBackupsResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = PostSpacesSpaceIdAppsAppBackupsResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdAppsAppBackupsResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PostSpacesSpaceIdAppsAppBackupsResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdAppsAppBackupsResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdAppsAppBackupsResponse422.from_dict(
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
    PostSpacesSpaceIdAppsAppBackupsResponse200
    | PostSpacesSpaceIdAppsAppBackupsResponse400
    | PostSpacesSpaceIdAppsAppBackupsResponse401
    | PostSpacesSpaceIdAppsAppBackupsResponse403
    | PostSpacesSpaceIdAppsAppBackupsResponse404
    | PostSpacesSpaceIdAppsAppBackupsResponse409
    | PostSpacesSpaceIdAppsAppBackupsResponse422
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
    PostSpacesSpaceIdAppsAppBackupsResponse200
    | PostSpacesSpaceIdAppsAppBackupsResponse400
    | PostSpacesSpaceIdAppsAppBackupsResponse401
    | PostSpacesSpaceIdAppsAppBackupsResponse403
    | PostSpacesSpaceIdAppsAppBackupsResponse404
    | PostSpacesSpaceIdAppsAppBackupsResponse409
    | PostSpacesSpaceIdAppsAppBackupsResponse422
]:
    """Start a manual backup (optional destinationId; default the managed Krova Cloud Storage destination).

     Start a manual backup (optional destinationId; default the managed Krova Cloud Storage destination).
    Requires the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppBackupsResponse200 | PostSpacesSpaceIdAppsAppBackupsResponse400 | PostSpacesSpaceIdAppsAppBackupsResponse401 | PostSpacesSpaceIdAppsAppBackupsResponse403 | PostSpacesSpaceIdAppsAppBackupsResponse404 | PostSpacesSpaceIdAppsAppBackupsResponse409 | PostSpacesSpaceIdAppsAppBackupsResponse422]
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
    PostSpacesSpaceIdAppsAppBackupsResponse200
    | PostSpacesSpaceIdAppsAppBackupsResponse400
    | PostSpacesSpaceIdAppsAppBackupsResponse401
    | PostSpacesSpaceIdAppsAppBackupsResponse403
    | PostSpacesSpaceIdAppsAppBackupsResponse404
    | PostSpacesSpaceIdAppsAppBackupsResponse409
    | PostSpacesSpaceIdAppsAppBackupsResponse422
    | None
):
    """Start a manual backup (optional destinationId; default the managed Krova Cloud Storage destination).

     Start a manual backup (optional destinationId; default the managed Krova Cloud Storage destination).
    Requires the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppBackupsResponse200 | PostSpacesSpaceIdAppsAppBackupsResponse400 | PostSpacesSpaceIdAppsAppBackupsResponse401 | PostSpacesSpaceIdAppsAppBackupsResponse403 | PostSpacesSpaceIdAppsAppBackupsResponse404 | PostSpacesSpaceIdAppsAppBackupsResponse409 | PostSpacesSpaceIdAppsAppBackupsResponse422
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
    PostSpacesSpaceIdAppsAppBackupsResponse200
    | PostSpacesSpaceIdAppsAppBackupsResponse400
    | PostSpacesSpaceIdAppsAppBackupsResponse401
    | PostSpacesSpaceIdAppsAppBackupsResponse403
    | PostSpacesSpaceIdAppsAppBackupsResponse404
    | PostSpacesSpaceIdAppsAppBackupsResponse409
    | PostSpacesSpaceIdAppsAppBackupsResponse422
]:
    """Start a manual backup (optional destinationId; default the managed Krova Cloud Storage destination).

     Start a manual backup (optional destinationId; default the managed Krova Cloud Storage destination).
    Requires the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppBackupsResponse200 | PostSpacesSpaceIdAppsAppBackupsResponse400 | PostSpacesSpaceIdAppsAppBackupsResponse401 | PostSpacesSpaceIdAppsAppBackupsResponse403 | PostSpacesSpaceIdAppsAppBackupsResponse404 | PostSpacesSpaceIdAppsAppBackupsResponse409 | PostSpacesSpaceIdAppsAppBackupsResponse422]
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
    PostSpacesSpaceIdAppsAppBackupsResponse200
    | PostSpacesSpaceIdAppsAppBackupsResponse400
    | PostSpacesSpaceIdAppsAppBackupsResponse401
    | PostSpacesSpaceIdAppsAppBackupsResponse403
    | PostSpacesSpaceIdAppsAppBackupsResponse404
    | PostSpacesSpaceIdAppsAppBackupsResponse409
    | PostSpacesSpaceIdAppsAppBackupsResponse422
    | None
):
    """Start a manual backup (optional destinationId; default the managed Krova Cloud Storage destination).

     Start a manual backup (optional destinationId; default the managed Krova Cloud Storage destination).
    Requires the `Backups` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppBackupsResponse200 | PostSpacesSpaceIdAppsAppBackupsResponse400 | PostSpacesSpaceIdAppsAppBackupsResponse401 | PostSpacesSpaceIdAppsAppBackupsResponse403 | PostSpacesSpaceIdAppsAppBackupsResponse404 | PostSpacesSpaceIdAppsAppBackupsResponse409 | PostSpacesSpaceIdAppsAppBackupsResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
