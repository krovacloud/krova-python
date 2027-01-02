from http import HTTPStatus
from typing import Any

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.get_space_response_403 import GetSpaceResponse403
from ...models.space import Space
from ...types import Response


def _get_kwargs() -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/space",
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Error | GetSpaceResponse403 | Space | None:
    if response.status_code == 200:
        response_200 = Space.from_dict(response.json())

        return response_200

    if response.status_code == 401:
        response_401 = Error.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = GetSpaceResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Error | GetSpaceResponse403 | Space]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
) -> Response[Error | GetSpaceResponse403 | Space]:
    """Resolve the space this API key is scoped to

     Returns the single space the API key belongs to. Lets a client auto-resolve the space id from the
    key alone (no spaceId in the URL). `apiKey` carries the name and expiry of the key that made the
    request. `tier` is the plan slug (null for a space with no plan, once the Sandbox Pool has
    launched); `plan` is the Cube plan (null when the space is not on one) with its term, period end and
    included usage left. `pool` is the space's Sandbox Pool (null when it has none), separate from
    `plan`: a plan gives credit and features, never a pool. `productMode` is `legacy` or `app_platform`,
    and `cube` carries the workspace's base Cube (`{id, state, sold: {vcpus, ramMb, diskGb}}`) or null
    when it has none. An API key limited to one Cube may call this for its own space; the response lists
    no Cubes, members or other keys, `includedUsageRemainingUsd` is always null for it, and `pool` is
    left out.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GetSpaceResponse403 | Space]
    """

    kwargs = _get_kwargs()

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
) -> Error | GetSpaceResponse403 | Space | None:
    """Resolve the space this API key is scoped to

     Returns the single space the API key belongs to. Lets a client auto-resolve the space id from the
    key alone (no spaceId in the URL). `apiKey` carries the name and expiry of the key that made the
    request. `tier` is the plan slug (null for a space with no plan, once the Sandbox Pool has
    launched); `plan` is the Cube plan (null when the space is not on one) with its term, period end and
    included usage left. `pool` is the space's Sandbox Pool (null when it has none), separate from
    `plan`: a plan gives credit and features, never a pool. `productMode` is `legacy` or `app_platform`,
    and `cube` carries the workspace's base Cube (`{id, state, sold: {vcpus, ramMb, diskGb}}`) or null
    when it has none. An API key limited to one Cube may call this for its own space; the response lists
    no Cubes, members or other keys, `includedUsageRemainingUsd` is always null for it, and `pool` is
    left out.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GetSpaceResponse403 | Space
    """

    return sync_detailed(
        client=client,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
) -> Response[Error | GetSpaceResponse403 | Space]:
    """Resolve the space this API key is scoped to

     Returns the single space the API key belongs to. Lets a client auto-resolve the space id from the
    key alone (no spaceId in the URL). `apiKey` carries the name and expiry of the key that made the
    request. `tier` is the plan slug (null for a space with no plan, once the Sandbox Pool has
    launched); `plan` is the Cube plan (null when the space is not on one) with its term, period end and
    included usage left. `pool` is the space's Sandbox Pool (null when it has none), separate from
    `plan`: a plan gives credit and features, never a pool. `productMode` is `legacy` or `app_platform`,
    and `cube` carries the workspace's base Cube (`{id, state, sold: {vcpus, ramMb, diskGb}}`) or null
    when it has none. An API key limited to one Cube may call this for its own space; the response lists
    no Cubes, members or other keys, `includedUsageRemainingUsd` is always null for it, and `pool` is
    left out.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GetSpaceResponse403 | Space]
    """

    kwargs = _get_kwargs()

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
) -> Error | GetSpaceResponse403 | Space | None:
    """Resolve the space this API key is scoped to

     Returns the single space the API key belongs to. Lets a client auto-resolve the space id from the
    key alone (no spaceId in the URL). `apiKey` carries the name and expiry of the key that made the
    request. `tier` is the plan slug (null for a space with no plan, once the Sandbox Pool has
    launched); `plan` is the Cube plan (null when the space is not on one) with its term, period end and
    included usage left. `pool` is the space's Sandbox Pool (null when it has none), separate from
    `plan`: a plan gives credit and features, never a pool. `productMode` is `legacy` or `app_platform`,
    and `cube` carries the workspace's base Cube (`{id, state, sold: {vcpus, ramMb, diskGb}}`) or null
    when it has none. An API key limited to one Cube may call this for its own space; the response lists
    no Cubes, members or other keys, `includedUsageRemainingUsd` is always null for it, and `pool` is
    left out.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GetSpaceResponse403 | Space
    """

    return (
        await asyncio_detailed(
            client=client,
        )
    ).parsed
