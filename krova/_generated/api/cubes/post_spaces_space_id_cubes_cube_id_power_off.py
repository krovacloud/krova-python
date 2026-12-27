from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.post_spaces_space_id_cubes_cube_id_power_off_body import (
    PostSpacesSpaceIdCubesCubeIdPowerOffBody,
)
from ...models.post_spaces_space_id_cubes_cube_id_power_off_response_200 import (
    PostSpacesSpaceIdCubesCubeIdPowerOffResponse200,
)
from ...models.post_spaces_space_id_cubes_cube_id_power_off_response_409 import (
    PostSpacesSpaceIdCubesCubeIdPowerOffResponse409,
)
from ...models.post_spaces_space_id_cubes_cube_id_power_off_response_422 import (
    PostSpacesSpaceIdCubesCubeIdPowerOffResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    cube_id: str,
    *,
    body: PostSpacesSpaceIdCubesCubeIdPowerOffBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/cubes/{cube_id}/power-off".format(
            space_id=quote(str(space_id), safe=""),
            cube_id=quote(str(cube_id), safe=""),
        ),
    }

    if not isinstance(body, Unset):
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    Error
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse200
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse409
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdCubesCubeIdPowerOffResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdCubesCubeIdPowerOffResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdCubesCubeIdPowerOffResponse422.from_dict(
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
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse200
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse409
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse422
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
    body: PostSpacesSpaceIdCubesCubeIdPowerOffBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    Error
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse200
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse409
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse422
]:
    r"""Power off a running Cube

     Queues a power-off. A power-off sent to a stopped Cube that Krova is about to restart after its
    server ran out of memory cancels that restart and answers 200. By default the guest is asked to shut
    down and given up to about 30 seconds to unmount its disk before the process is killed. Send `force:
    true` to skip that wait and kill the process at once: the guest gets no chance to unmount, so the
    next start may run a filesystem check. The body is optional; with none the stop is graceful. The
    response carries `success: true` and the Cube, in the same format as `GET` returns it. The change is
    applied by a background job, so `cube.state` is the state at the moment of the response: a power-off
    still reads `running` and a start still reads `stopped` until the job begins. Poll `GET` or use the
    Cube webhooks to follow it to the end. The queue runs one stop per Cube, so a request with `force:
    true` while a power-off is already queued or running for the Cube is refused with 409 and `code:
    \"power_off_in_progress\"`; nothing is changed, so wait for that power-off to finish. A request
    without `force` in that case is accepted and covered by the queued power-off. While a backup of the
    Cube is running (a snapshot being created), the Cube is busy for a few minutes: a power-off, forced
    or not, is refused at once with 409 and `code: \"snapshot_in_progress\"`, nothing is changed, so try
    again when the backup is done.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdPowerOffBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PostSpacesSpaceIdCubesCubeIdPowerOffResponse200 | PostSpacesSpaceIdCubesCubeIdPowerOffResponse409 | PostSpacesSpaceIdCubesCubeIdPowerOffResponse422]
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
    body: PostSpacesSpaceIdCubesCubeIdPowerOffBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> (
    Error
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse200
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse409
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse422
    | None
):
    r"""Power off a running Cube

     Queues a power-off. A power-off sent to a stopped Cube that Krova is about to restart after its
    server ran out of memory cancels that restart and answers 200. By default the guest is asked to shut
    down and given up to about 30 seconds to unmount its disk before the process is killed. Send `force:
    true` to skip that wait and kill the process at once: the guest gets no chance to unmount, so the
    next start may run a filesystem check. The body is optional; with none the stop is graceful. The
    response carries `success: true` and the Cube, in the same format as `GET` returns it. The change is
    applied by a background job, so `cube.state` is the state at the moment of the response: a power-off
    still reads `running` and a start still reads `stopped` until the job begins. Poll `GET` or use the
    Cube webhooks to follow it to the end. The queue runs one stop per Cube, so a request with `force:
    true` while a power-off is already queued or running for the Cube is refused with 409 and `code:
    \"power_off_in_progress\"`; nothing is changed, so wait for that power-off to finish. A request
    without `force` in that case is accepted and covered by the queued power-off. While a backup of the
    Cube is running (a snapshot being created), the Cube is busy for a few minutes: a power-off, forced
    or not, is refused at once with 409 and `code: \"snapshot_in_progress\"`, nothing is changed, so try
    again when the backup is done.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdPowerOffBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PostSpacesSpaceIdCubesCubeIdPowerOffResponse200 | PostSpacesSpaceIdCubesCubeIdPowerOffResponse409 | PostSpacesSpaceIdCubesCubeIdPowerOffResponse422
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
    body: PostSpacesSpaceIdCubesCubeIdPowerOffBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    Error
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse200
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse409
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse422
]:
    r"""Power off a running Cube

     Queues a power-off. A power-off sent to a stopped Cube that Krova is about to restart after its
    server ran out of memory cancels that restart and answers 200. By default the guest is asked to shut
    down and given up to about 30 seconds to unmount its disk before the process is killed. Send `force:
    true` to skip that wait and kill the process at once: the guest gets no chance to unmount, so the
    next start may run a filesystem check. The body is optional; with none the stop is graceful. The
    response carries `success: true` and the Cube, in the same format as `GET` returns it. The change is
    applied by a background job, so `cube.state` is the state at the moment of the response: a power-off
    still reads `running` and a start still reads `stopped` until the job begins. Poll `GET` or use the
    Cube webhooks to follow it to the end. The queue runs one stop per Cube, so a request with `force:
    true` while a power-off is already queued or running for the Cube is refused with 409 and `code:
    \"power_off_in_progress\"`; nothing is changed, so wait for that power-off to finish. A request
    without `force` in that case is accepted and covered by the queued power-off. While a backup of the
    Cube is running (a snapshot being created), the Cube is busy for a few minutes: a power-off, forced
    or not, is refused at once with 409 and `code: \"snapshot_in_progress\"`, nothing is changed, so try
    again when the backup is done.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdPowerOffBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PostSpacesSpaceIdCubesCubeIdPowerOffResponse200 | PostSpacesSpaceIdCubesCubeIdPowerOffResponse409 | PostSpacesSpaceIdCubesCubeIdPowerOffResponse422]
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
    body: PostSpacesSpaceIdCubesCubeIdPowerOffBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> (
    Error
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse200
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse409
    | PostSpacesSpaceIdCubesCubeIdPowerOffResponse422
    | None
):
    r"""Power off a running Cube

     Queues a power-off. A power-off sent to a stopped Cube that Krova is about to restart after its
    server ran out of memory cancels that restart and answers 200. By default the guest is asked to shut
    down and given up to about 30 seconds to unmount its disk before the process is killed. Send `force:
    true` to skip that wait and kill the process at once: the guest gets no chance to unmount, so the
    next start may run a filesystem check. The body is optional; with none the stop is graceful. The
    response carries `success: true` and the Cube, in the same format as `GET` returns it. The change is
    applied by a background job, so `cube.state` is the state at the moment of the response: a power-off
    still reads `running` and a start still reads `stopped` until the job begins. Poll `GET` or use the
    Cube webhooks to follow it to the end. The queue runs one stop per Cube, so a request with `force:
    true` while a power-off is already queued or running for the Cube is refused with 409 and `code:
    \"power_off_in_progress\"`; nothing is changed, so wait for that power-off to finish. A request
    without `force` in that case is accepted and covered by the queued power-off. While a backup of the
    Cube is running (a snapshot being created), the Cube is busy for a few minutes: a power-off, forced
    or not, is refused at once with 409 and `code: \"snapshot_in_progress\"`, nothing is changed, so try
    again when the backup is done.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdPowerOffBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PostSpacesSpaceIdCubesCubeIdPowerOffResponse200 | PostSpacesSpaceIdCubesCubeIdPowerOffResponse409 | PostSpacesSpaceIdCubesCubeIdPowerOffResponse422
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
