from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.app_template_list import AppTemplateList
from ...models.error import Error
from ...models.get_spaces_space_id_templates_response_403 import (
    GetSpacesSpaceIdTemplatesResponse403,
)
from ...models.snapshot_template_list import SnapshotTemplateList
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    *,
    page: int | Unset = 1,
    limit: int | Unset = 10,
    label: list[str] | Unset = UNSET,
    category: str | Unset = UNSET,
    q: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["page"] = page

    params["limit"] = limit

    json_label: list[str] | Unset = UNSET
    if not isinstance(label, Unset):
        json_label = label

    params["label"] = json_label

    params["category"] = category

    params["q"] = q

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/templates".format(
            space_id=quote(str(space_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    AppTemplateList
    | SnapshotTemplateList
    | Error
    | GetSpacesSpaceIdTemplatesResponse403
    | None
):
    if response.status_code == 200:

        def _parse_response_200(data: object) -> AppTemplateList | SnapshotTemplateList:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                response_200_type_0 = AppTemplateList.from_dict(data)

                return response_200_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, dict):
                raise TypeError()
            response_200_type_1 = SnapshotTemplateList.from_dict(data)

            return response_200_type_1

        response_200 = _parse_response_200(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdTemplatesResponse403.from_dict(response.json())

        return response_403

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
    AppTemplateList
    | SnapshotTemplateList
    | Error
    | GetSpacesSpaceIdTemplatesResponse403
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
    page: int | Unset = 1,
    limit: int | Unset = 10,
    label: list[str] | Unset = UNSET,
    category: str | Unset = UNSET,
    q: str | Unset = UNSET,
) -> Response[
    AppTemplateList
    | SnapshotTemplateList
    | Error
    | GetSpacesSpaceIdTemplatesResponse403
]:
    """List snapshot templates or the app-platform stack template catalogue

     The space's templates, newest first, paginated (`page`/`limit`, default 10, max 100), as snapshot
    objects with `isTemplate` true. A template is a snapshot you mark as a starting point for new Cubes
    (create one with `snapshotId` on POST /spaces/{spaceId}/cubes). It stays tied to the Cube it was
    taken from: deleting that Cube deletes its snapshots, templates included. Only a manual snapshot can
    be a template, so templates count against the plan's manual-snapshot limit, and retention (which
    only ever removes automatic snapshots) never removes one: it is kept until you delete it or its
    Cube. In an app-platform workspace the list is the stack template catalogue (`limit`, 1 to 50,
    default 20; a value outside 1 to 50 or not a whole number is refused with 400 `invalid_limit`): each
    item carries `requires` ({vcpu, ramMb, diskGb}), `heavy`, `cube` ({vcpus, ramMb, diskGb}),
    `fitsCurrentCube` and `shortfall` ({vcpu, ramMb, diskGb}), and `category`/`q` filter that catalogue;
    the request requires API key scope `apps:read`. Needs the `cube.view` permission; a member limited
    to some Cubes sees only the templates of those Cubes. To create a Cube from one, send its `id` as
    `snapshotId` on POST /spaces/{spaceId}/cubes. To clear the mark, set labels or delete one, use the
    snapshot routes with its `sourceCubeId`. Send `label=key=value` (repeatable, ANDed) to find
    templates by label, for example a template built for one setup hash: the list holds only the
    templates that carry every pair. While Krova is still applying an update that adds snapshot labels,
    a filtered list answers 503 with `Retry-After`; it is never returned unfiltered.

    Args:
        space_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.
        label (list[str] | Unset):
        category (str | Unset):
        q (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AppTemplateList | SnapshotTemplateList | Error | GetSpacesSpaceIdTemplatesResponse403]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        page=page,
        limit=limit,
        label=label,
        category=category,
        q=q,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    page: int | Unset = 1,
    limit: int | Unset = 10,
    label: list[str] | Unset = UNSET,
    category: str | Unset = UNSET,
    q: str | Unset = UNSET,
) -> (
    AppTemplateList
    | SnapshotTemplateList
    | Error
    | GetSpacesSpaceIdTemplatesResponse403
    | None
):
    """List snapshot templates or the app-platform stack template catalogue

     The space's templates, newest first, paginated (`page`/`limit`, default 10, max 100), as snapshot
    objects with `isTemplate` true. A template is a snapshot you mark as a starting point for new Cubes
    (create one with `snapshotId` on POST /spaces/{spaceId}/cubes). It stays tied to the Cube it was
    taken from: deleting that Cube deletes its snapshots, templates included. Only a manual snapshot can
    be a template, so templates count against the plan's manual-snapshot limit, and retention (which
    only ever removes automatic snapshots) never removes one: it is kept until you delete it or its
    Cube. In an app-platform workspace the list is the stack template catalogue (`limit`, 1 to 50,
    default 20; a value outside 1 to 50 or not a whole number is refused with 400 `invalid_limit`): each
    item carries `requires` ({vcpu, ramMb, diskGb}), `heavy`, `cube` ({vcpus, ramMb, diskGb}),
    `fitsCurrentCube` and `shortfall` ({vcpu, ramMb, diskGb}), and `category`/`q` filter that catalogue;
    the request requires API key scope `apps:read`. Needs the `cube.view` permission; a member limited
    to some Cubes sees only the templates of those Cubes. To create a Cube from one, send its `id` as
    `snapshotId` on POST /spaces/{spaceId}/cubes. To clear the mark, set labels or delete one, use the
    snapshot routes with its `sourceCubeId`. Send `label=key=value` (repeatable, ANDed) to find
    templates by label, for example a template built for one setup hash: the list holds only the
    templates that carry every pair. While Krova is still applying an update that adds snapshot labels,
    a filtered list answers 503 with `Retry-After`; it is never returned unfiltered.

    Args:
        space_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.
        label (list[str] | Unset):
        category (str | Unset):
        q (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AppTemplateList | SnapshotTemplateList | Error | GetSpacesSpaceIdTemplatesResponse403
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
        page=page,
        limit=limit,
        label=label,
        category=category,
        q=q,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    page: int | Unset = 1,
    limit: int | Unset = 10,
    label: list[str] | Unset = UNSET,
    category: str | Unset = UNSET,
    q: str | Unset = UNSET,
) -> Response[
    AppTemplateList
    | SnapshotTemplateList
    | Error
    | GetSpacesSpaceIdTemplatesResponse403
]:
    """List snapshot templates or the app-platform stack template catalogue

     The space's templates, newest first, paginated (`page`/`limit`, default 10, max 100), as snapshot
    objects with `isTemplate` true. A template is a snapshot you mark as a starting point for new Cubes
    (create one with `snapshotId` on POST /spaces/{spaceId}/cubes). It stays tied to the Cube it was
    taken from: deleting that Cube deletes its snapshots, templates included. Only a manual snapshot can
    be a template, so templates count against the plan's manual-snapshot limit, and retention (which
    only ever removes automatic snapshots) never removes one: it is kept until you delete it or its
    Cube. In an app-platform workspace the list is the stack template catalogue (`limit`, 1 to 50,
    default 20; a value outside 1 to 50 or not a whole number is refused with 400 `invalid_limit`): each
    item carries `requires` ({vcpu, ramMb, diskGb}), `heavy`, `cube` ({vcpus, ramMb, diskGb}),
    `fitsCurrentCube` and `shortfall` ({vcpu, ramMb, diskGb}), and `category`/`q` filter that catalogue;
    the request requires API key scope `apps:read`. Needs the `cube.view` permission; a member limited
    to some Cubes sees only the templates of those Cubes. To create a Cube from one, send its `id` as
    `snapshotId` on POST /spaces/{spaceId}/cubes. To clear the mark, set labels or delete one, use the
    snapshot routes with its `sourceCubeId`. Send `label=key=value` (repeatable, ANDed) to find
    templates by label, for example a template built for one setup hash: the list holds only the
    templates that carry every pair. While Krova is still applying an update that adds snapshot labels,
    a filtered list answers 503 with `Retry-After`; it is never returned unfiltered.

    Args:
        space_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.
        label (list[str] | Unset):
        category (str | Unset):
        q (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[AppTemplateList | SnapshotTemplateList | Error | GetSpacesSpaceIdTemplatesResponse403]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        page=page,
        limit=limit,
        label=label,
        category=category,
        q=q,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    page: int | Unset = 1,
    limit: int | Unset = 10,
    label: list[str] | Unset = UNSET,
    category: str | Unset = UNSET,
    q: str | Unset = UNSET,
) -> (
    AppTemplateList
    | SnapshotTemplateList
    | Error
    | GetSpacesSpaceIdTemplatesResponse403
    | None
):
    """List snapshot templates or the app-platform stack template catalogue

     The space's templates, newest first, paginated (`page`/`limit`, default 10, max 100), as snapshot
    objects with `isTemplate` true. A template is a snapshot you mark as a starting point for new Cubes
    (create one with `snapshotId` on POST /spaces/{spaceId}/cubes). It stays tied to the Cube it was
    taken from: deleting that Cube deletes its snapshots, templates included. Only a manual snapshot can
    be a template, so templates count against the plan's manual-snapshot limit, and retention (which
    only ever removes automatic snapshots) never removes one: it is kept until you delete it or its
    Cube. In an app-platform workspace the list is the stack template catalogue (`limit`, 1 to 50,
    default 20; a value outside 1 to 50 or not a whole number is refused with 400 `invalid_limit`): each
    item carries `requires` ({vcpu, ramMb, diskGb}), `heavy`, `cube` ({vcpus, ramMb, diskGb}),
    `fitsCurrentCube` and `shortfall` ({vcpu, ramMb, diskGb}), and `category`/`q` filter that catalogue;
    the request requires API key scope `apps:read`. Needs the `cube.view` permission; a member limited
    to some Cubes sees only the templates of those Cubes. To create a Cube from one, send its `id` as
    `snapshotId` on POST /spaces/{spaceId}/cubes. To clear the mark, set labels or delete one, use the
    snapshot routes with its `sourceCubeId`. Send `label=key=value` (repeatable, ANDed) to find
    templates by label, for example a template built for one setup hash: the list holds only the
    templates that carry every pair. While Krova is still applying an update that adds snapshot labels,
    a filtered list answers 503 with `Retry-After`; it is never returned unfiltered.

    Args:
        space_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.
        label (list[str] | Unset):
        category (str | Unset):
        q (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        AppTemplateList | SnapshotTemplateList | Error | GetSpacesSpaceIdTemplatesResponse403
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            page=page,
            limit=limit,
            label=label,
            category=category,
            q=q,
        )
    ).parsed
