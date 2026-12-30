from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_projects_project_id_templates_slug_deploy_body import (
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBody,
)
from ...models.post_spaces_space_id_projects_project_id_templates_slug_deploy_response_200 import (
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse200,
)
from ...models.post_spaces_space_id_projects_project_id_templates_slug_deploy_response_400 import (
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse400,
)
from ...models.post_spaces_space_id_projects_project_id_templates_slug_deploy_response_401 import (
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse401,
)
from ...models.post_spaces_space_id_projects_project_id_templates_slug_deploy_response_403 import (
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse403,
)
from ...models.post_spaces_space_id_projects_project_id_templates_slug_deploy_response_404 import (
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse404,
)
from ...models.post_spaces_space_id_projects_project_id_templates_slug_deploy_response_409 import (
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse409,
)
from ...models.post_spaces_space_id_projects_project_id_templates_slug_deploy_response_422 import (
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    project_id: str,
    slug: str,
    *,
    body: PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/projects/{project_id}/templates/{slug}/deploy".format(
            space_id=quote(str(space_id), safe=""),
            project_id=quote(str(project_id), safe=""),
            slug=quote(str(slug), safe=""),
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
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse200
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse400
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse401
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse403
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse404
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse409
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse422
    | None
):
    if response.status_code == 200:
        response_200 = (
            PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse200.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 400:
        response_400 = (
            PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse400.from_dict(
                response.json()
            )
        )

        return response_400

    if response.status_code == 401:
        response_401 = (
            PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse401.from_dict(
                response.json()
            )
        )

        return response_401

    if response.status_code == 403:
        response_403 = (
            PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse403.from_dict(
                response.json()
            )
        )

        return response_403

    if response.status_code == 404:
        response_404 = (
            PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse404.from_dict(
                response.json()
            )
        )

        return response_404

    if response.status_code == 409:
        response_409 = (
            PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse409.from_dict(
                response.json()
            )
        )

        return response_409

    if response.status_code == 422:
        response_422 = (
            PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse422.from_dict(
                response.json()
            )
        )

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse200
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse400
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse401
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse403
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse404
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse409
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse422
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    project_id: str,
    slug: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse200
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse400
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse401
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse403
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse404
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse409
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse422
]:
    """Deploy a stack template into a project; omit generated or defaulted inputs ({} when none are
    required). Set databaseOnly: true to deploy only the database services of a services-kind template.
    If requires exceeds the Cube, returns 409 template_requires_capacity with {requires, cube,
    shortfall, growable, options, estimate}; send confirmRequires: true after the customer approves
    growing the Cube (cap-limited growth returns 409 cap_limited/cap_reached; no host headroom returns
    409 no_capacity/host_pressure).

     Deploy a stack template into a project; omit generated or defaulted inputs ({} when none are
    required). Set databaseOnly: true to deploy only the database services of a services-kind template.
    If requires exceeds the Cube, returns 409 template_requires_capacity with {requires, cube,
    shortfall, growable, options, estimate}; send confirmRequires: true after the customer approves
    growing the Cube (cap-limited growth returns 409 cap_limited/cap_reached; no host headroom returns
    409 no_capacity/host_pressure). Requires the `Templates` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str):  Example: projectId_1.
        slug (str):  Example: slug_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse200 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse400 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse401 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse403 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse404 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse409 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        project_id=project_id,
        slug=slug,
        body=body,
        idempotency_key=idempotency_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    project_id: str,
    slug: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse200
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse400
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse401
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse403
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse404
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse409
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse422
    | None
):
    """Deploy a stack template into a project; omit generated or defaulted inputs ({} when none are
    required). Set databaseOnly: true to deploy only the database services of a services-kind template.
    If requires exceeds the Cube, returns 409 template_requires_capacity with {requires, cube,
    shortfall, growable, options, estimate}; send confirmRequires: true after the customer approves
    growing the Cube (cap-limited growth returns 409 cap_limited/cap_reached; no host headroom returns
    409 no_capacity/host_pressure).

     Deploy a stack template into a project; omit generated or defaulted inputs ({} when none are
    required). Set databaseOnly: true to deploy only the database services of a services-kind template.
    If requires exceeds the Cube, returns 409 template_requires_capacity with {requires, cube,
    shortfall, growable, options, estimate}; send confirmRequires: true after the customer approves
    growing the Cube (cap-limited growth returns 409 cap_limited/cap_reached; no host headroom returns
    409 no_capacity/host_pressure). Requires the `Templates` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str):  Example: projectId_1.
        slug (str):  Example: slug_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse200 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse400 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse401 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse403 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse404 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse409 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse422
    """

    return sync_detailed(
        space_id=space_id,
        project_id=project_id,
        slug=slug,
        client=client,
        body=body,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    project_id: str,
    slug: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse200
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse400
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse401
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse403
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse404
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse409
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse422
]:
    """Deploy a stack template into a project; omit generated or defaulted inputs ({} when none are
    required). Set databaseOnly: true to deploy only the database services of a services-kind template.
    If requires exceeds the Cube, returns 409 template_requires_capacity with {requires, cube,
    shortfall, growable, options, estimate}; send confirmRequires: true after the customer approves
    growing the Cube (cap-limited growth returns 409 cap_limited/cap_reached; no host headroom returns
    409 no_capacity/host_pressure).

     Deploy a stack template into a project; omit generated or defaulted inputs ({} when none are
    required). Set databaseOnly: true to deploy only the database services of a services-kind template.
    If requires exceeds the Cube, returns 409 template_requires_capacity with {requires, cube,
    shortfall, growable, options, estimate}; send confirmRequires: true after the customer approves
    growing the Cube (cap-limited growth returns 409 cap_limited/cap_reached; no host headroom returns
    409 no_capacity/host_pressure). Requires the `Templates` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str):  Example: projectId_1.
        slug (str):  Example: slug_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse200 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse400 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse401 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse403 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse404 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse409 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        project_id=project_id,
        slug=slug,
        body=body,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    project_id: str,
    slug: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse200
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse400
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse401
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse403
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse404
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse409
    | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse422
    | None
):
    """Deploy a stack template into a project; omit generated or defaulted inputs ({} when none are
    required). Set databaseOnly: true to deploy only the database services of a services-kind template.
    If requires exceeds the Cube, returns 409 template_requires_capacity with {requires, cube,
    shortfall, growable, options, estimate}; send confirmRequires: true after the customer approves
    growing the Cube (cap-limited growth returns 409 cap_limited/cap_reached; no host headroom returns
    409 no_capacity/host_pressure).

     Deploy a stack template into a project; omit generated or defaulted inputs ({} when none are
    required). Set databaseOnly: true to deploy only the database services of a services-kind template.
    If requires exceeds the Cube, returns 409 template_requires_capacity with {requires, cube,
    shortfall, growable, options, estimate}; send confirmRequires: true after the customer approves
    growing the Cube (cap-limited growth returns 409 cap_limited/cap_reached; no host headroom returns
    409 no_capacity/host_pressure). Requires the `Templates` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str):  Example: projectId_1.
        slug (str):  Example: slug_1.
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse200 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse400 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse401 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse403 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse404 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse409 | PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            project_id=project_id,
            slug=slug,
            client=client,
            body=body,
            idempotency_key=idempotency_key,
        )
    ).parsed
