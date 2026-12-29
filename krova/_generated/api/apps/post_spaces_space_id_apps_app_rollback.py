from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_apps_app_rollback_response_200 import (
    PostSpacesSpaceIdAppsAppRollbackResponse200,
)
from ...models.post_spaces_space_id_apps_app_rollback_response_400 import (
    PostSpacesSpaceIdAppsAppRollbackResponse400,
)
from ...models.post_spaces_space_id_apps_app_rollback_response_401 import (
    PostSpacesSpaceIdAppsAppRollbackResponse401,
)
from ...models.post_spaces_space_id_apps_app_rollback_response_403 import (
    PostSpacesSpaceIdAppsAppRollbackResponse403,
)
from ...models.post_spaces_space_id_apps_app_rollback_response_404 import (
    PostSpacesSpaceIdAppsAppRollbackResponse404,
)
from ...models.post_spaces_space_id_apps_app_rollback_response_409 import (
    PostSpacesSpaceIdAppsAppRollbackResponse409,
)
from ...models.post_spaces_space_id_apps_app_rollback_response_422 import (
    PostSpacesSpaceIdAppsAppRollbackResponse422,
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
        "url": "/spaces/{space_id}/apps/{app}/rollback".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdAppsAppRollbackResponse200
    | PostSpacesSpaceIdAppsAppRollbackResponse400
    | PostSpacesSpaceIdAppsAppRollbackResponse401
    | PostSpacesSpaceIdAppsAppRollbackResponse403
    | PostSpacesSpaceIdAppsAppRollbackResponse404
    | PostSpacesSpaceIdAppsAppRollbackResponse409
    | PostSpacesSpaceIdAppsAppRollbackResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdAppsAppRollbackResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = PostSpacesSpaceIdAppsAppRollbackResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = PostSpacesSpaceIdAppsAppRollbackResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdAppsAppRollbackResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PostSpacesSpaceIdAppsAppRollbackResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdAppsAppRollbackResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdAppsAppRollbackResponse422.from_dict(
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
    PostSpacesSpaceIdAppsAppRollbackResponse200
    | PostSpacesSpaceIdAppsAppRollbackResponse400
    | PostSpacesSpaceIdAppsAppRollbackResponse401
    | PostSpacesSpaceIdAppsAppRollbackResponse403
    | PostSpacesSpaceIdAppsAppRollbackResponse404
    | PostSpacesSpaceIdAppsAppRollbackResponse409
    | PostSpacesSpaceIdAppsAppRollbackResponse422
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
    PostSpacesSpaceIdAppsAppRollbackResponse200
    | PostSpacesSpaceIdAppsAppRollbackResponse400
    | PostSpacesSpaceIdAppsAppRollbackResponse401
    | PostSpacesSpaceIdAppsAppRollbackResponse403
    | PostSpacesSpaceIdAppsAppRollbackResponse404
    | PostSpacesSpaceIdAppsAppRollbackResponse409
    | PostSpacesSpaceIdAppsAppRollbackResponse422
]:
    """Redeploy a prior succeeded deployment (confirm: true).

     Redeploy a prior succeeded deployment (confirm: true). Requires the `Apps` permissions and an API
    key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppRollbackResponse200 | PostSpacesSpaceIdAppsAppRollbackResponse400 | PostSpacesSpaceIdAppsAppRollbackResponse401 | PostSpacesSpaceIdAppsAppRollbackResponse403 | PostSpacesSpaceIdAppsAppRollbackResponse404 | PostSpacesSpaceIdAppsAppRollbackResponse409 | PostSpacesSpaceIdAppsAppRollbackResponse422]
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
    PostSpacesSpaceIdAppsAppRollbackResponse200
    | PostSpacesSpaceIdAppsAppRollbackResponse400
    | PostSpacesSpaceIdAppsAppRollbackResponse401
    | PostSpacesSpaceIdAppsAppRollbackResponse403
    | PostSpacesSpaceIdAppsAppRollbackResponse404
    | PostSpacesSpaceIdAppsAppRollbackResponse409
    | PostSpacesSpaceIdAppsAppRollbackResponse422
    | None
):
    """Redeploy a prior succeeded deployment (confirm: true).

     Redeploy a prior succeeded deployment (confirm: true). Requires the `Apps` permissions and an API
    key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppRollbackResponse200 | PostSpacesSpaceIdAppsAppRollbackResponse400 | PostSpacesSpaceIdAppsAppRollbackResponse401 | PostSpacesSpaceIdAppsAppRollbackResponse403 | PostSpacesSpaceIdAppsAppRollbackResponse404 | PostSpacesSpaceIdAppsAppRollbackResponse409 | PostSpacesSpaceIdAppsAppRollbackResponse422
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
    PostSpacesSpaceIdAppsAppRollbackResponse200
    | PostSpacesSpaceIdAppsAppRollbackResponse400
    | PostSpacesSpaceIdAppsAppRollbackResponse401
    | PostSpacesSpaceIdAppsAppRollbackResponse403
    | PostSpacesSpaceIdAppsAppRollbackResponse404
    | PostSpacesSpaceIdAppsAppRollbackResponse409
    | PostSpacesSpaceIdAppsAppRollbackResponse422
]:
    """Redeploy a prior succeeded deployment (confirm: true).

     Redeploy a prior succeeded deployment (confirm: true). Requires the `Apps` permissions and an API
    key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppRollbackResponse200 | PostSpacesSpaceIdAppsAppRollbackResponse400 | PostSpacesSpaceIdAppsAppRollbackResponse401 | PostSpacesSpaceIdAppsAppRollbackResponse403 | PostSpacesSpaceIdAppsAppRollbackResponse404 | PostSpacesSpaceIdAppsAppRollbackResponse409 | PostSpacesSpaceIdAppsAppRollbackResponse422]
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
    PostSpacesSpaceIdAppsAppRollbackResponse200
    | PostSpacesSpaceIdAppsAppRollbackResponse400
    | PostSpacesSpaceIdAppsAppRollbackResponse401
    | PostSpacesSpaceIdAppsAppRollbackResponse403
    | PostSpacesSpaceIdAppsAppRollbackResponse404
    | PostSpacesSpaceIdAppsAppRollbackResponse409
    | PostSpacesSpaceIdAppsAppRollbackResponse422
    | None
):
    """Redeploy a prior succeeded deployment (confirm: true).

     Redeploy a prior succeeded deployment (confirm: true). Requires the `Apps` permissions and an API
    key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppRollbackResponse200 | PostSpacesSpaceIdAppsAppRollbackResponse400 | PostSpacesSpaceIdAppsAppRollbackResponse401 | PostSpacesSpaceIdAppsAppRollbackResponse403 | PostSpacesSpaceIdAppsAppRollbackResponse404 | PostSpacesSpaceIdAppsAppRollbackResponse409 | PostSpacesSpaceIdAppsAppRollbackResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
