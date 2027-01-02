from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_apps_app_rotate_password_response_200 import (
    PostSpacesSpaceIdAppsAppRotatePasswordResponse200,
)
from ...models.post_spaces_space_id_apps_app_rotate_password_response_400 import (
    PostSpacesSpaceIdAppsAppRotatePasswordResponse400,
)
from ...models.post_spaces_space_id_apps_app_rotate_password_response_401 import (
    PostSpacesSpaceIdAppsAppRotatePasswordResponse401,
)
from ...models.post_spaces_space_id_apps_app_rotate_password_response_403 import (
    PostSpacesSpaceIdAppsAppRotatePasswordResponse403,
)
from ...models.post_spaces_space_id_apps_app_rotate_password_response_404 import (
    PostSpacesSpaceIdAppsAppRotatePasswordResponse404,
)
from ...models.post_spaces_space_id_apps_app_rotate_password_response_409 import (
    PostSpacesSpaceIdAppsAppRotatePasswordResponse409,
)
from ...models.post_spaces_space_id_apps_app_rotate_password_response_422 import (
    PostSpacesSpaceIdAppsAppRotatePasswordResponse422,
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
        "url": "/spaces/{space_id}/apps/{app}/rotate-password".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdAppsAppRotatePasswordResponse200
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse400
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse401
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse403
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse404
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse409
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdAppsAppRotatePasswordResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = PostSpacesSpaceIdAppsAppRotatePasswordResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = PostSpacesSpaceIdAppsAppRotatePasswordResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdAppsAppRotatePasswordResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PostSpacesSpaceIdAppsAppRotatePasswordResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdAppsAppRotatePasswordResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdAppsAppRotatePasswordResponse422.from_dict(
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
    PostSpacesSpaceIdAppsAppRotatePasswordResponse200
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse400
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse401
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse403
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse404
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse409
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse422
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
    PostSpacesSpaceIdAppsAppRotatePasswordResponse200
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse400
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse401
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse403
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse404
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse409
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse422
]:
    """Rotate the database password (confirm: true; session/OAuth only).

     Rotate the database password (confirm: true; session/OAuth only). Requires the `Apps` permissions
    and scope `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppRotatePasswordResponse200 | PostSpacesSpaceIdAppsAppRotatePasswordResponse400 | PostSpacesSpaceIdAppsAppRotatePasswordResponse401 | PostSpacesSpaceIdAppsAppRotatePasswordResponse403 | PostSpacesSpaceIdAppsAppRotatePasswordResponse404 | PostSpacesSpaceIdAppsAppRotatePasswordResponse409 | PostSpacesSpaceIdAppsAppRotatePasswordResponse422]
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
    PostSpacesSpaceIdAppsAppRotatePasswordResponse200
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse400
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse401
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse403
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse404
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse409
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse422
    | None
):
    """Rotate the database password (confirm: true; session/OAuth only).

     Rotate the database password (confirm: true; session/OAuth only). Requires the `Apps` permissions
    and scope `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppRotatePasswordResponse200 | PostSpacesSpaceIdAppsAppRotatePasswordResponse400 | PostSpacesSpaceIdAppsAppRotatePasswordResponse401 | PostSpacesSpaceIdAppsAppRotatePasswordResponse403 | PostSpacesSpaceIdAppsAppRotatePasswordResponse404 | PostSpacesSpaceIdAppsAppRotatePasswordResponse409 | PostSpacesSpaceIdAppsAppRotatePasswordResponse422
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
    PostSpacesSpaceIdAppsAppRotatePasswordResponse200
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse400
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse401
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse403
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse404
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse409
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse422
]:
    """Rotate the database password (confirm: true; session/OAuth only).

     Rotate the database password (confirm: true; session/OAuth only). Requires the `Apps` permissions
    and scope `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppRotatePasswordResponse200 | PostSpacesSpaceIdAppsAppRotatePasswordResponse400 | PostSpacesSpaceIdAppsAppRotatePasswordResponse401 | PostSpacesSpaceIdAppsAppRotatePasswordResponse403 | PostSpacesSpaceIdAppsAppRotatePasswordResponse404 | PostSpacesSpaceIdAppsAppRotatePasswordResponse409 | PostSpacesSpaceIdAppsAppRotatePasswordResponse422]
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
    PostSpacesSpaceIdAppsAppRotatePasswordResponse200
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse400
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse401
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse403
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse404
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse409
    | PostSpacesSpaceIdAppsAppRotatePasswordResponse422
    | None
):
    """Rotate the database password (confirm: true; session/OAuth only).

     Rotate the database password (confirm: true; session/OAuth only). Requires the `Apps` permissions
    and scope `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppRotatePasswordResponse200 | PostSpacesSpaceIdAppsAppRotatePasswordResponse400 | PostSpacesSpaceIdAppsAppRotatePasswordResponse401 | PostSpacesSpaceIdAppsAppRotatePasswordResponse403 | PostSpacesSpaceIdAppsAppRotatePasswordResponse404 | PostSpacesSpaceIdAppsAppRotatePasswordResponse409 | PostSpacesSpaceIdAppsAppRotatePasswordResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
