from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_webhooks_endpoint_id_deliveries_response_200 import (
    GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200,
)
from ...models.get_spaces_space_id_webhooks_endpoint_id_deliveries_response_403 import (
    GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    endpoint_id: str,
    *,
    limit: int | Unset = 50,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["limit"] = limit

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/webhooks/{endpoint_id}/deliveries".format(
            space_id=quote(str(space_id), safe=""),
            endpoint_id=quote(str(endpoint_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200
    | GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403
    | None
):
    if response.status_code == 200:
        response_200 = (
            GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 403:
        response_403 = (
            GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403.from_dict(
                response.json()
            )
        )

        return response_403

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200
    | GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    endpoint_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 50,
) -> Response[
    GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200
    | GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403
]:
    """Last 30 days of webhook delivery history (max 100)

    Args:
        space_id (str):
        endpoint_id (str):
        limit (int | Unset):  Default: 50.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200 | GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        endpoint_id=endpoint_id,
        limit=limit,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    endpoint_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 50,
) -> (
    GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200
    | GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403
    | None
):
    """Last 30 days of webhook delivery history (max 100)

    Args:
        space_id (str):
        endpoint_id (str):
        limit (int | Unset):  Default: 50.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200 | GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403
    """

    return sync_detailed(
        space_id=space_id,
        endpoint_id=endpoint_id,
        client=client,
        limit=limit,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    endpoint_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 50,
) -> Response[
    GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200
    | GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403
]:
    """Last 30 days of webhook delivery history (max 100)

    Args:
        space_id (str):
        endpoint_id (str):
        limit (int | Unset):  Default: 50.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200 | GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        endpoint_id=endpoint_id,
        limit=limit,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    endpoint_id: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 50,
) -> (
    GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200
    | GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403
    | None
):
    """Last 30 days of webhook delivery history (max 100)

    Args:
        space_id (str):
        endpoint_id (str):
        limit (int | Unset):  Default: 50.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse200 | GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            endpoint_id=endpoint_id,
            client=client,
            limit=limit,
        )
    ).parsed
