from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.post_spaces_space_id_cubes_cube_id_migrate_response_200 import (
    PostSpacesSpaceIdCubesCubeIdMigrateResponse200,
)
from ...models.post_spaces_space_id_cubes_cube_id_migrate_response_403 import (
    PostSpacesSpaceIdCubesCubeIdMigrateResponse403,
)
from ...models.post_spaces_space_id_cubes_cube_id_migrate_response_409 import (
    PostSpacesSpaceIdCubesCubeIdMigrateResponse409,
)
from ...models.post_spaces_space_id_cubes_cube_id_migrate_response_422 import (
    PostSpacesSpaceIdCubesCubeIdMigrateResponse422,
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
        "url": "/spaces/{space_id}/cubes/{cube_id}/migrate".format(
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
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse200
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse403
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse409
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdCubesCubeIdMigrateResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 401:
        response_401 = Error.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdCubesCubeIdMigrateResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdCubesCubeIdMigrateResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdCubesCubeIdMigrateResponse422.from_dict(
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
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse200
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse403
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse409
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse422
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
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse200
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse403
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse409
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse422
]:
    """Move a legacy Cube to monthly billing

     Moves a Cube with `billing: legacy` to `billing: monthly` at its exact size: one final hourly charge
    to the second, then a flat monthly price of `floor(hourly x 730 x multiplier)` at that size charged
    now, so an always-on Cube costs the same or less. A Cube over 100 GB of disk keeps its disk. Needs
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
        Response[Error | PostSpacesSpaceIdCubesCubeIdMigrateResponse200 | PostSpacesSpaceIdCubesCubeIdMigrateResponse403 | PostSpacesSpaceIdCubesCubeIdMigrateResponse409 | PostSpacesSpaceIdCubesCubeIdMigrateResponse422]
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
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse200
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse403
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse409
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse422
    | None
):
    """Move a legacy Cube to monthly billing

     Moves a Cube with `billing: legacy` to `billing: monthly` at its exact size: one final hourly charge
    to the second, then a flat monthly price of `floor(hourly x 730 x multiplier)` at that size charged
    now, so an always-on Cube costs the same or less. A Cube over 100 GB of disk keeps its disk. Needs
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
        Error | PostSpacesSpaceIdCubesCubeIdMigrateResponse200 | PostSpacesSpaceIdCubesCubeIdMigrateResponse403 | PostSpacesSpaceIdCubesCubeIdMigrateResponse409 | PostSpacesSpaceIdCubesCubeIdMigrateResponse422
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
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse200
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse403
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse409
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse422
]:
    """Move a legacy Cube to monthly billing

     Moves a Cube with `billing: legacy` to `billing: monthly` at its exact size: one final hourly charge
    to the second, then a flat monthly price of `floor(hourly x 730 x multiplier)` at that size charged
    now, so an always-on Cube costs the same or less. A Cube over 100 GB of disk keeps its disk. Needs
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
        Response[Error | PostSpacesSpaceIdCubesCubeIdMigrateResponse200 | PostSpacesSpaceIdCubesCubeIdMigrateResponse403 | PostSpacesSpaceIdCubesCubeIdMigrateResponse409 | PostSpacesSpaceIdCubesCubeIdMigrateResponse422]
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
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse200
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse403
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse409
    | PostSpacesSpaceIdCubesCubeIdMigrateResponse422
    | None
):
    """Move a legacy Cube to monthly billing

     Moves a Cube with `billing: legacy` to `billing: monthly` at its exact size: one final hourly charge
    to the second, then a flat monthly price of `floor(hourly x 730 x multiplier)` at that size charged
    now, so an always-on Cube costs the same or less. A Cube over 100 GB of disk keeps its disk. Needs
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
        Error | PostSpacesSpaceIdCubesCubeIdMigrateResponse200 | PostSpacesSpaceIdCubesCubeIdMigrateResponse403 | PostSpacesSpaceIdCubesCubeIdMigrateResponse409 | PostSpacesSpaceIdCubesCubeIdMigrateResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            cube_id=cube_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
