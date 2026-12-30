from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_deployments_deployment_id_build_logs_response_200 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse200,
)
from ...models.get_spaces_space_id_deployments_deployment_id_build_logs_response_400 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse400,
)
from ...models.get_spaces_space_id_deployments_deployment_id_build_logs_response_401 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse401,
)
from ...models.get_spaces_space_id_deployments_deployment_id_build_logs_response_403 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse403,
)
from ...models.get_spaces_space_id_deployments_deployment_id_build_logs_response_404 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse404,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    deployment_id: str,
    *,
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["tail"] = tail

    params["afterLine"] = after_line

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/deployments/{deployment_id}/build-logs".format(
            space_id=quote(str(space_id), safe=""),
            deployment_id=quote(str(deployment_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse404
    | None
):
    if response.status_code == 200:
        response_200 = (
            GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse200.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 400:
        response_400 = (
            GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse400.from_dict(
                response.json()
            )
        )

        return response_400

    if response.status_code == 401:
        response_401 = (
            GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse401.from_dict(
                response.json()
            )
        )

        return response_401

    if response.status_code == 403:
        response_403 = (
            GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse403.from_dict(
                response.json()
            )
        )

        return response_403

    if response.status_code == 404:
        response_404 = (
            GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse404.from_dict(
                response.json()
            )
        )

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse404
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
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
) -> Response[
    GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse404
]:
    """Build log page for the deployment's build (numbered redacted lines, tail/afterLine, 100k character
    cap, 30-day retention; 409 build_logs_unavailable when absent or pruned).

     Build log page for the deployment's build (numbered redacted lines, tail/afterLine, 100k character
    cap, 30-day retention; 409 build_logs_unavailable when absent or pruned). Requires the `Deployments`
    permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.
        tail (int | Unset):  Default: 200.
        after_line (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse200 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse400 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse401 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse403 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        deployment_id=deployment_id,
        tail=tail,
        after_line=after_line,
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
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
) -> (
    GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse404
    | None
):
    """Build log page for the deployment's build (numbered redacted lines, tail/afterLine, 100k character
    cap, 30-day retention; 409 build_logs_unavailable when absent or pruned).

     Build log page for the deployment's build (numbered redacted lines, tail/afterLine, 100k character
    cap, 30-day retention; 409 build_logs_unavailable when absent or pruned). Requires the `Deployments`
    permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.
        tail (int | Unset):  Default: 200.
        after_line (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse200 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse400 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse401 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse403 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse404
    """

    return sync_detailed(
        space_id=space_id,
        deployment_id=deployment_id,
        client=client,
        tail=tail,
        after_line=after_line,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    deployment_id: str,
    *,
    client: AuthenticatedClient | Client,
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
) -> Response[
    GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse404
]:
    """Build log page for the deployment's build (numbered redacted lines, tail/afterLine, 100k character
    cap, 30-day retention; 409 build_logs_unavailable when absent or pruned).

     Build log page for the deployment's build (numbered redacted lines, tail/afterLine, 100k character
    cap, 30-day retention; 409 build_logs_unavailable when absent or pruned). Requires the `Deployments`
    permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.
        tail (int | Unset):  Default: 200.
        after_line (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse200 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse400 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse401 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse403 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        deployment_id=deployment_id,
        tail=tail,
        after_line=after_line,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    deployment_id: str,
    *,
    client: AuthenticatedClient | Client,
    tail: int | Unset = 200,
    after_line: int | Unset = 0,
) -> (
    GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse404
    | None
):
    """Build log page for the deployment's build (numbered redacted lines, tail/afterLine, 100k character
    cap, 30-day retention; 409 build_logs_unavailable when absent or pruned).

     Build log page for the deployment's build (numbered redacted lines, tail/afterLine, 100k character
    cap, 30-day retention; 409 build_logs_unavailable when absent or pruned). Requires the `Deployments`
    permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.
        tail (int | Unset):  Default: 200.
        after_line (int | Unset):  Default: 0.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse200 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse400 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse401 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse403 | GetSpacesSpaceIdDeploymentsDeploymentIdBuildLogsResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            deployment_id=deployment_id,
            client=client,
            tail=tail,
            after_line=after_line,
        )
    ).parsed
