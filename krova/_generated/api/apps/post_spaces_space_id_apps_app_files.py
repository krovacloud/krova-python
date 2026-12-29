from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_apps_app_files_response_200 import (
    PostSpacesSpaceIdAppsAppFilesResponse200,
)
from ...models.post_spaces_space_id_apps_app_files_response_400 import (
    PostSpacesSpaceIdAppsAppFilesResponse400,
)
from ...models.post_spaces_space_id_apps_app_files_response_401 import (
    PostSpacesSpaceIdAppsAppFilesResponse401,
)
from ...models.post_spaces_space_id_apps_app_files_response_403 import (
    PostSpacesSpaceIdAppsAppFilesResponse403,
)
from ...models.post_spaces_space_id_apps_app_files_response_404 import (
    PostSpacesSpaceIdAppsAppFilesResponse404,
)
from ...models.post_spaces_space_id_apps_app_files_response_409 import (
    PostSpacesSpaceIdAppsAppFilesResponse409,
)
from ...models.post_spaces_space_id_apps_app_files_response_422 import (
    PostSpacesSpaceIdAppsAppFilesResponse422,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    app: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/apps/{app}/files".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdAppsAppFilesResponse200
    | PostSpacesSpaceIdAppsAppFilesResponse400
    | PostSpacesSpaceIdAppsAppFilesResponse401
    | PostSpacesSpaceIdAppsAppFilesResponse403
    | PostSpacesSpaceIdAppsAppFilesResponse404
    | PostSpacesSpaceIdAppsAppFilesResponse409
    | PostSpacesSpaceIdAppsAppFilesResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdAppsAppFilesResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = PostSpacesSpaceIdAppsAppFilesResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = PostSpacesSpaceIdAppsAppFilesResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdAppsAppFilesResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PostSpacesSpaceIdAppsAppFilesResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdAppsAppFilesResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdAppsAppFilesResponse422.from_dict(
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
    PostSpacesSpaceIdAppsAppFilesResponse200
    | PostSpacesSpaceIdAppsAppFilesResponse400
    | PostSpacesSpaceIdAppsAppFilesResponse401
    | PostSpacesSpaceIdAppsAppFilesResponse403
    | PostSpacesSpaceIdAppsAppFilesResponse404
    | PostSpacesSpaceIdAppsAppFilesResponse409
    | PostSpacesSpaceIdAppsAppFilesResponse422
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
) -> Response[
    PostSpacesSpaceIdAppsAppFilesResponse200
    | PostSpacesSpaceIdAppsAppFilesResponse400
    | PostSpacesSpaceIdAppsAppFilesResponse401
    | PostSpacesSpaceIdAppsAppFilesResponse403
    | PostSpacesSpaceIdAppsAppFilesResponse404
    | PostSpacesSpaceIdAppsAppFilesResponse409
    | PostSpacesSpaceIdAppsAppFilesResponse422
]:
    """Upload a file (multipart).

     Upload a file (multipart). Requires the `Apps` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppFilesResponse200 | PostSpacesSpaceIdAppsAppFilesResponse400 | PostSpacesSpaceIdAppsAppFilesResponse401 | PostSpacesSpaceIdAppsAppFilesResponse403 | PostSpacesSpaceIdAppsAppFilesResponse404 | PostSpacesSpaceIdAppsAppFilesResponse409 | PostSpacesSpaceIdAppsAppFilesResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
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
) -> (
    PostSpacesSpaceIdAppsAppFilesResponse200
    | PostSpacesSpaceIdAppsAppFilesResponse400
    | PostSpacesSpaceIdAppsAppFilesResponse401
    | PostSpacesSpaceIdAppsAppFilesResponse403
    | PostSpacesSpaceIdAppsAppFilesResponse404
    | PostSpacesSpaceIdAppsAppFilesResponse409
    | PostSpacesSpaceIdAppsAppFilesResponse422
    | None
):
    """Upload a file (multipart).

     Upload a file (multipart). Requires the `Apps` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppFilesResponse200 | PostSpacesSpaceIdAppsAppFilesResponse400 | PostSpacesSpaceIdAppsAppFilesResponse401 | PostSpacesSpaceIdAppsAppFilesResponse403 | PostSpacesSpaceIdAppsAppFilesResponse404 | PostSpacesSpaceIdAppsAppFilesResponse409 | PostSpacesSpaceIdAppsAppFilesResponse422
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        client=client,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    PostSpacesSpaceIdAppsAppFilesResponse200
    | PostSpacesSpaceIdAppsAppFilesResponse400
    | PostSpacesSpaceIdAppsAppFilesResponse401
    | PostSpacesSpaceIdAppsAppFilesResponse403
    | PostSpacesSpaceIdAppsAppFilesResponse404
    | PostSpacesSpaceIdAppsAppFilesResponse409
    | PostSpacesSpaceIdAppsAppFilesResponse422
]:
    """Upload a file (multipart).

     Upload a file (multipart). Requires the `Apps` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppFilesResponse200 | PostSpacesSpaceIdAppsAppFilesResponse400 | PostSpacesSpaceIdAppsAppFilesResponse401 | PostSpacesSpaceIdAppsAppFilesResponse403 | PostSpacesSpaceIdAppsAppFilesResponse404 | PostSpacesSpaceIdAppsAppFilesResponse409 | PostSpacesSpaceIdAppsAppFilesResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    PostSpacesSpaceIdAppsAppFilesResponse200
    | PostSpacesSpaceIdAppsAppFilesResponse400
    | PostSpacesSpaceIdAppsAppFilesResponse401
    | PostSpacesSpaceIdAppsAppFilesResponse403
    | PostSpacesSpaceIdAppsAppFilesResponse404
    | PostSpacesSpaceIdAppsAppFilesResponse409
    | PostSpacesSpaceIdAppsAppFilesResponse422
    | None
):
    """Upload a file (multipart).

     Upload a file (multipart). Requires the `Apps` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppFilesResponse200 | PostSpacesSpaceIdAppsAppFilesResponse400 | PostSpacesSpaceIdAppsAppFilesResponse401 | PostSpacesSpaceIdAppsAppFilesResponse403 | PostSpacesSpaceIdAppsAppFilesResponse404 | PostSpacesSpaceIdAppsAppFilesResponse409 | PostSpacesSpaceIdAppsAppFilesResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
        )
    ).parsed
