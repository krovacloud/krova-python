from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.post_spaces_space_id_cubes_cube_id_restart_response_200 import (
    PostSpacesSpaceIdCubesCubeIdRestartResponse200,
)
from ...models.post_spaces_space_id_cubes_cube_id_restart_response_422 import (
    PostSpacesSpaceIdCubesCubeIdRestartResponse422,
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
        "url": "/spaces/{space_id}/cubes/{cube_id}/restart".format(
            space_id=quote(str(space_id), safe=""),
            cube_id=quote(str(cube_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdRestartResponse200
    | PostSpacesSpaceIdCubesCubeIdRestartResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdCubesCubeIdRestartResponse200.from_dict(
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
        response_422 = PostSpacesSpaceIdCubesCubeIdRestartResponse422.from_dict(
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
    | PostSpacesSpaceIdCubesCubeIdRestartResponse200
    | PostSpacesSpaceIdCubesCubeIdRestartResponse422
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
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdRestartResponse200
    | PostSpacesSpaceIdCubesCubeIdRestartResponse422
]:
    """Restart a running Cube

     Cold-restarts the Cube: the hypervisor process is stopped and relaunched, so the Cube boots against
    the host's current kernel. This is how a Cube picks up a refreshed guest kernel after a platform
    image update — a `reboot` issued inside the Cube cannot do it, because the kernel is supplied
    externally by the host. Disk state is preserved; only the kernel changes. Cube must be `running` (a
    stopped Cube already picks up the latest kernel when started). Concurrent restarts of the same Cube
    are rejected with 409 rather than queued twice. The response carries `success: true` and the Cube,
    in the same format as `GET` returns it. The change is applied by a background job, so `cube.state`
    is the state at the moment of the response: a power-off still reads `running` and a start still
    reads `stopped` until the job begins. Poll `GET` or use the Cube webhooks to follow it to the end.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdRestartResponse200 | PostSpacesSpaceIdCubesCubeIdRestartResponse422]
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
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdRestartResponse200
    | PostSpacesSpaceIdCubesCubeIdRestartResponse422
    | None
):
    """Restart a running Cube

     Cold-restarts the Cube: the hypervisor process is stopped and relaunched, so the Cube boots against
    the host's current kernel. This is how a Cube picks up a refreshed guest kernel after a platform
    image update — a `reboot` issued inside the Cube cannot do it, because the kernel is supplied
    externally by the host. Disk state is preserved; only the kernel changes. Cube must be `running` (a
    stopped Cube already picks up the latest kernel when started). Concurrent restarts of the same Cube
    are rejected with 409 rather than queued twice. The response carries `success: true` and the Cube,
    in the same format as `GET` returns it. The change is applied by a background job, so `cube.state`
    is the state at the moment of the response: a power-off still reads `running` and a start still
    reads `stopped` until the job begins. Poll `GET` or use the Cube webhooks to follow it to the end.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdRestartResponse200 | PostSpacesSpaceIdCubesCubeIdRestartResponse422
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
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdRestartResponse200
    | PostSpacesSpaceIdCubesCubeIdRestartResponse422
]:
    """Restart a running Cube

     Cold-restarts the Cube: the hypervisor process is stopped and relaunched, so the Cube boots against
    the host's current kernel. This is how a Cube picks up a refreshed guest kernel after a platform
    image update — a `reboot` issued inside the Cube cannot do it, because the kernel is supplied
    externally by the host. Disk state is preserved; only the kernel changes. Cube must be `running` (a
    stopped Cube already picks up the latest kernel when started). Concurrent restarts of the same Cube
    are rejected with 409 rather than queued twice. The response carries `success: true` and the Cube,
    in the same format as `GET` returns it. The change is applied by a background job, so `cube.state`
    is the state at the moment of the response: a power-off still reads `running` and a start still
    reads `stopped` until the job begins. Poll `GET` or use the Cube webhooks to follow it to the end.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdRestartResponse200 | PostSpacesSpaceIdCubesCubeIdRestartResponse422]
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
    Any
    | Error
    | PostSpacesSpaceIdCubesCubeIdRestartResponse200
    | PostSpacesSpaceIdCubesCubeIdRestartResponse422
    | None
):
    """Restart a running Cube

     Cold-restarts the Cube: the hypervisor process is stopped and relaunched, so the Cube boots against
    the host's current kernel. This is how a Cube picks up a refreshed guest kernel after a platform
    image update — a `reboot` issued inside the Cube cannot do it, because the kernel is supplied
    externally by the host. Disk state is preserved; only the kernel changes. Cube must be `running` (a
    stopped Cube already picks up the latest kernel when started). Concurrent restarts of the same Cube
    are rejected with 409 rather than queued twice. The response carries `success: true` and the Cube,
    in the same format as `GET` returns it. The change is applied by a background job, so `cube.state`
    is the state at the moment of the response: a power-off still reads `running` and a start still
    reads `stopped` until the job begins. Poll `GET` or use the Cube webhooks to follow it to the end.

    Args:
        space_id (str):
        cube_id (str):
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdRestartResponse200 | PostSpacesSpaceIdCubesCubeIdRestartResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            cube_id=cube_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
