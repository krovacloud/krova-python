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
from ...models.patch_spaces_space_id_cubes_cube_id_snapshots_snapshot_id_response_422 import (
    PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422,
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
) -> (
    Error
    | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200
    | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422
    | None
):
    if response.status_code == 200:
        response_200 = (
            PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if response.status_code == 422:
        response_422 = (
            PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422.from_dict(
                response.json()
            )
        )

        return response_422

    if response.status_code == 429:
        response_429 = Error.from_dict(response.json())

        return response_429

    if response.status_code == 503:
        response_503 = Error.from_dict(response.json())

        return response_503

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    Error
    | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200
    | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422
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
    snapshot_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody,
) -> Response[
    Error
    | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200
    | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422
]:
    r"""Mark a snapshot as a template, clear the mark, or set its labels

     A template is a snapshot you mark as a starting point for new Cubes (create one with `snapshotId` on
    POST /spaces/{spaceId}/cubes). It stays tied to the Cube it was taken from: deleting that Cube
    deletes its snapshots, templates included. Only a manual snapshot can be a template, so templates
    count against the plan's manual-snapshot limit, and retention (which only ever removes automatic
    snapshots) never removes one: it is kept until you delete it or its Cube. Send `isTemplate`,
    `labels`, or both in one call; at least one is required, and an empty body is a 400. Needs the
    `cube.manage` permission. Only a `complete`, manual snapshot can become a template: an automatic
    snapshot is refused with 422 and `code: \"snapshot_not_manual\"` (pin it in the dashboard first),
    and one that is not complete is refused with 422; when the template change is refused, the `labels`
    of the same request are not saved either. Sending the value the snapshot already has changes nothing
    and returns it. Clearing the mark needs no particular status. `labels` replaces the snapshot's whole
    label set (`{}` clears it) and follows the Cube label rules; find templates by label with GET
    /spaces/{spaceId}/templates. An API key limited to one Cube cannot set or clear the mark or the
    labels, because templates are shared across the Space: it gets 403 with the code
    `forbidden_cube_scoped_key`.

    Args:
        space_id (str):
        cube_id (str):
        snapshot_id (str):
        body (PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200 | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422]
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
) -> (
    Error
    | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200
    | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422
    | None
):
    r"""Mark a snapshot as a template, clear the mark, or set its labels

     A template is a snapshot you mark as a starting point for new Cubes (create one with `snapshotId` on
    POST /spaces/{spaceId}/cubes). It stays tied to the Cube it was taken from: deleting that Cube
    deletes its snapshots, templates included. Only a manual snapshot can be a template, so templates
    count against the plan's manual-snapshot limit, and retention (which only ever removes automatic
    snapshots) never removes one: it is kept until you delete it or its Cube. Send `isTemplate`,
    `labels`, or both in one call; at least one is required, and an empty body is a 400. Needs the
    `cube.manage` permission. Only a `complete`, manual snapshot can become a template: an automatic
    snapshot is refused with 422 and `code: \"snapshot_not_manual\"` (pin it in the dashboard first),
    and one that is not complete is refused with 422; when the template change is refused, the `labels`
    of the same request are not saved either. Sending the value the snapshot already has changes nothing
    and returns it. Clearing the mark needs no particular status. `labels` replaces the snapshot's whole
    label set (`{}` clears it) and follows the Cube label rules; find templates by label with GET
    /spaces/{spaceId}/templates. An API key limited to one Cube cannot set or clear the mark or the
    labels, because templates are shared across the Space: it gets 403 with the code
    `forbidden_cube_scoped_key`.

    Args:
        space_id (str):
        cube_id (str):
        snapshot_id (str):
        body (PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200 | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422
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
) -> Response[
    Error
    | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200
    | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422
]:
    r"""Mark a snapshot as a template, clear the mark, or set its labels

     A template is a snapshot you mark as a starting point for new Cubes (create one with `snapshotId` on
    POST /spaces/{spaceId}/cubes). It stays tied to the Cube it was taken from: deleting that Cube
    deletes its snapshots, templates included. Only a manual snapshot can be a template, so templates
    count against the plan's manual-snapshot limit, and retention (which only ever removes automatic
    snapshots) never removes one: it is kept until you delete it or its Cube. Send `isTemplate`,
    `labels`, or both in one call; at least one is required, and an empty body is a 400. Needs the
    `cube.manage` permission. Only a `complete`, manual snapshot can become a template: an automatic
    snapshot is refused with 422 and `code: \"snapshot_not_manual\"` (pin it in the dashboard first),
    and one that is not complete is refused with 422; when the template change is refused, the `labels`
    of the same request are not saved either. Sending the value the snapshot already has changes nothing
    and returns it. Clearing the mark needs no particular status. `labels` replaces the snapshot's whole
    label set (`{}` clears it) and follows the Cube label rules; find templates by label with GET
    /spaces/{spaceId}/templates. An API key limited to one Cube cannot set or clear the mark or the
    labels, because templates are shared across the Space: it gets 403 with the code
    `forbidden_cube_scoped_key`.

    Args:
        space_id (str):
        cube_id (str):
        snapshot_id (str):
        body (PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200 | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422]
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
) -> (
    Error
    | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200
    | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422
    | None
):
    r"""Mark a snapshot as a template, clear the mark, or set its labels

     A template is a snapshot you mark as a starting point for new Cubes (create one with `snapshotId` on
    POST /spaces/{spaceId}/cubes). It stays tied to the Cube it was taken from: deleting that Cube
    deletes its snapshots, templates included. Only a manual snapshot can be a template, so templates
    count against the plan's manual-snapshot limit, and retention (which only ever removes automatic
    snapshots) never removes one: it is kept until you delete it or its Cube. Send `isTemplate`,
    `labels`, or both in one call; at least one is required, and an empty body is a 400. Needs the
    `cube.manage` permission. Only a `complete`, manual snapshot can become a template: an automatic
    snapshot is refused with 422 and `code: \"snapshot_not_manual\"` (pin it in the dashboard first),
    and one that is not complete is refused with 422; when the template change is refused, the `labels`
    of the same request are not saved either. Sending the value the snapshot already has changes nothing
    and returns it. Clearing the mark needs no particular status. `labels` replaces the snapshot's whole
    label set (`{}` clears it) and follows the Cube label rules; find templates by label with GET
    /spaces/{spaceId}/templates. An API key limited to one Cube cannot set or clear the mark or the
    labels, because templates are shared across the Space: it gets 403 with the code
    `forbidden_cube_scoped_key`.

    Args:
        space_id (str):
        cube_id (str):
        snapshot_id (str):
        body (PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200 | PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse422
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
