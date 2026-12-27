from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.post_spaces_space_id_cubes_cube_id_pause_response_200 import (
    PostSpacesSpaceIdCubesCubeIdPauseResponse200,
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
        "url": "/spaces/{space_id}/cubes/{cube_id}/pause".format(
            space_id=quote(str(space_id), safe=""),
            cube_id=quote(str(cube_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | Error | PostSpacesSpaceIdCubesCubeIdPauseResponse200 | None:
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdCubesCubeIdPauseResponse200.from_dict(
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
) -> Response[Any | Error | PostSpacesSpaceIdCubesCubeIdPauseResponse200]:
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
) -> Response[Any | Error | PostSpacesSpaceIdCubesCubeIdPauseResponse200]:
    r"""Pause a running Cube with its memory

     Queues a pause: the Cube's memory and device state are written to its server's disk and its process
    ends, so its CPU and RAM are free. A paused Sandbox gives its vCPU and RAM back to the Sandbox Pool,
    and its disk plus the memory file (rounded up to a whole GB) still count against the pool, so a
    pause of a Sandbox is refused with 409 and `code: \"pool_full\"` when the pool disk has no room for
    its RAM. A Cube with a monthly price keeps its monthly price. On a Space that already ran hourly
    Cubes, a paused Cube is billed for storage only (its disk, plus the memory file at the same per-GB
    rate). A later `POST .../resume` loads the memory again and the Cube carries on where it left off,
    with its processes and in-memory state intact. Open network connections do not survive: they reset
    and clients reconnect. While the Cube is `paused` you can still power it off (which discards the
    memory and leaves a stopped Cube), delete it, snapshot it, rename it and change its labels; start,
    restart, resize, restore a snapshot, move, change its SSH port and open a terminal on it are refused
    with 409 and `code: \"cube_paused\"`. Limits: a Cube with more than 32 GB of RAM cannot be paused, a
    pause lasts at most 7 days (the Cube is powered off then, with a `cube.pause_expiring` webhook about
    24 hours before), and a Space with no plan cannot pause. A server that cannot pause refuses with
    409. The response carries `success: true` and the Cube, in the same format as `GET` returns it. The
    change is applied by a background job, so `cube.state` is the state at the moment of the response: a
    power-off still reads `running` and a start still reads `stopped` until the job begins. Poll `GET`
    or use the Cube webhooks to follow it to the end. The pause itself ends with the `cube.paused`
    webhook; `operation` reads `pausing` until then.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdPauseResponse200]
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
) -> Any | Error | PostSpacesSpaceIdCubesCubeIdPauseResponse200 | None:
    r"""Pause a running Cube with its memory

     Queues a pause: the Cube's memory and device state are written to its server's disk and its process
    ends, so its CPU and RAM are free. A paused Sandbox gives its vCPU and RAM back to the Sandbox Pool,
    and its disk plus the memory file (rounded up to a whole GB) still count against the pool, so a
    pause of a Sandbox is refused with 409 and `code: \"pool_full\"` when the pool disk has no room for
    its RAM. A Cube with a monthly price keeps its monthly price. On a Space that already ran hourly
    Cubes, a paused Cube is billed for storage only (its disk, plus the memory file at the same per-GB
    rate). A later `POST .../resume` loads the memory again and the Cube carries on where it left off,
    with its processes and in-memory state intact. Open network connections do not survive: they reset
    and clients reconnect. While the Cube is `paused` you can still power it off (which discards the
    memory and leaves a stopped Cube), delete it, snapshot it, rename it and change its labels; start,
    restart, resize, restore a snapshot, move, change its SSH port and open a terminal on it are refused
    with 409 and `code: \"cube_paused\"`. Limits: a Cube with more than 32 GB of RAM cannot be paused, a
    pause lasts at most 7 days (the Cube is powered off then, with a `cube.pause_expiring` webhook about
    24 hours before), and a Space with no plan cannot pause. A server that cannot pause refuses with
    409. The response carries `success: true` and the Cube, in the same format as `GET` returns it. The
    change is applied by a background job, so `cube.state` is the state at the moment of the response: a
    power-off still reads `running` and a start still reads `stopped` until the job begins. Poll `GET`
    or use the Cube webhooks to follow it to the end. The pause itself ends with the `cube.paused`
    webhook; `operation` reads `pausing` until then.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdPauseResponse200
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
) -> Response[Any | Error | PostSpacesSpaceIdCubesCubeIdPauseResponse200]:
    r"""Pause a running Cube with its memory

     Queues a pause: the Cube's memory and device state are written to its server's disk and its process
    ends, so its CPU and RAM are free. A paused Sandbox gives its vCPU and RAM back to the Sandbox Pool,
    and its disk plus the memory file (rounded up to a whole GB) still count against the pool, so a
    pause of a Sandbox is refused with 409 and `code: \"pool_full\"` when the pool disk has no room for
    its RAM. A Cube with a monthly price keeps its monthly price. On a Space that already ran hourly
    Cubes, a paused Cube is billed for storage only (its disk, plus the memory file at the same per-GB
    rate). A later `POST .../resume` loads the memory again and the Cube carries on where it left off,
    with its processes and in-memory state intact. Open network connections do not survive: they reset
    and clients reconnect. While the Cube is `paused` you can still power it off (which discards the
    memory and leaves a stopped Cube), delete it, snapshot it, rename it and change its labels; start,
    restart, resize, restore a snapshot, move, change its SSH port and open a terminal on it are refused
    with 409 and `code: \"cube_paused\"`. Limits: a Cube with more than 32 GB of RAM cannot be paused, a
    pause lasts at most 7 days (the Cube is powered off then, with a `cube.pause_expiring` webhook about
    24 hours before), and a Space with no plan cannot pause. A server that cannot pause refuses with
    409. The response carries `success: true` and the Cube, in the same format as `GET` returns it. The
    change is applied by a background job, so `cube.state` is the state at the moment of the response: a
    power-off still reads `running` and a start still reads `stopped` until the job begins. Poll `GET`
    or use the Cube webhooks to follow it to the end. The pause itself ends with the `cube.paused`
    webhook; `operation` reads `pausing` until then.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdPauseResponse200]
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
) -> Any | Error | PostSpacesSpaceIdCubesCubeIdPauseResponse200 | None:
    r"""Pause a running Cube with its memory

     Queues a pause: the Cube's memory and device state are written to its server's disk and its process
    ends, so its CPU and RAM are free. A paused Sandbox gives its vCPU and RAM back to the Sandbox Pool,
    and its disk plus the memory file (rounded up to a whole GB) still count against the pool, so a
    pause of a Sandbox is refused with 409 and `code: \"pool_full\"` when the pool disk has no room for
    its RAM. A Cube with a monthly price keeps its monthly price. On a Space that already ran hourly
    Cubes, a paused Cube is billed for storage only (its disk, plus the memory file at the same per-GB
    rate). A later `POST .../resume` loads the memory again and the Cube carries on where it left off,
    with its processes and in-memory state intact. Open network connections do not survive: they reset
    and clients reconnect. While the Cube is `paused` you can still power it off (which discards the
    memory and leaves a stopped Cube), delete it, snapshot it, rename it and change its labels; start,
    restart, resize, restore a snapshot, move, change its SSH port and open a terminal on it are refused
    with 409 and `code: \"cube_paused\"`. Limits: a Cube with more than 32 GB of RAM cannot be paused, a
    pause lasts at most 7 days (the Cube is powered off then, with a `cube.pause_expiring` webhook about
    24 hours before), and a Space with no plan cannot pause. A server that cannot pause refuses with
    409. The response carries `success: true` and the Cube, in the same format as `GET` returns it. The
    change is applied by a background job, so `cube.state` is the state at the moment of the response: a
    power-off still reads `running` and a start still reads `stopped` until the job begins. Poll `GET`
    or use the Cube webhooks to follow it to the end. The pause itself ends with the `cube.paused`
    webhook; `operation` reads `pausing` until then.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdPauseResponse200
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            cube_id=cube_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
