from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_deployments_deployment_id_logs_response_200 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200,
)
from ...models.get_spaces_space_id_deployments_deployment_id_logs_response_400 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse400,
)
from ...models.get_spaces_space_id_deployments_deployment_id_logs_response_401 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse401,
)
from ...models.get_spaces_space_id_deployments_deployment_id_logs_response_403 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse403,
)
from ...models.get_spaces_space_id_deployments_deployment_id_logs_response_404 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse404,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    deployment_id: str,
    *,
    limit: int | Unset = 200,
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
    before_line: int | Unset = UNSET,
    max_chars: int | Unset = 100000,
    since: str | Unset = UNSET,
    until: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["limit"] = limit

    params["tail"] = tail

    params["afterLine"] = after_line

    params["beforeLine"] = before_line

    params["maxChars"] = max_chars

    params["since"] = since

    params["until"] = until

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/deployments/{deployment_id}/logs".format(
            space_id=quote(str(space_id), safe=""),
            deployment_id=quote(str(deployment_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse404.from_dict(
            response.json()
        )

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse404
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    deployment_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 200,
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
    before_line: int | Unset = UNSET,
    max_chars: int | Unset = 100000,
    since: str | Unset = UNSET,
    until: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse404
]:
    """Deployment log page (build and deploy stages with timestamps; poll until done; 100k character cap).

     Deployment log page (build and deploy stages with timestamps; poll until done; 100k character cap).
    Requires the `Deployments` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.
        limit (int | Unset):  Default: 200.
        tail (int | Unset):  Default: 200.
        after_line (int | Unset):  Default: 0.
        before_line (int | Unset):
        max_chars (int | Unset):  Default: 100000.
        since (str | Unset):
        until (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse400 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse401 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse403 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        deployment_id=deployment_id,
        limit=limit,
        tail=tail,
        after_line=after_line,
        before_line=before_line,
        max_chars=max_chars,
        since=since,
        until=until,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    deployment_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 200,
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
    before_line: int | Unset = UNSET,
    max_chars: int | Unset = 100000,
    since: str | Unset = UNSET,
    until: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse404
    | None
):
    """Deployment log page (build and deploy stages with timestamps; poll until done; 100k character cap).

     Deployment log page (build and deploy stages with timestamps; poll until done; 100k character cap).
    Requires the `Deployments` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.
        limit (int | Unset):  Default: 200.
        tail (int | Unset):  Default: 200.
        after_line (int | Unset):  Default: 0.
        before_line (int | Unset):
        max_chars (int | Unset):  Default: 100000.
        since (str | Unset):
        until (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse400 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse401 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse403 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse404
    """

    return sync_detailed(
        space_id=space_id,
        deployment_id=deployment_id,
        client=client,
        limit=limit,
        tail=tail,
        after_line=after_line,
        before_line=before_line,
        max_chars=max_chars,
        since=since,
        until=until,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    deployment_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 200,
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
    before_line: int | Unset = UNSET,
    max_chars: int | Unset = 100000,
    since: str | Unset = UNSET,
    until: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse404
]:
    """Deployment log page (build and deploy stages with timestamps; poll until done; 100k character cap).

     Deployment log page (build and deploy stages with timestamps; poll until done; 100k character cap).
    Requires the `Deployments` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.
        limit (int | Unset):  Default: 200.
        tail (int | Unset):  Default: 200.
        after_line (int | Unset):  Default: 0.
        before_line (int | Unset):
        max_chars (int | Unset):  Default: 100000.
        since (str | Unset):
        until (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse400 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse401 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse403 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        deployment_id=deployment_id,
        limit=limit,
        tail=tail,
        after_line=after_line,
        before_line=before_line,
        max_chars=max_chars,
        since=since,
        until=until,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    deployment_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 200,
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
    before_line: int | Unset = UNSET,
    max_chars: int | Unset = 100000,
    since: str | Unset = UNSET,
    until: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse404
    | None
):
    """Deployment log page (build and deploy stages with timestamps; poll until done; 100k character cap).

     Deployment log page (build and deploy stages with timestamps; poll until done; 100k character cap).
    Requires the `Deployments` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.
        limit (int | Unset):  Default: 200.
        tail (int | Unset):  Default: 200.
        after_line (int | Unset):  Default: 0.
        before_line (int | Unset):
        max_chars (int | Unset):  Default: 100000.
        since (str | Unset):
        until (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse200 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse400 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse401 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse403 | GetSpacesSpaceIdDeploymentsDeploymentIdLogsResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            deployment_id=deployment_id,
            client=client,
            limit=limit,
            tail=tail,
            after_line=after_line,
            before_line=before_line,
            max_chars=max_chars,
            since=since,
            until=until,
        )
    ).parsed
