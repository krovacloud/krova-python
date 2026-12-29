from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_deployments_deployment_id_cancel_response_200 import (
    PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse200,
)
from ...models.post_spaces_space_id_deployments_deployment_id_cancel_response_400 import (
    PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse400,
)
from ...models.post_spaces_space_id_deployments_deployment_id_cancel_response_401 import (
    PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse401,
)
from ...models.post_spaces_space_id_deployments_deployment_id_cancel_response_403 import (
    PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse403,
)
from ...models.post_spaces_space_id_deployments_deployment_id_cancel_response_404 import (
    PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse404,
)
from ...models.post_spaces_space_id_deployments_deployment_id_cancel_response_409 import (
    PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse409,
)
from ...models.post_spaces_space_id_deployments_deployment_id_cancel_response_422 import (
    PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    deployment_id: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/deployments/{deployment_id}/cancel".format(
            space_id=quote(str(space_id), safe=""),
            deployment_id=quote(str(deployment_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse200
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse400
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse401
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse403
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse404
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse409
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse422
    | None
):
    if response.status_code == 200:
        response_200 = (
            PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse200.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 400:
        response_400 = (
            PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse400.from_dict(
                response.json()
            )
        )

        return response_400

    if response.status_code == 401:
        response_401 = (
            PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse401.from_dict(
                response.json()
            )
        )

        return response_401

    if response.status_code == 403:
        response_403 = (
            PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse403.from_dict(
                response.json()
            )
        )

        return response_403

    if response.status_code == 404:
        response_404 = (
            PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse404.from_dict(
                response.json()
            )
        )

        return response_404

    if response.status_code == 409:
        response_409 = (
            PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse409.from_dict(
                response.json()
            )
        )

        return response_409

    if response.status_code == 422:
        response_422 = (
            PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse422.from_dict(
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
    PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse200
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse400
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse401
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse403
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse404
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse409
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse422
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
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse200
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse400
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse401
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse403
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse404
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse409
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse422
]:
    """Cancel a queued or running deployment.

     Cancel a queued or running deployment. Requires the `Deployments` permissions and an API key scope
    per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse200 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse400 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse401 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse403 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse404 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse409 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        deployment_id=deployment_id,
        idempotency_key=idempotency_key,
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
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse200
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse400
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse401
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse403
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse404
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse409
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse422
    | None
):
    """Cancel a queued or running deployment.

     Cancel a queued or running deployment. Requires the `Deployments` permissions and an API key scope
    per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse200 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse400 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse401 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse403 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse404 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse409 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse422
    """

    return sync_detailed(
        space_id=space_id,
        deployment_id=deployment_id,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    deployment_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse200
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse400
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse401
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse403
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse404
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse409
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse422
]:
    """Cancel a queued or running deployment.

     Cancel a queued or running deployment. Requires the `Deployments` permissions and an API key scope
    per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse200 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse400 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse401 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse403 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse404 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse409 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        deployment_id=deployment_id,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    deployment_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse200
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse400
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse401
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse403
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse404
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse409
    | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse422
    | None
):
    """Cancel a queued or running deployment.

     Cancel a queued or running deployment. Requires the `Deployments` permissions and an API key scope
    per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        deployment_id (str):  Example: deploymentId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse200 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse400 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse401 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse403 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse404 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse409 | PostSpacesSpaceIdDeploymentsDeploymentIdCancelResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            deployment_id=deployment_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
