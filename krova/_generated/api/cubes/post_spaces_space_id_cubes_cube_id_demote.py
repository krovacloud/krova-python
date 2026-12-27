from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.post_spaces_space_id_cubes_cube_id_demote_response_200 import (
    PostSpacesSpaceIdCubesCubeIdDemoteResponse200,
)
from ...models.post_spaces_space_id_cubes_cube_id_demote_response_403 import (
    PostSpacesSpaceIdCubesCubeIdDemoteResponse403,
)
from ...models.post_spaces_space_id_cubes_cube_id_demote_response_409 import (
    PostSpacesSpaceIdCubesCubeIdDemoteResponse409,
)
from ...models.post_spaces_space_id_cubes_cube_id_demote_response_422 import (
    PostSpacesSpaceIdCubesCubeIdDemoteResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    cube_id: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/cubes/{cube_id}/demote".format(
            space_id=quote(str(space_id), safe=""),
            cube_id=quote(str(cube_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    Error
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse200
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse403
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse409
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdCubesCubeIdDemoteResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 401:
        response_401 = Error.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdCubesCubeIdDemoteResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdCubesCubeIdDemoteResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdCubesCubeIdDemoteResponse422.from_dict(
            response.json()
        )

        return response_422

    if response.status_code == 429:
        response_429 = Error.from_dict(response.json())

        return response_429

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    Error
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse200
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse403
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse409
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse422
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    Error
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse200
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse403
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse409
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse422
]:
    """Convert a Cube to a Sandbox at the end of its cycle

     Asks for a Cube with `billing: monthly` to move into the pool when its paid cycle ends, with no
    refund. It is refused now if the Cube is over the largest Sandbox (see `perCubeMaxCap` in GET
    /pricing) or the pool has no room, and the message names the dimension. It is checked again at the
    end of the cycle: if the pool has no room then, the Cube stays a Cube and renews. Needs
    `cube.manage`, `billing.manage` and `billing.view`, and writes an audit-log entry. A key limited to
    one Cube is refused with 403 `forbidden_cube_scoped_key`.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PostSpacesSpaceIdCubesCubeIdDemoteResponse200 | PostSpacesSpaceIdCubesCubeIdDemoteResponse403 | PostSpacesSpaceIdCubesCubeIdDemoteResponse409 | PostSpacesSpaceIdCubesCubeIdDemoteResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        cube_id=cube_id,
        idempotency_key=idempotency_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    Error
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse200
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse403
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse409
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse422
    | None
):
    """Convert a Cube to a Sandbox at the end of its cycle

     Asks for a Cube with `billing: monthly` to move into the pool when its paid cycle ends, with no
    refund. It is refused now if the Cube is over the largest Sandbox (see `perCubeMaxCap` in GET
    /pricing) or the pool has no room, and the message names the dimension. It is checked again at the
    end of the cycle: if the pool has no room then, the Cube stays a Cube and renews. Needs
    `cube.manage`, `billing.manage` and `billing.view`, and writes an audit-log entry. A key limited to
    one Cube is refused with 403 `forbidden_cube_scoped_key`.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PostSpacesSpaceIdCubesCubeIdDemoteResponse200 | PostSpacesSpaceIdCubesCubeIdDemoteResponse403 | PostSpacesSpaceIdCubesCubeIdDemoteResponse409 | PostSpacesSpaceIdCubesCubeIdDemoteResponse422
    """

    return sync_detailed(
        space_id=space_id,
        cube_id=cube_id,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    Error
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse200
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse403
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse409
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse422
]:
    """Convert a Cube to a Sandbox at the end of its cycle

     Asks for a Cube with `billing: monthly` to move into the pool when its paid cycle ends, with no
    refund. It is refused now if the Cube is over the largest Sandbox (see `perCubeMaxCap` in GET
    /pricing) or the pool has no room, and the message names the dimension. It is checked again at the
    end of the cycle: if the pool has no room then, the Cube stays a Cube and renews. Needs
    `cube.manage`, `billing.manage` and `billing.view`, and writes an audit-log entry. A key limited to
    one Cube is refused with 403 `forbidden_cube_scoped_key`.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PostSpacesSpaceIdCubesCubeIdDemoteResponse200 | PostSpacesSpaceIdCubesCubeIdDemoteResponse403 | PostSpacesSpaceIdCubesCubeIdDemoteResponse409 | PostSpacesSpaceIdCubesCubeIdDemoteResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        cube_id=cube_id,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    Error
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse200
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse403
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse409
    | PostSpacesSpaceIdCubesCubeIdDemoteResponse422
    | None
):
    """Convert a Cube to a Sandbox at the end of its cycle

     Asks for a Cube with `billing: monthly` to move into the pool when its paid cycle ends, with no
    refund. It is refused now if the Cube is over the largest Sandbox (see `perCubeMaxCap` in GET
    /pricing) or the pool has no room, and the message names the dimension. It is checked again at the
    end of the cycle: if the pool has no room then, the Cube stays a Cube and renews. Needs
    `cube.manage`, `billing.manage` and `billing.view`, and writes an audit-log entry. A key limited to
    one Cube is refused with 403 `forbidden_cube_scoped_key`.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PostSpacesSpaceIdCubesCubeIdDemoteResponse200 | PostSpacesSpaceIdCubesCubeIdDemoteResponse403 | PostSpacesSpaceIdCubesCubeIdDemoteResponse409 | PostSpacesSpaceIdCubesCubeIdDemoteResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            cube_id=cube_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
