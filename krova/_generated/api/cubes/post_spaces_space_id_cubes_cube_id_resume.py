from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.post_spaces_space_id_cubes_cube_id_resume_response_200 import (
    PostSpacesSpaceIdCubesCubeIdResumeResponse200,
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
        "url": "/spaces/{space_id}/cubes/{cube_id}/resume".format(
            space_id=quote(str(space_id), safe=""),
            cube_id=quote(str(cube_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | Error | PostSpacesSpaceIdCubesCubeIdResumeResponse200 | None:
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdCubesCubeIdResumeResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 403:
        response_403 = cast(Any, None)
        return response_403

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = cast(Any, None)
        return response_409

    if response.status_code == 422:
        response_422 = cast(Any, None)
        return response_422

    if response.status_code == 429:
        response_429 = Error.from_dict(response.json())

        return response_429

    if response.status_code == 503:
        response_503 = cast(Any, None)
        return response_503

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Any | Error | PostSpacesSpaceIdCubesCubeIdResumeResponse200]:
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
) -> Response[Any | Error | PostSpacesSpaceIdCubesCubeIdResumeResponse200]:
    """Resume a paused Cube

     Queues a resume: the Cube's memory is loaded back on the server that paused it and the Cube carries
    on where it left off. A resume is checked as a start is: a Sandbox Cube needs room in the Sandbox
    Pool and a Space with no plan or no pool is refused with 409 and a billing `code`, and a Space that
    already ran hourly Cubes is also held to its plan's Running Cubes limit and its credit balance. The
    server must have room for the Cube's CPU and RAM: if it has none, the answer is a retryable 503
    `host_full` with a `Retry-After` header, and the Cube stays paused with its memory kept. Resuming
    bills the 60-second start minimum. If the memory cannot be loaded (its files are gone, or the
    server's hardware or the disk changed), the Cube ends `stopped` with its disk intact and an Activity
    line saying so; start it to boot it fresh. The response carries `success: true` and the Cube, in the
    same format as `GET` returns it. The change is applied by a background job, so `cube.state` is the
    state at the moment of the response: a power-off still reads `running` and a start still reads
    `stopped` until the job begins. Poll `GET` or use the Cube webhooks to follow it to the end.
    `operation` reads `resuming` until the Cube is running again; the `cube.resumed` and `cube.running`
    webhooks follow.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdResumeResponse200]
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
) -> Any | Error | PostSpacesSpaceIdCubesCubeIdResumeResponse200 | None:
    """Resume a paused Cube

     Queues a resume: the Cube's memory is loaded back on the server that paused it and the Cube carries
    on where it left off. A resume is checked as a start is: a Sandbox Cube needs room in the Sandbox
    Pool and a Space with no plan or no pool is refused with 409 and a billing `code`, and a Space that
    already ran hourly Cubes is also held to its plan's Running Cubes limit and its credit balance. The
    server must have room for the Cube's CPU and RAM: if it has none, the answer is a retryable 503
    `host_full` with a `Retry-After` header, and the Cube stays paused with its memory kept. Resuming
    bills the 60-second start minimum. If the memory cannot be loaded (its files are gone, or the
    server's hardware or the disk changed), the Cube ends `stopped` with its disk intact and an Activity
    line saying so; start it to boot it fresh. The response carries `success: true` and the Cube, in the
    same format as `GET` returns it. The change is applied by a background job, so `cube.state` is the
    state at the moment of the response: a power-off still reads `running` and a start still reads
    `stopped` until the job begins. Poll `GET` or use the Cube webhooks to follow it to the end.
    `operation` reads `resuming` until the Cube is running again; the `cube.resumed` and `cube.running`
    webhooks follow.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdResumeResponse200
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
) -> Response[Any | Error | PostSpacesSpaceIdCubesCubeIdResumeResponse200]:
    """Resume a paused Cube

     Queues a resume: the Cube's memory is loaded back on the server that paused it and the Cube carries
    on where it left off. A resume is checked as a start is: a Sandbox Cube needs room in the Sandbox
    Pool and a Space with no plan or no pool is refused with 409 and a billing `code`, and a Space that
    already ran hourly Cubes is also held to its plan's Running Cubes limit and its credit balance. The
    server must have room for the Cube's CPU and RAM: if it has none, the answer is a retryable 503
    `host_full` with a `Retry-After` header, and the Cube stays paused with its memory kept. Resuming
    bills the 60-second start minimum. If the memory cannot be loaded (its files are gone, or the
    server's hardware or the disk changed), the Cube ends `stopped` with its disk intact and an Activity
    line saying so; start it to boot it fresh. The response carries `success: true` and the Cube, in the
    same format as `GET` returns it. The change is applied by a background job, so `cube.state` is the
    state at the moment of the response: a power-off still reads `running` and a start still reads
    `stopped` until the job begins. Poll `GET` or use the Cube webhooks to follow it to the end.
    `operation` reads `resuming` until the Cube is running again; the `cube.resumed` and `cube.running`
    webhooks follow.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdResumeResponse200]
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
) -> Any | Error | PostSpacesSpaceIdCubesCubeIdResumeResponse200 | None:
    """Resume a paused Cube

     Queues a resume: the Cube's memory is loaded back on the server that paused it and the Cube carries
    on where it left off. A resume is checked as a start is: a Sandbox Cube needs room in the Sandbox
    Pool and a Space with no plan or no pool is refused with 409 and a billing `code`, and a Space that
    already ran hourly Cubes is also held to its plan's Running Cubes limit and its credit balance. The
    server must have room for the Cube's CPU and RAM: if it has none, the answer is a retryable 503
    `host_full` with a `Retry-After` header, and the Cube stays paused with its memory kept. Resuming
    bills the 60-second start minimum. If the memory cannot be loaded (its files are gone, or the
    server's hardware or the disk changed), the Cube ends `stopped` with its disk intact and an Activity
    line saying so; start it to boot it fresh. The response carries `success: true` and the Cube, in the
    same format as `GET` returns it. The change is applied by a background job, so `cube.state` is the
    state at the moment of the response: a power-off still reads `running` and a start still reads
    `stopped` until the job begins. Poll `GET` or use the Cube webhooks to follow it to the end.
    `operation` reads `resuming` until the Cube is running again; the `cube.resumed` and `cube.running`
    webhooks follow.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdResumeResponse200
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            cube_id=cube_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
