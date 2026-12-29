from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_apps_app_files_rename_response_200 import (
    PostSpacesSpaceIdAppsAppFilesRenameResponse200,
)
from ...models.post_spaces_space_id_apps_app_files_rename_response_400 import (
    PostSpacesSpaceIdAppsAppFilesRenameResponse400,
)
from ...models.post_spaces_space_id_apps_app_files_rename_response_401 import (
    PostSpacesSpaceIdAppsAppFilesRenameResponse401,
)
from ...models.post_spaces_space_id_apps_app_files_rename_response_403 import (
    PostSpacesSpaceIdAppsAppFilesRenameResponse403,
)
from ...models.post_spaces_space_id_apps_app_files_rename_response_404 import (
    PostSpacesSpaceIdAppsAppFilesRenameResponse404,
)
from ...models.post_spaces_space_id_apps_app_files_rename_response_409 import (
    PostSpacesSpaceIdAppsAppFilesRenameResponse409,
)
from ...models.post_spaces_space_id_apps_app_files_rename_response_422 import (
    PostSpacesSpaceIdAppsAppFilesRenameResponse422,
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
        "url": "/spaces/{space_id}/apps/{app}/files/rename".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdAppsAppFilesRenameResponse200
    | PostSpacesSpaceIdAppsAppFilesRenameResponse400
    | PostSpacesSpaceIdAppsAppFilesRenameResponse401
    | PostSpacesSpaceIdAppsAppFilesRenameResponse403
    | PostSpacesSpaceIdAppsAppFilesRenameResponse404
    | PostSpacesSpaceIdAppsAppFilesRenameResponse409
    | PostSpacesSpaceIdAppsAppFilesRenameResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdAppsAppFilesRenameResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = PostSpacesSpaceIdAppsAppFilesRenameResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = PostSpacesSpaceIdAppsAppFilesRenameResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdAppsAppFilesRenameResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PostSpacesSpaceIdAppsAppFilesRenameResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdAppsAppFilesRenameResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdAppsAppFilesRenameResponse422.from_dict(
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
    PostSpacesSpaceIdAppsAppFilesRenameResponse200
    | PostSpacesSpaceIdAppsAppFilesRenameResponse400
    | PostSpacesSpaceIdAppsAppFilesRenameResponse401
    | PostSpacesSpaceIdAppsAppFilesRenameResponse403
    | PostSpacesSpaceIdAppsAppFilesRenameResponse404
    | PostSpacesSpaceIdAppsAppFilesRenameResponse409
    | PostSpacesSpaceIdAppsAppFilesRenameResponse422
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
    PostSpacesSpaceIdAppsAppFilesRenameResponse200
    | PostSpacesSpaceIdAppsAppFilesRenameResponse400
    | PostSpacesSpaceIdAppsAppFilesRenameResponse401
    | PostSpacesSpaceIdAppsAppFilesRenameResponse403
    | PostSpacesSpaceIdAppsAppFilesRenameResponse404
    | PostSpacesSpaceIdAppsAppFilesRenameResponse409
    | PostSpacesSpaceIdAppsAppFilesRenameResponse422
]:
    """Rename or move a file.

     Rename or move a file. Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppFilesRenameResponse200 | PostSpacesSpaceIdAppsAppFilesRenameResponse400 | PostSpacesSpaceIdAppsAppFilesRenameResponse401 | PostSpacesSpaceIdAppsAppFilesRenameResponse403 | PostSpacesSpaceIdAppsAppFilesRenameResponse404 | PostSpacesSpaceIdAppsAppFilesRenameResponse409 | PostSpacesSpaceIdAppsAppFilesRenameResponse422]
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
    PostSpacesSpaceIdAppsAppFilesRenameResponse200
    | PostSpacesSpaceIdAppsAppFilesRenameResponse400
    | PostSpacesSpaceIdAppsAppFilesRenameResponse401
    | PostSpacesSpaceIdAppsAppFilesRenameResponse403
    | PostSpacesSpaceIdAppsAppFilesRenameResponse404
    | PostSpacesSpaceIdAppsAppFilesRenameResponse409
    | PostSpacesSpaceIdAppsAppFilesRenameResponse422
    | None
):
    """Rename or move a file.

     Rename or move a file. Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppFilesRenameResponse200 | PostSpacesSpaceIdAppsAppFilesRenameResponse400 | PostSpacesSpaceIdAppsAppFilesRenameResponse401 | PostSpacesSpaceIdAppsAppFilesRenameResponse403 | PostSpacesSpaceIdAppsAppFilesRenameResponse404 | PostSpacesSpaceIdAppsAppFilesRenameResponse409 | PostSpacesSpaceIdAppsAppFilesRenameResponse422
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
    PostSpacesSpaceIdAppsAppFilesRenameResponse200
    | PostSpacesSpaceIdAppsAppFilesRenameResponse400
    | PostSpacesSpaceIdAppsAppFilesRenameResponse401
    | PostSpacesSpaceIdAppsAppFilesRenameResponse403
    | PostSpacesSpaceIdAppsAppFilesRenameResponse404
    | PostSpacesSpaceIdAppsAppFilesRenameResponse409
    | PostSpacesSpaceIdAppsAppFilesRenameResponse422
]:
    """Rename or move a file.

     Rename or move a file. Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppFilesRenameResponse200 | PostSpacesSpaceIdAppsAppFilesRenameResponse400 | PostSpacesSpaceIdAppsAppFilesRenameResponse401 | PostSpacesSpaceIdAppsAppFilesRenameResponse403 | PostSpacesSpaceIdAppsAppFilesRenameResponse404 | PostSpacesSpaceIdAppsAppFilesRenameResponse409 | PostSpacesSpaceIdAppsAppFilesRenameResponse422]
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
    PostSpacesSpaceIdAppsAppFilesRenameResponse200
    | PostSpacesSpaceIdAppsAppFilesRenameResponse400
    | PostSpacesSpaceIdAppsAppFilesRenameResponse401
    | PostSpacesSpaceIdAppsAppFilesRenameResponse403
    | PostSpacesSpaceIdAppsAppFilesRenameResponse404
    | PostSpacesSpaceIdAppsAppFilesRenameResponse409
    | PostSpacesSpaceIdAppsAppFilesRenameResponse422
    | None
):
    """Rename or move a file.

     Rename or move a file. Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppFilesRenameResponse200 | PostSpacesSpaceIdAppsAppFilesRenameResponse400 | PostSpacesSpaceIdAppsAppFilesRenameResponse401 | PostSpacesSpaceIdAppsAppFilesRenameResponse403 | PostSpacesSpaceIdAppsAppFilesRenameResponse404 | PostSpacesSpaceIdAppsAppFilesRenameResponse409 | PostSpacesSpaceIdAppsAppFilesRenameResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
