from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_cube_update_response_200 import (
    PostSpacesSpaceIdCubeUpdateResponse200,
)
from ...models.post_spaces_space_id_cube_update_response_400 import (
    PostSpacesSpaceIdCubeUpdateResponse400,
)
from ...models.post_spaces_space_id_cube_update_response_401 import (
    PostSpacesSpaceIdCubeUpdateResponse401,
)
from ...models.post_spaces_space_id_cube_update_response_403 import (
    PostSpacesSpaceIdCubeUpdateResponse403,
)
from ...models.post_spaces_space_id_cube_update_response_404 import (
    PostSpacesSpaceIdCubeUpdateResponse404,
)
from ...models.post_spaces_space_id_cube_update_response_409 import (
    PostSpacesSpaceIdCubeUpdateResponse409,
)
from ...models.post_spaces_space_id_cube_update_response_422 import (
    PostSpacesSpaceIdCubeUpdateResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/cube/update".format(
            space_id=quote(str(space_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdCubeUpdateResponse200
    | PostSpacesSpaceIdCubeUpdateResponse400
    | PostSpacesSpaceIdCubeUpdateResponse401
    | PostSpacesSpaceIdCubeUpdateResponse403
    | PostSpacesSpaceIdCubeUpdateResponse404
    | PostSpacesSpaceIdCubeUpdateResponse409
    | PostSpacesSpaceIdCubeUpdateResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdCubeUpdateResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = PostSpacesSpaceIdCubeUpdateResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = PostSpacesSpaceIdCubeUpdateResponse401.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdCubeUpdateResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = PostSpacesSpaceIdCubeUpdateResponse404.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdCubeUpdateResponse409.from_dict(response.json())

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdCubeUpdateResponse422.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    PostSpacesSpaceIdCubeUpdateResponse200
    | PostSpacesSpaceIdCubeUpdateResponse400
    | PostSpacesSpaceIdCubeUpdateResponse401
    | PostSpacesSpaceIdCubeUpdateResponse403
    | PostSpacesSpaceIdCubeUpdateResponse404
    | PostSpacesSpaceIdCubeUpdateResponse409
    | PostSpacesSpaceIdCubeUpdateResponse422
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
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdCubeUpdateResponse200
    | PostSpacesSpaceIdCubeUpdateResponse400
    | PostSpacesSpaceIdCubeUpdateResponse401
    | PostSpacesSpaceIdCubeUpdateResponse403
    | PostSpacesSpaceIdCubeUpdateResponse404
    | PostSpacesSpaceIdCubeUpdateResponse409
    | PostSpacesSpaceIdCubeUpdateResponse422
]:
    """Apply a platform update now (confirm: true; session/OAuth only).

     Apply a platform update now (confirm: true; session/OAuth only). Requires the `Cube` permissions and
    scope `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdCubeUpdateResponse200 | PostSpacesSpaceIdCubeUpdateResponse400 | PostSpacesSpaceIdCubeUpdateResponse401 | PostSpacesSpaceIdCubeUpdateResponse403 | PostSpacesSpaceIdCubeUpdateResponse404 | PostSpacesSpaceIdCubeUpdateResponse409 | PostSpacesSpaceIdCubeUpdateResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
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
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdCubeUpdateResponse200
    | PostSpacesSpaceIdCubeUpdateResponse400
    | PostSpacesSpaceIdCubeUpdateResponse401
    | PostSpacesSpaceIdCubeUpdateResponse403
    | PostSpacesSpaceIdCubeUpdateResponse404
    | PostSpacesSpaceIdCubeUpdateResponse409
    | PostSpacesSpaceIdCubeUpdateResponse422
    | None
):
    """Apply a platform update now (confirm: true; session/OAuth only).

     Apply a platform update now (confirm: true; session/OAuth only). Requires the `Cube` permissions and
    scope `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdCubeUpdateResponse200 | PostSpacesSpaceIdCubeUpdateResponse400 | PostSpacesSpaceIdCubeUpdateResponse401 | PostSpacesSpaceIdCubeUpdateResponse403 | PostSpacesSpaceIdCubeUpdateResponse404 | PostSpacesSpaceIdCubeUpdateResponse409 | PostSpacesSpaceIdCubeUpdateResponse422
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdCubeUpdateResponse200
    | PostSpacesSpaceIdCubeUpdateResponse400
    | PostSpacesSpaceIdCubeUpdateResponse401
    | PostSpacesSpaceIdCubeUpdateResponse403
    | PostSpacesSpaceIdCubeUpdateResponse404
    | PostSpacesSpaceIdCubeUpdateResponse409
    | PostSpacesSpaceIdCubeUpdateResponse422
]:
    """Apply a platform update now (confirm: true; session/OAuth only).

     Apply a platform update now (confirm: true; session/OAuth only). Requires the `Cube` permissions and
    scope `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdCubeUpdateResponse200 | PostSpacesSpaceIdCubeUpdateResponse400 | PostSpacesSpaceIdCubeUpdateResponse401 | PostSpacesSpaceIdCubeUpdateResponse403 | PostSpacesSpaceIdCubeUpdateResponse404 | PostSpacesSpaceIdCubeUpdateResponse409 | PostSpacesSpaceIdCubeUpdateResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdCubeUpdateResponse200
    | PostSpacesSpaceIdCubeUpdateResponse400
    | PostSpacesSpaceIdCubeUpdateResponse401
    | PostSpacesSpaceIdCubeUpdateResponse403
    | PostSpacesSpaceIdCubeUpdateResponse404
    | PostSpacesSpaceIdCubeUpdateResponse409
    | PostSpacesSpaceIdCubeUpdateResponse422
    | None
):
    """Apply a platform update now (confirm: true; session/OAuth only).

     Apply a platform update now (confirm: true; session/OAuth only). Requires the `Cube` permissions and
    scope `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdCubeUpdateResponse200 | PostSpacesSpaceIdCubeUpdateResponse400 | PostSpacesSpaceIdCubeUpdateResponse401 | PostSpacesSpaceIdCubeUpdateResponse403 | PostSpacesSpaceIdCubeUpdateResponse404 | PostSpacesSpaceIdCubeUpdateResponse409 | PostSpacesSpaceIdCubeUpdateResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
