from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.put_spaces_space_id_apps_app_files_content_response_200 import (
    PutSpacesSpaceIdAppsAppFilesContentResponse200,
)
from ...models.put_spaces_space_id_apps_app_files_content_response_400 import (
    PutSpacesSpaceIdAppsAppFilesContentResponse400,
)
from ...models.put_spaces_space_id_apps_app_files_content_response_401 import (
    PutSpacesSpaceIdAppsAppFilesContentResponse401,
)
from ...models.put_spaces_space_id_apps_app_files_content_response_403 import (
    PutSpacesSpaceIdAppsAppFilesContentResponse403,
)
from ...models.put_spaces_space_id_apps_app_files_content_response_404 import (
    PutSpacesSpaceIdAppsAppFilesContentResponse404,
)
from ...models.put_spaces_space_id_apps_app_files_content_response_409 import (
    PutSpacesSpaceIdAppsAppFilesContentResponse409,
)
from ...models.put_spaces_space_id_apps_app_files_content_response_422 import (
    PutSpacesSpaceIdAppsAppFilesContentResponse422,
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
        "method": "put",
        "url": "/spaces/{space_id}/apps/{app}/files/content".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PutSpacesSpaceIdAppsAppFilesContentResponse200
    | PutSpacesSpaceIdAppsAppFilesContentResponse400
    | PutSpacesSpaceIdAppsAppFilesContentResponse401
    | PutSpacesSpaceIdAppsAppFilesContentResponse403
    | PutSpacesSpaceIdAppsAppFilesContentResponse404
    | PutSpacesSpaceIdAppsAppFilesContentResponse409
    | PutSpacesSpaceIdAppsAppFilesContentResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PutSpacesSpaceIdAppsAppFilesContentResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = PutSpacesSpaceIdAppsAppFilesContentResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = PutSpacesSpaceIdAppsAppFilesContentResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = PutSpacesSpaceIdAppsAppFilesContentResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PutSpacesSpaceIdAppsAppFilesContentResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = PutSpacesSpaceIdAppsAppFilesContentResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PutSpacesSpaceIdAppsAppFilesContentResponse422.from_dict(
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
    PutSpacesSpaceIdAppsAppFilesContentResponse200
    | PutSpacesSpaceIdAppsAppFilesContentResponse400
    | PutSpacesSpaceIdAppsAppFilesContentResponse401
    | PutSpacesSpaceIdAppsAppFilesContentResponse403
    | PutSpacesSpaceIdAppsAppFilesContentResponse404
    | PutSpacesSpaceIdAppsAppFilesContentResponse409
    | PutSpacesSpaceIdAppsAppFilesContentResponse422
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
    PutSpacesSpaceIdAppsAppFilesContentResponse200
    | PutSpacesSpaceIdAppsAppFilesContentResponse400
    | PutSpacesSpaceIdAppsAppFilesContentResponse401
    | PutSpacesSpaceIdAppsAppFilesContentResponse403
    | PutSpacesSpaceIdAppsAppFilesContentResponse404
    | PutSpacesSpaceIdAppsAppFilesContentResponse409
    | PutSpacesSpaceIdAppsAppFilesContentResponse422
]:
    """Write a text file.

     Write a text file. Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PutSpacesSpaceIdAppsAppFilesContentResponse200 | PutSpacesSpaceIdAppsAppFilesContentResponse400 | PutSpacesSpaceIdAppsAppFilesContentResponse401 | PutSpacesSpaceIdAppsAppFilesContentResponse403 | PutSpacesSpaceIdAppsAppFilesContentResponse404 | PutSpacesSpaceIdAppsAppFilesContentResponse409 | PutSpacesSpaceIdAppsAppFilesContentResponse422]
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
    PutSpacesSpaceIdAppsAppFilesContentResponse200
    | PutSpacesSpaceIdAppsAppFilesContentResponse400
    | PutSpacesSpaceIdAppsAppFilesContentResponse401
    | PutSpacesSpaceIdAppsAppFilesContentResponse403
    | PutSpacesSpaceIdAppsAppFilesContentResponse404
    | PutSpacesSpaceIdAppsAppFilesContentResponse409
    | PutSpacesSpaceIdAppsAppFilesContentResponse422
    | None
):
    """Write a text file.

     Write a text file. Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PutSpacesSpaceIdAppsAppFilesContentResponse200 | PutSpacesSpaceIdAppsAppFilesContentResponse400 | PutSpacesSpaceIdAppsAppFilesContentResponse401 | PutSpacesSpaceIdAppsAppFilesContentResponse403 | PutSpacesSpaceIdAppsAppFilesContentResponse404 | PutSpacesSpaceIdAppsAppFilesContentResponse409 | PutSpacesSpaceIdAppsAppFilesContentResponse422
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
    PutSpacesSpaceIdAppsAppFilesContentResponse200
    | PutSpacesSpaceIdAppsAppFilesContentResponse400
    | PutSpacesSpaceIdAppsAppFilesContentResponse401
    | PutSpacesSpaceIdAppsAppFilesContentResponse403
    | PutSpacesSpaceIdAppsAppFilesContentResponse404
    | PutSpacesSpaceIdAppsAppFilesContentResponse409
    | PutSpacesSpaceIdAppsAppFilesContentResponse422
]:
    """Write a text file.

     Write a text file. Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PutSpacesSpaceIdAppsAppFilesContentResponse200 | PutSpacesSpaceIdAppsAppFilesContentResponse400 | PutSpacesSpaceIdAppsAppFilesContentResponse401 | PutSpacesSpaceIdAppsAppFilesContentResponse403 | PutSpacesSpaceIdAppsAppFilesContentResponse404 | PutSpacesSpaceIdAppsAppFilesContentResponse409 | PutSpacesSpaceIdAppsAppFilesContentResponse422]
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
    PutSpacesSpaceIdAppsAppFilesContentResponse200
    | PutSpacesSpaceIdAppsAppFilesContentResponse400
    | PutSpacesSpaceIdAppsAppFilesContentResponse401
    | PutSpacesSpaceIdAppsAppFilesContentResponse403
    | PutSpacesSpaceIdAppsAppFilesContentResponse404
    | PutSpacesSpaceIdAppsAppFilesContentResponse409
    | PutSpacesSpaceIdAppsAppFilesContentResponse422
    | None
):
    """Write a text file.

     Write a text file. Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PutSpacesSpaceIdAppsAppFilesContentResponse200 | PutSpacesSpaceIdAppsAppFilesContentResponse400 | PutSpacesSpaceIdAppsAppFilesContentResponse401 | PutSpacesSpaceIdAppsAppFilesContentResponse403 | PutSpacesSpaceIdAppsAppFilesContentResponse404 | PutSpacesSpaceIdAppsAppFilesContentResponse409 | PutSpacesSpaceIdAppsAppFilesContentResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
