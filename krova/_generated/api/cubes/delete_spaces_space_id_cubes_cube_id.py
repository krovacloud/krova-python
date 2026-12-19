from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.delete_spaces_space_id_cubes_cube_id_response_200 import (
    DeleteSpacesSpaceIdCubesCubeIdResponse200,
)
from ...models.delete_spaces_space_id_cubes_cube_id_response_409 import (
    DeleteSpacesSpaceIdCubesCubeIdResponse409,
)
from ...models.delete_spaces_space_id_cubes_cube_id_response_422 import (
    DeleteSpacesSpaceIdCubesCubeIdResponse422,
)
from ...models.error import Error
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
        "method": "delete",
        "url": "/spaces/{space_id}/cubes/{cube_id}".format(
            space_id=quote(str(space_id), safe=""),
            cube_id=quote(str(cube_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    DeleteSpacesSpaceIdCubesCubeIdResponse200
    | DeleteSpacesSpaceIdCubesCubeIdResponse409
    | DeleteSpacesSpaceIdCubesCubeIdResponse422
    | Error
    | None
):
    if response.status_code == 200:
        response_200 = DeleteSpacesSpaceIdCubesCubeIdResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = DeleteSpacesSpaceIdCubesCubeIdResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = DeleteSpacesSpaceIdCubesCubeIdResponse422.from_dict(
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
    DeleteSpacesSpaceIdCubesCubeIdResponse200
    | DeleteSpacesSpaceIdCubesCubeIdResponse409
    | DeleteSpacesSpaceIdCubesCubeIdResponse422
    | Error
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
    DeleteSpacesSpaceIdCubesCubeIdResponse200
    | DeleteSpacesSpaceIdCubesCubeIdResponse409
    | DeleteSpacesSpaceIdCubesCubeIdResponse422
    | Error
]:
    """Delete a Cube (asynchronous)

     Queues the deletion of the Cube and its disk. The Cube moves to `stopping` at once and is removed by
    a background job. The response carries `success: true` and the Cube, in the same format as `GET`
    returns it. The change is applied by a background job, so `cube.state` is the state at the moment of
    the response: a power-off still reads `running` and a start still reads `stopped` until the job
    begins. Poll `GET` or use the Cube webhooks to follow it to the end. The Cube is looked up before
    the `Idempotency-Key` is, so a retry sent after the job has finished is a 404, not a replay of the
    first 200: treat that 404 as the delete having completed. A Cube with `billing: monthly` can't be
    deleted: it is canceled with `POST .../cancel` and deleted when its paid cycle ends. A Sandbox Cube
    (`billing: pool`) can be deleted at any time.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdCubesCubeIdResponse200 | DeleteSpacesSpaceIdCubesCubeIdResponse409 | DeleteSpacesSpaceIdCubesCubeIdResponse422 | Error]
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
    DeleteSpacesSpaceIdCubesCubeIdResponse200
    | DeleteSpacesSpaceIdCubesCubeIdResponse409
    | DeleteSpacesSpaceIdCubesCubeIdResponse422
    | Error
    | None
):
    """Delete a Cube (asynchronous)

     Queues the deletion of the Cube and its disk. The Cube moves to `stopping` at once and is removed by
    a background job. The response carries `success: true` and the Cube, in the same format as `GET`
    returns it. The change is applied by a background job, so `cube.state` is the state at the moment of
    the response: a power-off still reads `running` and a start still reads `stopped` until the job
    begins. Poll `GET` or use the Cube webhooks to follow it to the end. The Cube is looked up before
    the `Idempotency-Key` is, so a retry sent after the job has finished is a 404, not a replay of the
    first 200: treat that 404 as the delete having completed. A Cube with `billing: monthly` can't be
    deleted: it is canceled with `POST .../cancel` and deleted when its paid cycle ends. A Sandbox Cube
    (`billing: pool`) can be deleted at any time.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdCubesCubeIdResponse200 | DeleteSpacesSpaceIdCubesCubeIdResponse409 | DeleteSpacesSpaceIdCubesCubeIdResponse422 | Error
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
    DeleteSpacesSpaceIdCubesCubeIdResponse200
    | DeleteSpacesSpaceIdCubesCubeIdResponse409
    | DeleteSpacesSpaceIdCubesCubeIdResponse422
    | Error
]:
    """Delete a Cube (asynchronous)

     Queues the deletion of the Cube and its disk. The Cube moves to `stopping` at once and is removed by
    a background job. The response carries `success: true` and the Cube, in the same format as `GET`
    returns it. The change is applied by a background job, so `cube.state` is the state at the moment of
    the response: a power-off still reads `running` and a start still reads `stopped` until the job
    begins. Poll `GET` or use the Cube webhooks to follow it to the end. The Cube is looked up before
    the `Idempotency-Key` is, so a retry sent after the job has finished is a 404, not a replay of the
    first 200: treat that 404 as the delete having completed. A Cube with `billing: monthly` can't be
    deleted: it is canceled with `POST .../cancel` and deleted when its paid cycle ends. A Sandbox Cube
    (`billing: pool`) can be deleted at any time.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdCubesCubeIdResponse200 | DeleteSpacesSpaceIdCubesCubeIdResponse409 | DeleteSpacesSpaceIdCubesCubeIdResponse422 | Error]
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
    DeleteSpacesSpaceIdCubesCubeIdResponse200
    | DeleteSpacesSpaceIdCubesCubeIdResponse409
    | DeleteSpacesSpaceIdCubesCubeIdResponse422
    | Error
    | None
):
    """Delete a Cube (asynchronous)

     Queues the deletion of the Cube and its disk. The Cube moves to `stopping` at once and is removed by
    a background job. The response carries `success: true` and the Cube, in the same format as `GET`
    returns it. The change is applied by a background job, so `cube.state` is the state at the moment of
    the response: a power-off still reads `running` and a start still reads `stopped` until the job
    begins. Poll `GET` or use the Cube webhooks to follow it to the end. The Cube is looked up before
    the `Idempotency-Key` is, so a retry sent after the job has finished is a 404, not a replay of the
    first 200: treat that 404 as the delete having completed. A Cube with `billing: monthly` can't be
    deleted: it is canceled with `POST .../cancel` and deleted when its paid cycle ends. A Sandbox Cube
    (`billing: pool`) can be deleted at any time.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdCubesCubeIdResponse200 | DeleteSpacesSpaceIdCubesCubeIdResponse409 | DeleteSpacesSpaceIdCubesCubeIdResponse422 | Error
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            cube_id=cube_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
