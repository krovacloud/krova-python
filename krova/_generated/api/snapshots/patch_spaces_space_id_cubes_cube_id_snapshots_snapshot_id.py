from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.patch_spaces_space_id_cubes_cube_id_snapshots_snapshot_id_body import (
    PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody,
)
from ...models.patch_spaces_space_id_cubes_cube_id_snapshots_snapshot_id_response_200 import (
    PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    cube_id: str,
    snapshot_id: str,
    *,
    body: PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/spaces/{space_id}/cubes/{cube_id}/snapshots/{snapshot_id}".format(
            space_id=quote(str(space_id), safe=""),
            cube_id=quote(str(cube_id), safe=""),
            snapshot_id=quote(str(snapshot_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200 | None:
    if response.status_code == 200:
        response_200 = (
            PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    cube_id: str,
    snapshot_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody,
) -> Response[Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200]:
    """Mark a snapshot as a template, or clear the mark

    Args:
        space_id (str):
        cube_id (str):
        snapshot_id (str):
        body (PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        cube_id=cube_id,
        snapshot_id=snapshot_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    cube_id: str,
    snapshot_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody,
) -> Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200 | None:
    """Mark a snapshot as a template, or clear the mark

    Args:
        space_id (str):
        cube_id (str):
        snapshot_id (str):
        body (PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200
    """

    return sync_detailed(
        space_id=space_id,
        cube_id=cube_id,
        snapshot_id=snapshot_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    cube_id: str,
    snapshot_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody,
) -> Response[Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200]:
    """Mark a snapshot as a template, or clear the mark

    Args:
        space_id (str):
        cube_id (str):
        snapshot_id (str):
        body (PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        cube_id=cube_id,
        snapshot_id=snapshot_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    cube_id: str,
    snapshot_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody,
) -> Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200 | None:
    """Mark a snapshot as a template, or clear the mark

    Args:
        space_id (str):
        cube_id (str):
        snapshot_id (str):
        body (PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            cube_id=cube_id,
            snapshot_id=snapshot_id,
            client=client,
            body=body,
        )
    ).parsed
