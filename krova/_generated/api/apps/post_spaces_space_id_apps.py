from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_apps_body import PostSpacesSpaceIdAppsBody
from ...models.post_spaces_space_id_apps_response_200 import (
    PostSpacesSpaceIdAppsResponse200,
)
from ...models.post_spaces_space_id_apps_response_400 import (
    PostSpacesSpaceIdAppsResponse400,
)
from ...models.post_spaces_space_id_apps_response_401 import (
    PostSpacesSpaceIdAppsResponse401,
)
from ...models.post_spaces_space_id_apps_response_403 import (
    PostSpacesSpaceIdAppsResponse403,
)
from ...models.post_spaces_space_id_apps_response_404 import (
    PostSpacesSpaceIdAppsResponse404,
)
from ...models.post_spaces_space_id_apps_response_409 import (
    PostSpacesSpaceIdAppsResponse409,
)
from ...models.post_spaces_space_id_apps_response_422 import (
    PostSpacesSpaceIdAppsResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    *,
    body: PostSpacesSpaceIdAppsBody,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/apps".format(
            space_id=quote(str(space_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdAppsResponse200
    | PostSpacesSpaceIdAppsResponse400
    | PostSpacesSpaceIdAppsResponse401
    | PostSpacesSpaceIdAppsResponse403
    | PostSpacesSpaceIdAppsResponse404
    | PostSpacesSpaceIdAppsResponse409
    | PostSpacesSpaceIdAppsResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdAppsResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = PostSpacesSpaceIdAppsResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = PostSpacesSpaceIdAppsResponse401.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdAppsResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = PostSpacesSpaceIdAppsResponse404.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdAppsResponse409.from_dict(response.json())

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdAppsResponse422.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    PostSpacesSpaceIdAppsResponse200
    | PostSpacesSpaceIdAppsResponse400
    | PostSpacesSpaceIdAppsResponse401
    | PostSpacesSpaceIdAppsResponse403
    | PostSpacesSpaceIdAppsResponse404
    | PostSpacesSpaceIdAppsResponse409
    | PostSpacesSpaceIdAppsResponse422
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdAppsBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdAppsResponse200
    | PostSpacesSpaceIdAppsResponse400
    | PostSpacesSpaceIdAppsResponse401
    | PostSpacesSpaceIdAppsResponse403
    | PostSpacesSpaceIdAppsResponse404
    | PostSpacesSpaceIdAppsResponse409
    | PostSpacesSpaceIdAppsResponse422
]:
    r"""Create a draft app, compose stack or database (optional port).

     Create an app with a `git`, `image`, `compose` or uploaded-archive `drop` source. The `drop` source
    takes `archiveKey`, `filename`, `bytes`, `sha256` and optional `contentType` and `build` (archiveKey
    comes from the console upload flow; there is no public v1 presign upload route). Database apps use
    `kind: \"database\"` with `engine`; compose apps use `source.type: \"compose\"` or `compose` YAML.
    Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdAppsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsResponse200 | PostSpacesSpaceIdAppsResponse400 | PostSpacesSpaceIdAppsResponse401 | PostSpacesSpaceIdAppsResponse403 | PostSpacesSpaceIdAppsResponse404 | PostSpacesSpaceIdAppsResponse409 | PostSpacesSpaceIdAppsResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        body=body,
        idempotency_key=idempotency_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdAppsBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdAppsResponse200
    | PostSpacesSpaceIdAppsResponse400
    | PostSpacesSpaceIdAppsResponse401
    | PostSpacesSpaceIdAppsResponse403
    | PostSpacesSpaceIdAppsResponse404
    | PostSpacesSpaceIdAppsResponse409
    | PostSpacesSpaceIdAppsResponse422
    | None
):
    r"""Create a draft app, compose stack or database (optional port).

     Create an app with a `git`, `image`, `compose` or uploaded-archive `drop` source. The `drop` source
    takes `archiveKey`, `filename`, `bytes`, `sha256` and optional `contentType` and `build` (archiveKey
    comes from the console upload flow; there is no public v1 presign upload route). Database apps use
    `kind: \"database\"` with `engine`; compose apps use `source.type: \"compose\"` or `compose` YAML.
    Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdAppsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsResponse200 | PostSpacesSpaceIdAppsResponse400 | PostSpacesSpaceIdAppsResponse401 | PostSpacesSpaceIdAppsResponse403 | PostSpacesSpaceIdAppsResponse404 | PostSpacesSpaceIdAppsResponse409 | PostSpacesSpaceIdAppsResponse422
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
        body=body,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdAppsBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdAppsResponse200
    | PostSpacesSpaceIdAppsResponse400
    | PostSpacesSpaceIdAppsResponse401
    | PostSpacesSpaceIdAppsResponse403
    | PostSpacesSpaceIdAppsResponse404
    | PostSpacesSpaceIdAppsResponse409
    | PostSpacesSpaceIdAppsResponse422
]:
    r"""Create a draft app, compose stack or database (optional port).

     Create an app with a `git`, `image`, `compose` or uploaded-archive `drop` source. The `drop` source
    takes `archiveKey`, `filename`, `bytes`, `sha256` and optional `contentType` and `build` (archiveKey
    comes from the console upload flow; there is no public v1 presign upload route). Database apps use
    `kind: \"database\"` with `engine`; compose apps use `source.type: \"compose\"` or `compose` YAML.
    Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdAppsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdAppsResponse200 | PostSpacesSpaceIdAppsResponse400 | PostSpacesSpaceIdAppsResponse401 | PostSpacesSpaceIdAppsResponse403 | PostSpacesSpaceIdAppsResponse404 | PostSpacesSpaceIdAppsResponse409 | PostSpacesSpaceIdAppsResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        body=body,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdAppsBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdAppsResponse200
    | PostSpacesSpaceIdAppsResponse400
    | PostSpacesSpaceIdAppsResponse401
    | PostSpacesSpaceIdAppsResponse403
    | PostSpacesSpaceIdAppsResponse404
    | PostSpacesSpaceIdAppsResponse409
    | PostSpacesSpaceIdAppsResponse422
    | None
):
    r"""Create a draft app, compose stack or database (optional port).

     Create an app with a `git`, `image`, `compose` or uploaded-archive `drop` source. The `drop` source
    takes `archiveKey`, `filename`, `bytes`, `sha256` and optional `contentType` and `build` (archiveKey
    comes from the console upload flow; there is no public v1 presign upload route). Database apps use
    `kind: \"database\"` with `engine`; compose apps use `source.type: \"compose\"` or `compose` YAML.
    Requires the `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdAppsBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdAppsResponse200 | PostSpacesSpaceIdAppsResponse400 | PostSpacesSpaceIdAppsResponse401 | PostSpacesSpaceIdAppsResponse403 | PostSpacesSpaceIdAppsResponse404 | PostSpacesSpaceIdAppsResponse409 | PostSpacesSpaceIdAppsResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            body=body,
            idempotency_key=idempotency_key,
        )
    ).parsed
