from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.post_spaces_space_id_cubes_cube_id_restore_body import (
    PostSpacesSpaceIdCubesCubeIdRestoreBody,
)
from ...models.post_spaces_space_id_cubes_cube_id_restore_response_200 import (
    PostSpacesSpaceIdCubesCubeIdRestoreResponse200,
)
from ...models.post_spaces_space_id_cubes_cube_id_restore_response_422 import (
    PostSpacesSpaceIdCubesCubeIdRestoreResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    cube_id: str,
    *,
    body: PostSpacesSpaceIdCubesCubeIdRestoreBody,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/cubes/{cube_id}/restore".format(
            space_id=quote(str(space_id), safe=""),
            cube_id=quote(str(cube_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdRestoreResponse200
    | PostSpacesSpaceIdCubesCubeIdRestoreResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdCubesCubeIdRestoreResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 403:
        response_403 = cast(Any, None)
        return response_403

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdCubesCubeIdRestoreResponse422.from_dict(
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
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdRestoreResponse200
    | PostSpacesSpaceIdCubesCubeIdRestoreResponse422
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
    body: PostSpacesSpaceIdCubesCubeIdRestoreBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdRestoreResponse200
    | PostSpacesSpaceIdCubesCubeIdRestoreResponse422
]:
    r"""Restore a Cube from a snapshot

     Queues a restore of the Cube's disk from one of its complete snapshots. The Cube must be `running`
    or `stopped`. The response carries `success: true` and the Cube, in the same format as `GET` returns
    it. The change is applied by a background job, so `cube.state` is the state at the moment of the
    response: a power-off still reads `running` and a start still reads `stopped` until the job begins.
    Poll `GET` or use the Cube webhooks to follow it to the end. A restore moves the Cube to `stopping`
    at once, so a retry without an `Idempotency-Key` is refused with 422 once the first request has been
    accepted. A suspended Cube is refused with 403. Legacy Cube surface: an app-platform Cube is refused
    with 404 and `code: \"wrong_product_mode\"` before any work, because app data lives on the Cube's
    separate data disk, which snapshots, clones, backups, imports and transfers do not copy.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdRestoreBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdRestoreResponse200 | PostSpacesSpaceIdCubesCubeIdRestoreResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        cube_id=cube_id,
        body=body,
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
    body: PostSpacesSpaceIdCubesCubeIdRestoreBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdRestoreResponse200
    | PostSpacesSpaceIdCubesCubeIdRestoreResponse422
    | None
):
    r"""Restore a Cube from a snapshot

     Queues a restore of the Cube's disk from one of its complete snapshots. The Cube must be `running`
    or `stopped`. The response carries `success: true` and the Cube, in the same format as `GET` returns
    it. The change is applied by a background job, so `cube.state` is the state at the moment of the
    response: a power-off still reads `running` and a start still reads `stopped` until the job begins.
    Poll `GET` or use the Cube webhooks to follow it to the end. A restore moves the Cube to `stopping`
    at once, so a retry without an `Idempotency-Key` is refused with 422 once the first request has been
    accepted. A suspended Cube is refused with 403. Legacy Cube surface: an app-platform Cube is refused
    with 404 and `code: \"wrong_product_mode\"` before any work, because app data lives on the Cube's
    separate data disk, which snapshots, clones, backups, imports and transfers do not copy.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdRestoreBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdRestoreResponse200 | PostSpacesSpaceIdCubesCubeIdRestoreResponse422
    """

    return sync_detailed(
        space_id=space_id,
        cube_id=cube_id,
        client=client,
        body=body,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdCubesCubeIdRestoreBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdRestoreResponse200
    | PostSpacesSpaceIdCubesCubeIdRestoreResponse422
]:
    r"""Restore a Cube from a snapshot

     Queues a restore of the Cube's disk from one of its complete snapshots. The Cube must be `running`
    or `stopped`. The response carries `success: true` and the Cube, in the same format as `GET` returns
    it. The change is applied by a background job, so `cube.state` is the state at the moment of the
    response: a power-off still reads `running` and a start still reads `stopped` until the job begins.
    Poll `GET` or use the Cube webhooks to follow it to the end. A restore moves the Cube to `stopping`
    at once, so a retry without an `Idempotency-Key` is refused with 422 once the first request has been
    accepted. A suspended Cube is refused with 403. Legacy Cube surface: an app-platform Cube is refused
    with 404 and `code: \"wrong_product_mode\"` before any work, because app data lives on the Cube's
    separate data disk, which snapshots, clones, backups, imports and transfers do not copy.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdRestoreBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdRestoreResponse200 | PostSpacesSpaceIdCubesCubeIdRestoreResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        cube_id=cube_id,
        body=body,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdCubesCubeIdRestoreBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdRestoreResponse200
    | PostSpacesSpaceIdCubesCubeIdRestoreResponse422
    | None
):
    r"""Restore a Cube from a snapshot

     Queues a restore of the Cube's disk from one of its complete snapshots. The Cube must be `running`
    or `stopped`. The response carries `success: true` and the Cube, in the same format as `GET` returns
    it. The change is applied by a background job, so `cube.state` is the state at the moment of the
    response: a power-off still reads `running` and a start still reads `stopped` until the job begins.
    Poll `GET` or use the Cube webhooks to follow it to the end. A restore moves the Cube to `stopping`
    at once, so a retry without an `Idempotency-Key` is refused with 422 once the first request has been
    accepted. A suspended Cube is refused with 403. Legacy Cube surface: an app-platform Cube is refused
    with 404 and `code: \"wrong_product_mode\"` before any work, because app data lives on the Cube's
    separate data disk, which snapshots, clones, backups, imports and transfers do not copy.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdRestoreBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdRestoreResponse200 | PostSpacesSpaceIdCubesCubeIdRestoreResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            cube_id=cube_id,
            client=client,
            body=body,
            idempotency_key=idempotency_key,
        )
    ).parsed
