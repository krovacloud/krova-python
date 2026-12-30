from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_apps_app_mounts_response_200 import (
    PostSpacesSpaceIdAppsAppMountsResponse200,
)
from ...models.post_spaces_space_id_apps_app_mounts_response_400 import (
    PostSpacesSpaceIdAppsAppMountsResponse400,
)
from ...models.post_spaces_space_id_apps_app_mounts_response_401 import (
    PostSpacesSpaceIdAppsAppMountsResponse401,
)
from ...models.post_spaces_space_id_apps_app_mounts_response_403 import (
    PostSpacesSpaceIdAppsAppMountsResponse403,
)
from ...models.post_spaces_space_id_apps_app_mounts_response_404 import (
    PostSpacesSpaceIdAppsAppMountsResponse404,
)
from ...models.post_spaces_space_id_apps_app_mounts_response_409 import (
    PostSpacesSpaceIdAppsAppMountsResponse409,
)
from ...models.post_spaces_space_id_apps_app_mounts_response_422 import (
    PostSpacesSpaceIdAppsAppMountsResponse422,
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
        "url": "/spaces/{space_id}/apps/{app}/mounts".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdAppsAppMountsResponse200
    | PostSpacesSpaceIdAppsAppMountsResponse400
    | PostSpacesSpaceIdAppsAppMountsResponse401
    | PostSpacesSpaceIdAppsAppMountsResponse403
    | PostSpacesSpaceIdAppsAppMountsResponse404
    | PostSpacesSpaceIdAppsAppMountsResponse409
    | PostSpacesSpaceIdAppsAppMountsResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdAppsAppMountsResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = PostSpacesSpaceIdAppsAppMountsResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = PostSpacesSpaceIdAppsAppMountsResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdAppsAppMountsResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PostSpacesSpaceIdAppsAppMountsResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdAppsAppMountsResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdAppsAppMountsResponse422.from_dict(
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
    PostSpacesSpaceIdAppsAppMountsResponse200
    | PostSpacesSpaceIdAppsAppMountsResponse400
    | PostSpacesSpaceIdAppsAppMountsResponse401
    | PostSpacesSpaceIdAppsAppMountsResponse403
    | PostSpacesSpaceIdAppsAppMountsResponse404
    | PostSpacesSpaceIdAppsAppMountsResponse409
    | PostSpacesSpaceIdAppsAppMountsResponse422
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
    PostSpacesSpaceIdAppsAppMountsResponse200
    | PostSpacesSpaceIdAppsAppMountsResponse400
    | PostSpacesSpaceIdAppsAppMountsResponse401
    | PostSpacesSpaceIdAppsAppMountsResponse403
    | PostSpacesSpaceIdAppsAppMountsResponse404
    | PostSpacesSpaceIdAppsAppMountsResponse409
    | PostSpacesSpaceIdAppsAppMountsResponse422
]:
    """Add an app mount (applies on next deploy).

     Add an app mount (applies on next deploy). Requires the `Apps` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppMountsResponse200 | PostSpacesSpaceIdAppsAppMountsResponse400 | PostSpacesSpaceIdAppsAppMountsResponse401 | PostSpacesSpaceIdAppsAppMountsResponse403 | PostSpacesSpaceIdAppsAppMountsResponse404 | PostSpacesSpaceIdAppsAppMountsResponse409 | PostSpacesSpaceIdAppsAppMountsResponse422]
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
    PostSpacesSpaceIdAppsAppMountsResponse200
    | PostSpacesSpaceIdAppsAppMountsResponse400
    | PostSpacesSpaceIdAppsAppMountsResponse401
    | PostSpacesSpaceIdAppsAppMountsResponse403
    | PostSpacesSpaceIdAppsAppMountsResponse404
    | PostSpacesSpaceIdAppsAppMountsResponse409
    | PostSpacesSpaceIdAppsAppMountsResponse422
    | None
):
    """Add an app mount (applies on next deploy).

     Add an app mount (applies on next deploy). Requires the `Apps` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppMountsResponse200 | PostSpacesSpaceIdAppsAppMountsResponse400 | PostSpacesSpaceIdAppsAppMountsResponse401 | PostSpacesSpaceIdAppsAppMountsResponse403 | PostSpacesSpaceIdAppsAppMountsResponse404 | PostSpacesSpaceIdAppsAppMountsResponse409 | PostSpacesSpaceIdAppsAppMountsResponse422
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
    PostSpacesSpaceIdAppsAppMountsResponse200
    | PostSpacesSpaceIdAppsAppMountsResponse400
    | PostSpacesSpaceIdAppsAppMountsResponse401
    | PostSpacesSpaceIdAppsAppMountsResponse403
    | PostSpacesSpaceIdAppsAppMountsResponse404
    | PostSpacesSpaceIdAppsAppMountsResponse409
    | PostSpacesSpaceIdAppsAppMountsResponse422
]:
    """Add an app mount (applies on next deploy).

     Add an app mount (applies on next deploy). Requires the `Apps` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppMountsResponse200 | PostSpacesSpaceIdAppsAppMountsResponse400 | PostSpacesSpaceIdAppsAppMountsResponse401 | PostSpacesSpaceIdAppsAppMountsResponse403 | PostSpacesSpaceIdAppsAppMountsResponse404 | PostSpacesSpaceIdAppsAppMountsResponse409 | PostSpacesSpaceIdAppsAppMountsResponse422]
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
    PostSpacesSpaceIdAppsAppMountsResponse200
    | PostSpacesSpaceIdAppsAppMountsResponse400
    | PostSpacesSpaceIdAppsAppMountsResponse401
    | PostSpacesSpaceIdAppsAppMountsResponse403
    | PostSpacesSpaceIdAppsAppMountsResponse404
    | PostSpacesSpaceIdAppsAppMountsResponse409
    | PostSpacesSpaceIdAppsAppMountsResponse422
    | None
):
    """Add an app mount (applies on next deploy).

     Add an app mount (applies on next deploy). Requires the `Apps` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppMountsResponse200 | PostSpacesSpaceIdAppsAppMountsResponse400 | PostSpacesSpaceIdAppsAppMountsResponse401 | PostSpacesSpaceIdAppsAppMountsResponse403 | PostSpacesSpaceIdAppsAppMountsResponse404 | PostSpacesSpaceIdAppsAppMountsResponse409 | PostSpacesSpaceIdAppsAppMountsResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
