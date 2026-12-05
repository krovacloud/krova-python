from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.delete_spaces_space_id_webhooks_endpoint_id_response_200 import (
    DeleteSpacesSpaceIdWebhooksEndpointIdResponse200,
)
from ...models.delete_spaces_space_id_webhooks_endpoint_id_response_403 import (
    DeleteSpacesSpaceIdWebhooksEndpointIdResponse403,
)
from ...models.error import Error
from ...types import Response


def _get_kwargs(
    space_id: str,
    endpoint_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/spaces/{space_id}/webhooks/{endpoint_id}".format(
            space_id=quote(str(space_id), safe=""),
            endpoint_id=quote(str(endpoint_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    DeleteSpacesSpaceIdWebhooksEndpointIdResponse200
    | DeleteSpacesSpaceIdWebhooksEndpointIdResponse403
    | Error
    | None
):
    if response.status_code == 200:
        response_200 = DeleteSpacesSpaceIdWebhooksEndpointIdResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 403:
        response_403 = DeleteSpacesSpaceIdWebhooksEndpointIdResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 429:
        response_429 = Error.from_dict(response.json())

        return response_429

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    DeleteSpacesSpaceIdWebhooksEndpointIdResponse200
    | DeleteSpacesSpaceIdWebhooksEndpointIdResponse403
    | Error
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
) -> Response[
    DeleteSpacesSpaceIdWebhooksEndpointIdResponse200
    | DeleteSpacesSpaceIdWebhooksEndpointIdResponse403
    | Error
]:
    """Delete a webhook (cascades deliveries)

    Args:
        space_id (str):
        endpoint_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdWebhooksEndpointIdResponse200 | DeleteSpacesSpaceIdWebhooksEndpointIdResponse403 | Error]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        endpoint_id=endpoint_id,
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
) -> (
    DeleteSpacesSpaceIdWebhooksEndpointIdResponse200
    | DeleteSpacesSpaceIdWebhooksEndpointIdResponse403
    | Error
    | None
):
    """Delete a webhook (cascades deliveries)

    Args:
        space_id (str):
        endpoint_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdWebhooksEndpointIdResponse200 | DeleteSpacesSpaceIdWebhooksEndpointIdResponse403 | Error
    """

    return sync_detailed(
        space_id=space_id,
        endpoint_id=endpoint_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    endpoint_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    DeleteSpacesSpaceIdWebhooksEndpointIdResponse200
    | DeleteSpacesSpaceIdWebhooksEndpointIdResponse403
    | Error
]:
    """Delete a webhook (cascades deliveries)

    Args:
        space_id (str):
        endpoint_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdWebhooksEndpointIdResponse200 | DeleteSpacesSpaceIdWebhooksEndpointIdResponse403 | Error]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        endpoint_id=endpoint_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    endpoint_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    DeleteSpacesSpaceIdWebhooksEndpointIdResponse200
    | DeleteSpacesSpaceIdWebhooksEndpointIdResponse403
    | Error
    | None
):
    """Delete a webhook (cascades deliveries)

    Args:
        space_id (str):
        endpoint_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdWebhooksEndpointIdResponse200 | DeleteSpacesSpaceIdWebhooksEndpointIdResponse403 | Error
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            endpoint_id=endpoint_id,
            client=client,
        )
    ).parsed
