from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.post_spaces_space_id_cubes_cube_id_cancel_body import (
    PostSpacesSpaceIdCubesCubeIdCancelBody,
)
from ...models.post_spaces_space_id_cubes_cube_id_cancel_response_200 import (
    PostSpacesSpaceIdCubesCubeIdCancelResponse200,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    cube_id: str,
    *,
    body: PostSpacesSpaceIdCubesCubeIdCancelBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/cubes/{cube_id}/cancel".format(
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
) -> Any | Error | PostSpacesSpaceIdCubesCubeIdCancelResponse200 | None:
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdCubesCubeIdCancelResponse200.from_dict(
            response.json()
        )

        return response_200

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

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Any | Error | PostSpacesSpaceIdCubesCubeIdCancelResponse200]:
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
    body: PostSpacesSpaceIdCubesCubeIdCancelBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> Response[Any | Error | PostSpacesSpaceIdCubesCubeIdCancelResponse200]:
    r"""Cancel a monthly Cube at the end of its month

     Ends a monthly Cube at the end of the month it already paid for. Nothing is charged or refunded: the
    Cube keeps running to its cycle end and is then deleted, and it is not renewed. Body `{
    \"keepBackup\": boolean }` (default `false`): when true, a backup of the Cube's disk is kept at
    deletion, unless the plan keeps no backups of deleted Cubes (422 `backup_not_available`). Undo it
    with `POST .../undo-cancel` any time before the cycle end. Needs `billing.manage`, and writes an
    audit-log entry. A key limited to one Cube is refused with 403 `forbidden_cube_scoped_key`. The
    response carries `success: true` and the Cube, in the same format as `GET` returns it. The change is
    applied by a background job, so `cube.state` is the state at the moment of the response: a power-off
    still reads `running` and a start still reads `stopped` until the job begins. Poll `GET` or use the
    Cube webhooks to follow it to the end. The response also carries `cancelAt` (the cycle end, ISO
    8601) and `keepBackup`.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdCancelBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdCancelResponse200]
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
    body: PostSpacesSpaceIdCubesCubeIdCancelBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> Any | Error | PostSpacesSpaceIdCubesCubeIdCancelResponse200 | None:
    r"""Cancel a monthly Cube at the end of its month

     Ends a monthly Cube at the end of the month it already paid for. Nothing is charged or refunded: the
    Cube keeps running to its cycle end and is then deleted, and it is not renewed. Body `{
    \"keepBackup\": boolean }` (default `false`): when true, a backup of the Cube's disk is kept at
    deletion, unless the plan keeps no backups of deleted Cubes (422 `backup_not_available`). Undo it
    with `POST .../undo-cancel` any time before the cycle end. Needs `billing.manage`, and writes an
    audit-log entry. A key limited to one Cube is refused with 403 `forbidden_cube_scoped_key`. The
    response carries `success: true` and the Cube, in the same format as `GET` returns it. The change is
    applied by a background job, so `cube.state` is the state at the moment of the response: a power-off
    still reads `running` and a start still reads `stopped` until the job begins. Poll `GET` or use the
    Cube webhooks to follow it to the end. The response also carries `cancelAt` (the cycle end, ISO
    8601) and `keepBackup`.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdCancelBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdCancelResponse200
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
    body: PostSpacesSpaceIdCubesCubeIdCancelBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> Response[Any | Error | PostSpacesSpaceIdCubesCubeIdCancelResponse200]:
    r"""Cancel a monthly Cube at the end of its month

     Ends a monthly Cube at the end of the month it already paid for. Nothing is charged or refunded: the
    Cube keeps running to its cycle end and is then deleted, and it is not renewed. Body `{
    \"keepBackup\": boolean }` (default `false`): when true, a backup of the Cube's disk is kept at
    deletion, unless the plan keeps no backups of deleted Cubes (422 `backup_not_available`). Undo it
    with `POST .../undo-cancel` any time before the cycle end. Needs `billing.manage`, and writes an
    audit-log entry. A key limited to one Cube is refused with 403 `forbidden_cube_scoped_key`. The
    response carries `success: true` and the Cube, in the same format as `GET` returns it. The change is
    applied by a background job, so `cube.state` is the state at the moment of the response: a power-off
    still reads `running` and a start still reads `stopped` until the job begins. Poll `GET` or use the
    Cube webhooks to follow it to the end. The response also carries `cancelAt` (the cycle end, ISO
    8601) and `keepBackup`.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdCancelBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdCancelResponse200]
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
    body: PostSpacesSpaceIdCubesCubeIdCancelBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> Any | Error | PostSpacesSpaceIdCubesCubeIdCancelResponse200 | None:
    r"""Cancel a monthly Cube at the end of its month

     Ends a monthly Cube at the end of the month it already paid for. Nothing is charged or refunded: the
    Cube keeps running to its cycle end and is then deleted, and it is not renewed. Body `{
    \"keepBackup\": boolean }` (default `false`): when true, a backup of the Cube's disk is kept at
    deletion, unless the plan keeps no backups of deleted Cubes (422 `backup_not_available`). Undo it
    with `POST .../undo-cancel` any time before the cycle end. Needs `billing.manage`, and writes an
    audit-log entry. A key limited to one Cube is refused with 403 `forbidden_cube_scoped_key`. The
    response carries `success: true` and the Cube, in the same format as `GET` returns it. The change is
    applied by a background job, so `cube.state` is the state at the moment of the response: a power-off
    still reads `running` and a start still reads `stopped` until the job begins. Poll `GET` or use the
    Cube webhooks to follow it to the end. The response also carries `cancelAt` (the cycle end, ISO
    8601) and `keepBackup`.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesCubeIdCancelBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdCancelResponse200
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
