from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.delete_spaces_space_id_apps_app_response_200 import (
    DeleteSpacesSpaceIdAppsAppResponse200,
)
from ...models.delete_spaces_space_id_apps_app_response_400 import (
    DeleteSpacesSpaceIdAppsAppResponse400,
)
from ...models.delete_spaces_space_id_apps_app_response_401 import (
    DeleteSpacesSpaceIdAppsAppResponse401,
)
from ...models.delete_spaces_space_id_apps_app_response_403 import (
    DeleteSpacesSpaceIdAppsAppResponse403,
)
from ...models.delete_spaces_space_id_apps_app_response_404 import (
    DeleteSpacesSpaceIdAppsAppResponse404,
)
from ...models.delete_spaces_space_id_apps_app_response_409 import (
    DeleteSpacesSpaceIdAppsAppResponse409,
)
from ...models.delete_spaces_space_id_apps_app_response_422 import (
    DeleteSpacesSpaceIdAppsAppResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    *,
    force: bool | Unset = False,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    params: dict[str, Any] = {}

    params["force"] = force

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/spaces/{space_id}/apps/{app}".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
        "params": params,
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    DeleteSpacesSpaceIdAppsAppResponse200
    | DeleteSpacesSpaceIdAppsAppResponse400
    | DeleteSpacesSpaceIdAppsAppResponse401
    | DeleteSpacesSpaceIdAppsAppResponse403
    | DeleteSpacesSpaceIdAppsAppResponse404
    | DeleteSpacesSpaceIdAppsAppResponse409
    | DeleteSpacesSpaceIdAppsAppResponse422
    | None
):
    if response.status_code == 200:
        response_200 = DeleteSpacesSpaceIdAppsAppResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = DeleteSpacesSpaceIdAppsAppResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = DeleteSpacesSpaceIdAppsAppResponse401.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = DeleteSpacesSpaceIdAppsAppResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = DeleteSpacesSpaceIdAppsAppResponse404.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = DeleteSpacesSpaceIdAppsAppResponse409.from_dict(response.json())

        return response_409

    if response.status_code == 422:
        response_422 = DeleteSpacesSpaceIdAppsAppResponse422.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    DeleteSpacesSpaceIdAppsAppResponse200
    | DeleteSpacesSpaceIdAppsAppResponse400
    | DeleteSpacesSpaceIdAppsAppResponse401
    | DeleteSpacesSpaceIdAppsAppResponse403
    | DeleteSpacesSpaceIdAppsAppResponse404
    | DeleteSpacesSpaceIdAppsAppResponse409
    | DeleteSpacesSpaceIdAppsAppResponse422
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
    force: bool | Unset = False,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsAppResponse200
    | DeleteSpacesSpaceIdAppsAppResponse400
    | DeleteSpacesSpaceIdAppsAppResponse401
    | DeleteSpacesSpaceIdAppsAppResponse403
    | DeleteSpacesSpaceIdAppsAppResponse404
    | DeleteSpacesSpaceIdAppsAppResponse409
    | DeleteSpacesSpaceIdAppsAppResponse422
]:
    """Delete app (typed confirm = app name).

     Delete app (typed confirm = app name). Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        force (bool | Unset):  Default: False.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsAppResponse200 | DeleteSpacesSpaceIdAppsAppResponse400 | DeleteSpacesSpaceIdAppsAppResponse401 | DeleteSpacesSpaceIdAppsAppResponse403 | DeleteSpacesSpaceIdAppsAppResponse404 | DeleteSpacesSpaceIdAppsAppResponse409 | DeleteSpacesSpaceIdAppsAppResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        force=force,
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
    force: bool | Unset = False,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsAppResponse200
    | DeleteSpacesSpaceIdAppsAppResponse400
    | DeleteSpacesSpaceIdAppsAppResponse401
    | DeleteSpacesSpaceIdAppsAppResponse403
    | DeleteSpacesSpaceIdAppsAppResponse404
    | DeleteSpacesSpaceIdAppsAppResponse409
    | DeleteSpacesSpaceIdAppsAppResponse422
    | None
):
    """Delete app (typed confirm = app name).

     Delete app (typed confirm = app name). Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        force (bool | Unset):  Default: False.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsAppResponse200 | DeleteSpacesSpaceIdAppsAppResponse400 | DeleteSpacesSpaceIdAppsAppResponse401 | DeleteSpacesSpaceIdAppsAppResponse403 | DeleteSpacesSpaceIdAppsAppResponse404 | DeleteSpacesSpaceIdAppsAppResponse409 | DeleteSpacesSpaceIdAppsAppResponse422
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        client=client,
        force=force,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    force: bool | Unset = False,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsAppResponse200
    | DeleteSpacesSpaceIdAppsAppResponse400
    | DeleteSpacesSpaceIdAppsAppResponse401
    | DeleteSpacesSpaceIdAppsAppResponse403
    | DeleteSpacesSpaceIdAppsAppResponse404
    | DeleteSpacesSpaceIdAppsAppResponse409
    | DeleteSpacesSpaceIdAppsAppResponse422
]:
    """Delete app (typed confirm = app name).

     Delete app (typed confirm = app name). Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        force (bool | Unset):  Default: False.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsAppResponse200 | DeleteSpacesSpaceIdAppsAppResponse400 | DeleteSpacesSpaceIdAppsAppResponse401 | DeleteSpacesSpaceIdAppsAppResponse403 | DeleteSpacesSpaceIdAppsAppResponse404 | DeleteSpacesSpaceIdAppsAppResponse409 | DeleteSpacesSpaceIdAppsAppResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        force=force,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    force: bool | Unset = False,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsAppResponse200
    | DeleteSpacesSpaceIdAppsAppResponse400
    | DeleteSpacesSpaceIdAppsAppResponse401
    | DeleteSpacesSpaceIdAppsAppResponse403
    | DeleteSpacesSpaceIdAppsAppResponse404
    | DeleteSpacesSpaceIdAppsAppResponse409
    | DeleteSpacesSpaceIdAppsAppResponse422
    | None
):
    """Delete app (typed confirm = app name).

     Delete app (typed confirm = app name). Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        force (bool | Unset):  Default: False.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsAppResponse200 | DeleteSpacesSpaceIdAppsAppResponse400 | DeleteSpacesSpaceIdAppsAppResponse401 | DeleteSpacesSpaceIdAppsAppResponse403 | DeleteSpacesSpaceIdAppsAppResponse404 | DeleteSpacesSpaceIdAppsAppResponse409 | DeleteSpacesSpaceIdAppsAppResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            force=force,
            idempotency_key=idempotency_key,
        )
    ).parsed
