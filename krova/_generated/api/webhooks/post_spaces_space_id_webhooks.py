from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.post_spaces_space_id_webhooks_body import PostSpacesSpaceIdWebhooksBody
from ...models.post_spaces_space_id_webhooks_response_201 import (
    PostSpacesSpaceIdWebhooksResponse201,
)
from ...models.post_spaces_space_id_webhooks_response_403 import (
    PostSpacesSpaceIdWebhooksResponse403,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    *,
    body: PostSpacesSpaceIdWebhooksBody,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/webhooks".format(
            space_id=quote(str(space_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    Error
    | PostSpacesSpaceIdWebhooksResponse201
    | PostSpacesSpaceIdWebhooksResponse403
    | None
):
    if response.status_code == 201:
        response_201 = PostSpacesSpaceIdWebhooksResponse201.from_dict(response.json())

        return response_201

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdWebhooksResponse403.from_dict(response.json())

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
    Error | PostSpacesSpaceIdWebhooksResponse201 | PostSpacesSpaceIdWebhooksResponse403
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
    body: PostSpacesSpaceIdWebhooksBody,
) -> Response[
    Error | PostSpacesSpaceIdWebhooksResponse201 | PostSpacesSpaceIdWebhooksResponse403
]:
    """Create a webhook endpoint (signing secret returned once)

    Args:
        space_id (str):
        body (PostSpacesSpaceIdWebhooksBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PostSpacesSpaceIdWebhooksResponse201 | PostSpacesSpaceIdWebhooksResponse403]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdWebhooksBody,
) -> (
    Error
    | PostSpacesSpaceIdWebhooksResponse201
    | PostSpacesSpaceIdWebhooksResponse403
    | None
):
    """Create a webhook endpoint (signing secret returned once)

    Args:
        space_id (str):
        body (PostSpacesSpaceIdWebhooksBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PostSpacesSpaceIdWebhooksResponse201 | PostSpacesSpaceIdWebhooksResponse403
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdWebhooksBody,
) -> Response[
    Error | PostSpacesSpaceIdWebhooksResponse201 | PostSpacesSpaceIdWebhooksResponse403
]:
    """Create a webhook endpoint (signing secret returned once)

    Args:
        space_id (str):
        body (PostSpacesSpaceIdWebhooksBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PostSpacesSpaceIdWebhooksResponse201 | PostSpacesSpaceIdWebhooksResponse403]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PostSpacesSpaceIdWebhooksBody,
) -> (
    Error
    | PostSpacesSpaceIdWebhooksResponse201
    | PostSpacesSpaceIdWebhooksResponse403
    | None
):
    """Create a webhook endpoint (signing secret returned once)

    Args:
        space_id (str):
        body (PostSpacesSpaceIdWebhooksBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PostSpacesSpaceIdWebhooksResponse201 | PostSpacesSpaceIdWebhooksResponse403
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            body=body,
        )
    ).parsed
