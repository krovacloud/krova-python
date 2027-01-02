from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_apps_app_access_token_body import (
    PostSpacesSpaceIdAppsAppAccessTokenBody,
)
from ...models.post_spaces_space_id_apps_app_access_token_response_200 import (
    PostSpacesSpaceIdAppsAppAccessTokenResponse200,
)
from ...models.post_spaces_space_id_apps_app_access_token_response_400 import (
    PostSpacesSpaceIdAppsAppAccessTokenResponse400,
)
from ...models.post_spaces_space_id_apps_app_access_token_response_401 import (
    PostSpacesSpaceIdAppsAppAccessTokenResponse401,
)
from ...models.post_spaces_space_id_apps_app_access_token_response_403 import (
    PostSpacesSpaceIdAppsAppAccessTokenResponse403,
)
from ...models.post_spaces_space_id_apps_app_access_token_response_404 import (
    PostSpacesSpaceIdAppsAppAccessTokenResponse404,
)
from ...models.post_spaces_space_id_apps_app_access_token_response_409 import (
    PostSpacesSpaceIdAppsAppAccessTokenResponse409,
)
from ...models.post_spaces_space_id_apps_app_access_token_response_422 import (
    PostSpacesSpaceIdAppsAppAccessTokenResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    *,
    body: PostSpacesSpaceIdAppsAppAccessTokenBody,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/apps/{app}/access-token".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdAppsAppAccessTokenResponse200
    | PostSpacesSpaceIdAppsAppAccessTokenResponse400
    | PostSpacesSpaceIdAppsAppAccessTokenResponse401
    | PostSpacesSpaceIdAppsAppAccessTokenResponse403
    | PostSpacesSpaceIdAppsAppAccessTokenResponse404
    | PostSpacesSpaceIdAppsAppAccessTokenResponse409
    | PostSpacesSpaceIdAppsAppAccessTokenResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdAppsAppAccessTokenResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = PostSpacesSpaceIdAppsAppAccessTokenResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = PostSpacesSpaceIdAppsAppAccessTokenResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdAppsAppAccessTokenResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PostSpacesSpaceIdAppsAppAccessTokenResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdAppsAppAccessTokenResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdAppsAppAccessTokenResponse422.from_dict(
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
    PostSpacesSpaceIdAppsAppAccessTokenResponse200
    | PostSpacesSpaceIdAppsAppAccessTokenResponse400
    | PostSpacesSpaceIdAppsAppAccessTokenResponse401
    | PostSpacesSpaceIdAppsAppAccessTokenResponse403
    | PostSpacesSpaceIdAppsAppAccessTokenResponse404
    | PostSpacesSpaceIdAppsAppAccessTokenResponse409
    | PostSpacesSpaceIdAppsAppAccessTokenResponse422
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
    body: PostSpacesSpaceIdAppsAppAccessTokenBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdAppsAppAccessTokenResponse200
    | PostSpacesSpaceIdAppsAppAccessTokenResponse400
    | PostSpacesSpaceIdAppsAppAccessTokenResponse401
    | PostSpacesSpaceIdAppsAppAccessTokenResponse403
    | PostSpacesSpaceIdAppsAppAccessTokenResponse404
    | PostSpacesSpaceIdAppsAppAccessTokenResponse409
    | PostSpacesSpaceIdAppsAppAccessTokenResponse422
]:
    """Mint a 5-minute terminal/files app token (scoped keys only; never MCP).

     Mint a 5-minute terminal/files app token (scoped keys only; never MCP). Requires the `Apps`
    permissions and the API key scope for each requested op: `apps:terminal` for `terminal`,
    `apps:files:read` for `files.read` and `apps:files:write` for `files.write`.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdAppsAppAccessTokenBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppAccessTokenResponse200 | PostSpacesSpaceIdAppsAppAccessTokenResponse400 | PostSpacesSpaceIdAppsAppAccessTokenResponse401 | PostSpacesSpaceIdAppsAppAccessTokenResponse403 | PostSpacesSpaceIdAppsAppAccessTokenResponse404 | PostSpacesSpaceIdAppsAppAccessTokenResponse409 | PostSpacesSpaceIdAppsAppAccessTokenResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        body=body,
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
    body: PostSpacesSpaceIdAppsAppAccessTokenBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdAppsAppAccessTokenResponse200
    | PostSpacesSpaceIdAppsAppAccessTokenResponse400
    | PostSpacesSpaceIdAppsAppAccessTokenResponse401
    | PostSpacesSpaceIdAppsAppAccessTokenResponse403
    | PostSpacesSpaceIdAppsAppAccessTokenResponse404
    | PostSpacesSpaceIdAppsAppAccessTokenResponse409
    | PostSpacesSpaceIdAppsAppAccessTokenResponse422
    | None
):
    """Mint a 5-minute terminal/files app token (scoped keys only; never MCP).

     Mint a 5-minute terminal/files app token (scoped keys only; never MCP). Requires the `Apps`
    permissions and the API key scope for each requested op: `apps:terminal` for `terminal`,
    `apps:files:read` for `files.read` and `apps:files:write` for `files.write`.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdAppsAppAccessTokenBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppAccessTokenResponse200 | PostSpacesSpaceIdAppsAppAccessTokenResponse400 | PostSpacesSpaceIdAppsAppAccessTokenResponse401 | PostSpacesSpaceIdAppsAppAccessTokenResponse403 | PostSpacesSpaceIdAppsAppAccessTokenResponse404 | PostSpacesSpaceIdAppsAppAccessTokenResponse409 | PostSpacesSpaceIdAppsAppAccessTokenResponse422
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        client=client,
        body=body,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdAppsAppAccessTokenBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdAppsAppAccessTokenResponse200
    | PostSpacesSpaceIdAppsAppAccessTokenResponse400
    | PostSpacesSpaceIdAppsAppAccessTokenResponse401
    | PostSpacesSpaceIdAppsAppAccessTokenResponse403
    | PostSpacesSpaceIdAppsAppAccessTokenResponse404
    | PostSpacesSpaceIdAppsAppAccessTokenResponse409
    | PostSpacesSpaceIdAppsAppAccessTokenResponse422
]:
    """Mint a 5-minute terminal/files app token (scoped keys only; never MCP).

     Mint a 5-minute terminal/files app token (scoped keys only; never MCP). Requires the `Apps`
    permissions and the API key scope for each requested op: `apps:terminal` for `terminal`,
    `apps:files:read` for `files.read` and `apps:files:write` for `files.write`.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdAppsAppAccessTokenBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppAccessTokenResponse200 | PostSpacesSpaceIdAppsAppAccessTokenResponse400 | PostSpacesSpaceIdAppsAppAccessTokenResponse401 | PostSpacesSpaceIdAppsAppAccessTokenResponse403 | PostSpacesSpaceIdAppsAppAccessTokenResponse404 | PostSpacesSpaceIdAppsAppAccessTokenResponse409 | PostSpacesSpaceIdAppsAppAccessTokenResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        body=body,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdAppsAppAccessTokenBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdAppsAppAccessTokenResponse200
    | PostSpacesSpaceIdAppsAppAccessTokenResponse400
    | PostSpacesSpaceIdAppsAppAccessTokenResponse401
    | PostSpacesSpaceIdAppsAppAccessTokenResponse403
    | PostSpacesSpaceIdAppsAppAccessTokenResponse404
    | PostSpacesSpaceIdAppsAppAccessTokenResponse409
    | PostSpacesSpaceIdAppsAppAccessTokenResponse422
    | None
):
    """Mint a 5-minute terminal/files app token (scoped keys only; never MCP).

     Mint a 5-minute terminal/files app token (scoped keys only; never MCP). Requires the `Apps`
    permissions and the API key scope for each requested op: `apps:terminal` for `terminal`,
    `apps:files:read` for `files.read` and `apps:files:write` for `files.write`.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdAppsAppAccessTokenBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppAccessTokenResponse200 | PostSpacesSpaceIdAppsAppAccessTokenResponse400 | PostSpacesSpaceIdAppsAppAccessTokenResponse401 | PostSpacesSpaceIdAppsAppAccessTokenResponse403 | PostSpacesSpaceIdAppsAppAccessTokenResponse404 | PostSpacesSpaceIdAppsAppAccessTokenResponse409 | PostSpacesSpaceIdAppsAppAccessTokenResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            body=body,
            idempotency_key=idempotency_key,
        )
    ).parsed
