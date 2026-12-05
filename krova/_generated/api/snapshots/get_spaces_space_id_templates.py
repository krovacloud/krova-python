from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_templates_response_200 import (
    GetSpacesSpaceIdTemplatesResponse200,
)
from ...models.get_spaces_space_id_templates_response_403 import (
    GetSpacesSpaceIdTemplatesResponse403,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/templates".format(
            space_id=quote(str(space_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> GetSpacesSpaceIdTemplatesResponse200 | GetSpacesSpaceIdTemplatesResponse403 | None:
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdTemplatesResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdTemplatesResponse403.from_dict(response.json())

        return response_403

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdTemplatesResponse200 | GetSpacesSpaceIdTemplatesResponse403
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    GetSpacesSpaceIdTemplatesResponse200 | GetSpacesSpaceIdTemplatesResponse403
]:
    """List snapshot templates

     The space's templates, newest first, as snapshot objects with `isTemplate` true. A template is a
    snapshot you mark as a starting point for new Cubes (create one with `snapshotId` on POST
    /spaces/{spaceId}/cubes). It stays tied to the Cube it was taken from: deleting that Cube deletes
    its snapshots, templates included. Only a manual snapshot can be a template, so templates count
    against the plan's manual-snapshot limit, and retention (which only ever removes automatic
    snapshots) never removes one: it is kept until you delete it or its Cube. Needs the `cube.view`
    permission; a member limited to some Cubes sees only the templates of those Cubes. To create a Cube
    from one, send its `id` as `snapshotId` on POST /spaces/{spaceId}/cubes. To clear the mark or delete
    one, use the snapshot routes with its `sourceCubeId`.

    Args:
        space_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdTemplatesResponse200 | GetSpacesSpaceIdTemplatesResponse403]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> GetSpacesSpaceIdTemplatesResponse200 | GetSpacesSpaceIdTemplatesResponse403 | None:
    """List snapshot templates

     The space's templates, newest first, as snapshot objects with `isTemplate` true. A template is a
    snapshot you mark as a starting point for new Cubes (create one with `snapshotId` on POST
    /spaces/{spaceId}/cubes). It stays tied to the Cube it was taken from: deleting that Cube deletes
    its snapshots, templates included. Only a manual snapshot can be a template, so templates count
    against the plan's manual-snapshot limit, and retention (which only ever removes automatic
    snapshots) never removes one: it is kept until you delete it or its Cube. Needs the `cube.view`
    permission; a member limited to some Cubes sees only the templates of those Cubes. To create a Cube
    from one, send its `id` as `snapshotId` on POST /spaces/{spaceId}/cubes. To clear the mark or delete
    one, use the snapshot routes with its `sourceCubeId`.

    Args:
        space_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdTemplatesResponse200 | GetSpacesSpaceIdTemplatesResponse403
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    GetSpacesSpaceIdTemplatesResponse200 | GetSpacesSpaceIdTemplatesResponse403
]:
    """List snapshot templates

     The space's templates, newest first, as snapshot objects with `isTemplate` true. A template is a
    snapshot you mark as a starting point for new Cubes (create one with `snapshotId` on POST
    /spaces/{spaceId}/cubes). It stays tied to the Cube it was taken from: deleting that Cube deletes
    its snapshots, templates included. Only a manual snapshot can be a template, so templates count
    against the plan's manual-snapshot limit, and retention (which only ever removes automatic
    snapshots) never removes one: it is kept until you delete it or its Cube. Needs the `cube.view`
    permission; a member limited to some Cubes sees only the templates of those Cubes. To create a Cube
    from one, send its `id` as `snapshotId` on POST /spaces/{spaceId}/cubes. To clear the mark or delete
    one, use the snapshot routes with its `sourceCubeId`.

    Args:
        space_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdTemplatesResponse200 | GetSpacesSpaceIdTemplatesResponse403]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> GetSpacesSpaceIdTemplatesResponse200 | GetSpacesSpaceIdTemplatesResponse403 | None:
    """List snapshot templates

     The space's templates, newest first, as snapshot objects with `isTemplate` true. A template is a
    snapshot you mark as a starting point for new Cubes (create one with `snapshotId` on POST
    /spaces/{spaceId}/cubes). It stays tied to the Cube it was taken from: deleting that Cube deletes
    its snapshots, templates included. Only a manual snapshot can be a template, so templates count
    against the plan's manual-snapshot limit, and retention (which only ever removes automatic
    snapshots) never removes one: it is kept until you delete it or its Cube. Needs the `cube.view`
    permission; a member limited to some Cubes sees only the templates of those Cubes. To create a Cube
    from one, send its `id` as `snapshotId` on POST /spaces/{spaceId}/cubes. To clear the mark or delete
    one, use the snapshot routes with its `sourceCubeId`.

    Args:
        space_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdTemplatesResponse200 | GetSpacesSpaceIdTemplatesResponse403
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
        )
    ).parsed
