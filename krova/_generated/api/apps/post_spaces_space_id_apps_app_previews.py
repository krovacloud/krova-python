from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_apps_app_previews_body import (
    PostSpacesSpaceIdAppsAppPreviewsBody,
)
from ...models.post_spaces_space_id_apps_app_previews_response_200 import (
    PostSpacesSpaceIdAppsAppPreviewsResponse200,
)
from ...models.post_spaces_space_id_apps_app_previews_response_400 import (
    PostSpacesSpaceIdAppsAppPreviewsResponse400,
)
from ...models.post_spaces_space_id_apps_app_previews_response_401 import (
    PostSpacesSpaceIdAppsAppPreviewsResponse401,
)
from ...models.post_spaces_space_id_apps_app_previews_response_403 import (
    PostSpacesSpaceIdAppsAppPreviewsResponse403,
)
from ...models.post_spaces_space_id_apps_app_previews_response_404 import (
    PostSpacesSpaceIdAppsAppPreviewsResponse404,
)
from ...models.post_spaces_space_id_apps_app_previews_response_409 import (
    PostSpacesSpaceIdAppsAppPreviewsResponse409,
)
from ...models.post_spaces_space_id_apps_app_previews_response_422 import (
    PostSpacesSpaceIdAppsAppPreviewsResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    *,
    body: PostSpacesSpaceIdAppsAppPreviewsBody,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/apps/{app}/previews".format(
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
    PostSpacesSpaceIdAppsAppPreviewsResponse200
    | PostSpacesSpaceIdAppsAppPreviewsResponse400
    | PostSpacesSpaceIdAppsAppPreviewsResponse401
    | PostSpacesSpaceIdAppsAppPreviewsResponse403
    | PostSpacesSpaceIdAppsAppPreviewsResponse404
    | PostSpacesSpaceIdAppsAppPreviewsResponse409
    | PostSpacesSpaceIdAppsAppPreviewsResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdAppsAppPreviewsResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = PostSpacesSpaceIdAppsAppPreviewsResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = PostSpacesSpaceIdAppsAppPreviewsResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdAppsAppPreviewsResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PostSpacesSpaceIdAppsAppPreviewsResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdAppsAppPreviewsResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdAppsAppPreviewsResponse422.from_dict(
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
    PostSpacesSpaceIdAppsAppPreviewsResponse200
    | PostSpacesSpaceIdAppsAppPreviewsResponse400
    | PostSpacesSpaceIdAppsAppPreviewsResponse401
    | PostSpacesSpaceIdAppsAppPreviewsResponse403
    | PostSpacesSpaceIdAppsAppPreviewsResponse404
    | PostSpacesSpaceIdAppsAppPreviewsResponse409
    | PostSpacesSpaceIdAppsAppPreviewsResponse422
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
    body: PostSpacesSpaceIdAppsAppPreviewsBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdAppsAppPreviewsResponse200
    | PostSpacesSpaceIdAppsAppPreviewsResponse400
    | PostSpacesSpaceIdAppsAppPreviewsResponse401
    | PostSpacesSpaceIdAppsAppPreviewsResponse403
    | PostSpacesSpaceIdAppsAppPreviewsResponse404
    | PostSpacesSpaceIdAppsAppPreviewsResponse409
    | PostSpacesSpaceIdAppsAppPreviewsResponse422
]:
    r"""Create a preview deployment and its private link (link shown once).

     Create a preview from a branch, tag, commit (40-hex SHA), pull request (`refType: \"pr\"`, optional
    `commitSha`) or image tag (`image`, Docker-image base apps only). Pull request previews are keyed
    `pr:<number>` and idempotent by head SHA: the same SHA returns the live preview, a new SHA updates
    and redeploys it. Preview `env` overrides set/unset variables and secret/scope flags without
    exposing values, and persist across updates to the same preview. The link is shown once; rotate or
    revoke it through the link route. Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdAppsAppPreviewsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppPreviewsResponse200 | PostSpacesSpaceIdAppsAppPreviewsResponse400 | PostSpacesSpaceIdAppsAppPreviewsResponse401 | PostSpacesSpaceIdAppsAppPreviewsResponse403 | PostSpacesSpaceIdAppsAppPreviewsResponse404 | PostSpacesSpaceIdAppsAppPreviewsResponse409 | PostSpacesSpaceIdAppsAppPreviewsResponse422]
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
    body: PostSpacesSpaceIdAppsAppPreviewsBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdAppsAppPreviewsResponse200
    | PostSpacesSpaceIdAppsAppPreviewsResponse400
    | PostSpacesSpaceIdAppsAppPreviewsResponse401
    | PostSpacesSpaceIdAppsAppPreviewsResponse403
    | PostSpacesSpaceIdAppsAppPreviewsResponse404
    | PostSpacesSpaceIdAppsAppPreviewsResponse409
    | PostSpacesSpaceIdAppsAppPreviewsResponse422
    | None
):
    r"""Create a preview deployment and its private link (link shown once).

     Create a preview from a branch, tag, commit (40-hex SHA), pull request (`refType: \"pr\"`, optional
    `commitSha`) or image tag (`image`, Docker-image base apps only). Pull request previews are keyed
    `pr:<number>` and idempotent by head SHA: the same SHA returns the live preview, a new SHA updates
    and redeploys it. Preview `env` overrides set/unset variables and secret/scope flags without
    exposing values, and persist across updates to the same preview. The link is shown once; rotate or
    revoke it through the link route. Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdAppsAppPreviewsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppPreviewsResponse200 | PostSpacesSpaceIdAppsAppPreviewsResponse400 | PostSpacesSpaceIdAppsAppPreviewsResponse401 | PostSpacesSpaceIdAppsAppPreviewsResponse403 | PostSpacesSpaceIdAppsAppPreviewsResponse404 | PostSpacesSpaceIdAppsAppPreviewsResponse409 | PostSpacesSpaceIdAppsAppPreviewsResponse422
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
    body: PostSpacesSpaceIdAppsAppPreviewsBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdAppsAppPreviewsResponse200
    | PostSpacesSpaceIdAppsAppPreviewsResponse400
    | PostSpacesSpaceIdAppsAppPreviewsResponse401
    | PostSpacesSpaceIdAppsAppPreviewsResponse403
    | PostSpacesSpaceIdAppsAppPreviewsResponse404
    | PostSpacesSpaceIdAppsAppPreviewsResponse409
    | PostSpacesSpaceIdAppsAppPreviewsResponse422
]:
    r"""Create a preview deployment and its private link (link shown once).

     Create a preview from a branch, tag, commit (40-hex SHA), pull request (`refType: \"pr\"`, optional
    `commitSha`) or image tag (`image`, Docker-image base apps only). Pull request previews are keyed
    `pr:<number>` and idempotent by head SHA: the same SHA returns the live preview, a new SHA updates
    and redeploys it. Preview `env` overrides set/unset variables and secret/scope flags without
    exposing values, and persist across updates to the same preview. The link is shown once; rotate or
    revoke it through the link route. Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdAppsAppPreviewsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsAppPreviewsResponse200 | PostSpacesSpaceIdAppsAppPreviewsResponse400 | PostSpacesSpaceIdAppsAppPreviewsResponse401 | PostSpacesSpaceIdAppsAppPreviewsResponse403 | PostSpacesSpaceIdAppsAppPreviewsResponse404 | PostSpacesSpaceIdAppsAppPreviewsResponse409 | PostSpacesSpaceIdAppsAppPreviewsResponse422]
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
    body: PostSpacesSpaceIdAppsAppPreviewsBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdAppsAppPreviewsResponse200
    | PostSpacesSpaceIdAppsAppPreviewsResponse400
    | PostSpacesSpaceIdAppsAppPreviewsResponse401
    | PostSpacesSpaceIdAppsAppPreviewsResponse403
    | PostSpacesSpaceIdAppsAppPreviewsResponse404
    | PostSpacesSpaceIdAppsAppPreviewsResponse409
    | PostSpacesSpaceIdAppsAppPreviewsResponse422
    | None
):
    r"""Create a preview deployment and its private link (link shown once).

     Create a preview from a branch, tag, commit (40-hex SHA), pull request (`refType: \"pr\"`, optional
    `commitSha`) or image tag (`image`, Docker-image base apps only). Pull request previews are keyed
    `pr:<number>` and idempotent by head SHA: the same SHA returns the live preview, a new SHA updates
    and redeploys it. Preview `env` overrides set/unset variables and secret/scope flags without
    exposing values, and persist across updates to the same preview. The link is shown once; rotate or
    revoke it through the link route. Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdAppsAppPreviewsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsAppPreviewsResponse200 | PostSpacesSpaceIdAppsAppPreviewsResponse400 | PostSpacesSpaceIdAppsAppPreviewsResponse401 | PostSpacesSpaceIdAppsAppPreviewsResponse403 | PostSpacesSpaceIdAppsAppPreviewsResponse404 | PostSpacesSpaceIdAppsAppPreviewsResponse409 | PostSpacesSpaceIdAppsAppPreviewsResponse422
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
