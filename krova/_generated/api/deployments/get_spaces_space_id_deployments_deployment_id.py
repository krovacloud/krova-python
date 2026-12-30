from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_deployments_deployment_id_response_200 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdResponse200,
)
from ...models.get_spaces_space_id_deployments_deployment_id_response_400 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdResponse400,
)
from ...models.get_spaces_space_id_deployments_deployment_id_response_401 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdResponse401,
)
from ...models.get_spaces_space_id_deployments_deployment_id_response_403 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdResponse403,
)
from ...models.get_spaces_space_id_deployments_deployment_id_response_404 import (
    GetSpacesSpaceIdDeploymentsDeploymentIdResponse404,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    deployment_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/deployments/{deployment_id}".format(
            space_id=quote(str(space_id), safe=""),
            deployment_id=quote(str(deployment_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdDeploymentsDeploymentIdResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdDeploymentsDeploymentIdResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdDeploymentsDeploymentIdResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdDeploymentsDeploymentIdResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdDeploymentsDeploymentIdResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdDeploymentsDeploymentIdResponse404.from_dict(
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
    GetSpacesSpaceIdDeploymentsDeploymentIdResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse404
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
) -> Response[
    GetSpacesSpaceIdDeploymentsDeploymentIdResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse404
]:
    """Deployment detail.

     Read one deployment with its step timeline, timings and duration, trigger and actor, source detail,
    release number and short digest, verify result, and error code with plain copy and one next step.
    Requires the `Deployments` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdDeploymentsDeploymentIdResponse200 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse400 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse401 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse403 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        deployment_id=deployment_id,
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
) -> (
    GetSpacesSpaceIdDeploymentsDeploymentIdResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse404
    | None
):
    """Deployment detail.

     Read one deployment with its step timeline, timings and duration, trigger and actor, source detail,
    release number and short digest, verify result, and error code with plain copy and one next step.
    Requires the `Deployments` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdDeploymentsDeploymentIdResponse200 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse400 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse401 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse403 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse404
    """

    return sync_detailed(
        space_id=space_id,
        deployment_id=deployment_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    deployment_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    GetSpacesSpaceIdDeploymentsDeploymentIdResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse404
]:
    """Deployment detail.

     Read one deployment with its step timeline, timings and duration, trigger and actor, source detail,
    release number and short digest, verify result, and error code with plain copy and one next step.
    Requires the `Deployments` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdDeploymentsDeploymentIdResponse200 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse400 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse401 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse403 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        deployment_id=deployment_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    deployment_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    GetSpacesSpaceIdDeploymentsDeploymentIdResponse200
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse400
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse401
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse403
    | GetSpacesSpaceIdDeploymentsDeploymentIdResponse404
    | None
):
    """Deployment detail.

     Read one deployment with its step timeline, timings and duration, trigger and actor, source detail,
    release number and short digest, verify result, and error code with plain copy and one next step.
    Requires the `Deployments` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdDeploymentsDeploymentIdResponse200 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse400 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse401 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse403 | GetSpacesSpaceIdDeploymentsDeploymentIdResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            deployment_id=deployment_id,
            client=client,
        )
    ).parsed
