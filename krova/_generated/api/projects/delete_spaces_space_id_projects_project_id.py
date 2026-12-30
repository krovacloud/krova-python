from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.delete_spaces_space_id_projects_project_id_response_200 import (
    DeleteSpacesSpaceIdProjectsProjectIdResponse200,
)
from ...models.delete_spaces_space_id_projects_project_id_response_400 import (
    DeleteSpacesSpaceIdProjectsProjectIdResponse400,
)
from ...models.delete_spaces_space_id_projects_project_id_response_401 import (
    DeleteSpacesSpaceIdProjectsProjectIdResponse401,
)
from ...models.delete_spaces_space_id_projects_project_id_response_403 import (
    DeleteSpacesSpaceIdProjectsProjectIdResponse403,
)
from ...models.delete_spaces_space_id_projects_project_id_response_404 import (
    DeleteSpacesSpaceIdProjectsProjectIdResponse404,
)
from ...models.delete_spaces_space_id_projects_project_id_response_409 import (
    DeleteSpacesSpaceIdProjectsProjectIdResponse409,
)
from ...models.delete_spaces_space_id_projects_project_id_response_422 import (
    DeleteSpacesSpaceIdProjectsProjectIdResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    project_id: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/spaces/{space_id}/projects/{project_id}".format(
            space_id=quote(str(space_id), safe=""),
            project_id=quote(str(project_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    DeleteSpacesSpaceIdProjectsProjectIdResponse200
    | DeleteSpacesSpaceIdProjectsProjectIdResponse400
    | DeleteSpacesSpaceIdProjectsProjectIdResponse401
    | DeleteSpacesSpaceIdProjectsProjectIdResponse403
    | DeleteSpacesSpaceIdProjectsProjectIdResponse404
    | DeleteSpacesSpaceIdProjectsProjectIdResponse409
    | DeleteSpacesSpaceIdProjectsProjectIdResponse422
    | None
):
    if response.status_code == 200:
        response_200 = DeleteSpacesSpaceIdProjectsProjectIdResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = DeleteSpacesSpaceIdProjectsProjectIdResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = DeleteSpacesSpaceIdProjectsProjectIdResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = DeleteSpacesSpaceIdProjectsProjectIdResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = DeleteSpacesSpaceIdProjectsProjectIdResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = DeleteSpacesSpaceIdProjectsProjectIdResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = DeleteSpacesSpaceIdProjectsProjectIdResponse422.from_dict(
            response.json()
        )

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    DeleteSpacesSpaceIdProjectsProjectIdResponse200
    | DeleteSpacesSpaceIdProjectsProjectIdResponse400
    | DeleteSpacesSpaceIdProjectsProjectIdResponse401
    | DeleteSpacesSpaceIdProjectsProjectIdResponse403
    | DeleteSpacesSpaceIdProjectsProjectIdResponse404
    | DeleteSpacesSpaceIdProjectsProjectIdResponse409
    | DeleteSpacesSpaceIdProjectsProjectIdResponse422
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
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdProjectsProjectIdResponse200
    | DeleteSpacesSpaceIdProjectsProjectIdResponse400
    | DeleteSpacesSpaceIdProjectsProjectIdResponse401
    | DeleteSpacesSpaceIdProjectsProjectIdResponse403
    | DeleteSpacesSpaceIdProjectsProjectIdResponse404
    | DeleteSpacesSpaceIdProjectsProjectIdResponse409
    | DeleteSpacesSpaceIdProjectsProjectIdResponse422
]:
    """Delete a project and its apps then databases (typed confirm = project name; cascades; backups
    survive; last project protected; 202).

     Delete a project and its apps then databases (typed confirm = project name; cascades; backups
    survive; last project protected; 202). Requires the `cube` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str):  Example: projectId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdProjectsProjectIdResponse200 | DeleteSpacesSpaceIdProjectsProjectIdResponse400 | DeleteSpacesSpaceIdProjectsProjectIdResponse401 | DeleteSpacesSpaceIdProjectsProjectIdResponse403 | DeleteSpacesSpaceIdProjectsProjectIdResponse404 | DeleteSpacesSpaceIdProjectsProjectIdResponse409 | DeleteSpacesSpaceIdProjectsProjectIdResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        project_id=project_id,
        idempotency_key=idempotency_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    project_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdProjectsProjectIdResponse200
    | DeleteSpacesSpaceIdProjectsProjectIdResponse400
    | DeleteSpacesSpaceIdProjectsProjectIdResponse401
    | DeleteSpacesSpaceIdProjectsProjectIdResponse403
    | DeleteSpacesSpaceIdProjectsProjectIdResponse404
    | DeleteSpacesSpaceIdProjectsProjectIdResponse409
    | DeleteSpacesSpaceIdProjectsProjectIdResponse422
    | None
):
    """Delete a project and its apps then databases (typed confirm = project name; cascades; backups
    survive; last project protected; 202).

     Delete a project and its apps then databases (typed confirm = project name; cascades; backups
    survive; last project protected; 202). Requires the `cube` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str):  Example: projectId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdProjectsProjectIdResponse200 | DeleteSpacesSpaceIdProjectsProjectIdResponse400 | DeleteSpacesSpaceIdProjectsProjectIdResponse401 | DeleteSpacesSpaceIdProjectsProjectIdResponse403 | DeleteSpacesSpaceIdProjectsProjectIdResponse404 | DeleteSpacesSpaceIdProjectsProjectIdResponse409 | DeleteSpacesSpaceIdProjectsProjectIdResponse422
    """

    return sync_detailed(
        space_id=space_id,
        project_id=project_id,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    project_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdProjectsProjectIdResponse200
    | DeleteSpacesSpaceIdProjectsProjectIdResponse400
    | DeleteSpacesSpaceIdProjectsProjectIdResponse401
    | DeleteSpacesSpaceIdProjectsProjectIdResponse403
    | DeleteSpacesSpaceIdProjectsProjectIdResponse404
    | DeleteSpacesSpaceIdProjectsProjectIdResponse409
    | DeleteSpacesSpaceIdProjectsProjectIdResponse422
]:
    """Delete a project and its apps then databases (typed confirm = project name; cascades; backups
    survive; last project protected; 202).

     Delete a project and its apps then databases (typed confirm = project name; cascades; backups
    survive; last project protected; 202). Requires the `cube` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str):  Example: projectId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdProjectsProjectIdResponse200 | DeleteSpacesSpaceIdProjectsProjectIdResponse400 | DeleteSpacesSpaceIdProjectsProjectIdResponse401 | DeleteSpacesSpaceIdProjectsProjectIdResponse403 | DeleteSpacesSpaceIdProjectsProjectIdResponse404 | DeleteSpacesSpaceIdProjectsProjectIdResponse409 | DeleteSpacesSpaceIdProjectsProjectIdResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        project_id=project_id,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    project_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdProjectsProjectIdResponse200
    | DeleteSpacesSpaceIdProjectsProjectIdResponse400
    | DeleteSpacesSpaceIdProjectsProjectIdResponse401
    | DeleteSpacesSpaceIdProjectsProjectIdResponse403
    | DeleteSpacesSpaceIdProjectsProjectIdResponse404
    | DeleteSpacesSpaceIdProjectsProjectIdResponse409
    | DeleteSpacesSpaceIdProjectsProjectIdResponse422
    | None
):
    """Delete a project and its apps then databases (typed confirm = project name; cascades; backups
    survive; last project protected; 202).

     Delete a project and its apps then databases (typed confirm = project name; cascades; backups
    survive; last project protected; 202). Requires the `cube` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        project_id (str):  Example: projectId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdProjectsProjectIdResponse200 | DeleteSpacesSpaceIdProjectsProjectIdResponse400 | DeleteSpacesSpaceIdProjectsProjectIdResponse401 | DeleteSpacesSpaceIdProjectsProjectIdResponse403 | DeleteSpacesSpaceIdProjectsProjectIdResponse404 | DeleteSpacesSpaceIdProjectsProjectIdResponse409 | DeleteSpacesSpaceIdProjectsProjectIdResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            project_id=project_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
