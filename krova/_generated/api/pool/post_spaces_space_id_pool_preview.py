from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.post_spaces_space_id_pool_preview_body import (
    PostSpacesSpaceIdPoolPreviewBody,
)
from ...models.post_spaces_space_id_pool_preview_response_200 import (
    PostSpacesSpaceIdPoolPreviewResponse200,
)
from ...models.post_spaces_space_id_pool_preview_response_403 import (
    PostSpacesSpaceIdPoolPreviewResponse403,
)
from ...models.post_spaces_space_id_pool_preview_response_404 import (
    PostSpacesSpaceIdPoolPreviewResponse404,
)
from ...models.post_spaces_space_id_pool_preview_response_409 import (
    PostSpacesSpaceIdPoolPreviewResponse409,
)
from ...models.post_spaces_space_id_pool_preview_response_422 import (
    PostSpacesSpaceIdPoolPreviewResponse422,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    *,
    body: PostSpacesSpaceIdPoolPreviewBody,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/pool/preview".format(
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
    | PostSpacesSpaceIdPoolPreviewResponse200
    | PostSpacesSpaceIdPoolPreviewResponse403
    | PostSpacesSpaceIdPoolPreviewResponse404
    | PostSpacesSpaceIdPoolPreviewResponse409
    | PostSpacesSpaceIdPoolPreviewResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdPoolPreviewResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = Error.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdPoolPreviewResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PostSpacesSpaceIdPoolPreviewResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdPoolPreviewResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdPoolPreviewResponse422.from_dict(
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
    Error
    | PostSpacesSpaceIdPoolPreviewResponse200
    | PostSpacesSpaceIdPoolPreviewResponse403
    | PostSpacesSpaceIdPoolPreviewResponse404
    | PostSpacesSpaceIdPoolPreviewResponse409
    | PostSpacesSpaceIdPoolPreviewResponse422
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
    body: PostSpacesSpaceIdPoolPreviewBody,
) -> Response[
    Error
    | PostSpacesSpaceIdPoolPreviewResponse200
    | PostSpacesSpaceIdPoolPreviewResponse403
    | PostSpacesSpaceIdPoolPreviewResponse404
    | PostSpacesSpaceIdPoolPreviewResponse409
    | PostSpacesSpaceIdPoolPreviewResponse422
]:
    """Preview a Sandbox Pool change

     Prices a pool size without changing anything: what kind of change it is, the monthly price of the
    size, what it charges now (prorated to the day for an increase), what applies at the end of the
    period and what the next renewal charges. A decrease that the space's usage would block is refused
    with the same 409 as the real change, so the refusal can be shown before the customer confirms.
    Needs `billing.view`.

    Args:
        space_id (str):
        body (PostSpacesSpaceIdPoolPreviewBody): The pool size to price. Example: {'vcpu': 2,
            'diskGb': 40}.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PostSpacesSpaceIdPoolPreviewResponse200 | PostSpacesSpaceIdPoolPreviewResponse403 | PostSpacesSpaceIdPoolPreviewResponse404 | PostSpacesSpaceIdPoolPreviewResponse409 | PostSpacesSpaceIdPoolPreviewResponse422]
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
    body: PostSpacesSpaceIdPoolPreviewBody,
) -> (
    Error
    | PostSpacesSpaceIdPoolPreviewResponse200
    | PostSpacesSpaceIdPoolPreviewResponse403
    | PostSpacesSpaceIdPoolPreviewResponse404
    | PostSpacesSpaceIdPoolPreviewResponse409
    | PostSpacesSpaceIdPoolPreviewResponse422
    | None
):
    """Preview a Sandbox Pool change

     Prices a pool size without changing anything: what kind of change it is, the monthly price of the
    size, what it charges now (prorated to the day for an increase), what applies at the end of the
    period and what the next renewal charges. A decrease that the space's usage would block is refused
    with the same 409 as the real change, so the refusal can be shown before the customer confirms.
    Needs `billing.view`.

    Args:
        space_id (str):
        body (PostSpacesSpaceIdPoolPreviewBody): The pool size to price. Example: {'vcpu': 2,
            'diskGb': 40}.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PostSpacesSpaceIdPoolPreviewResponse200 | PostSpacesSpaceIdPoolPreviewResponse403 | PostSpacesSpaceIdPoolPreviewResponse404 | PostSpacesSpaceIdPoolPreviewResponse409 | PostSpacesSpaceIdPoolPreviewResponse422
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
    body: PostSpacesSpaceIdPoolPreviewBody,
) -> Response[
    Error
    | PostSpacesSpaceIdPoolPreviewResponse200
    | PostSpacesSpaceIdPoolPreviewResponse403
    | PostSpacesSpaceIdPoolPreviewResponse404
    | PostSpacesSpaceIdPoolPreviewResponse409
    | PostSpacesSpaceIdPoolPreviewResponse422
]:
    """Preview a Sandbox Pool change

     Prices a pool size without changing anything: what kind of change it is, the monthly price of the
    size, what it charges now (prorated to the day for an increase), what applies at the end of the
    period and what the next renewal charges. A decrease that the space's usage would block is refused
    with the same 409 as the real change, so the refusal can be shown before the customer confirms.
    Needs `billing.view`.

    Args:
        space_id (str):
        body (PostSpacesSpaceIdPoolPreviewBody): The pool size to price. Example: {'vcpu': 2,
            'diskGb': 40}.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PostSpacesSpaceIdPoolPreviewResponse200 | PostSpacesSpaceIdPoolPreviewResponse403 | PostSpacesSpaceIdPoolPreviewResponse404 | PostSpacesSpaceIdPoolPreviewResponse409 | PostSpacesSpaceIdPoolPreviewResponse422]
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
    body: PostSpacesSpaceIdPoolPreviewBody,
) -> (
    Error
    | PostSpacesSpaceIdPoolPreviewResponse200
    | PostSpacesSpaceIdPoolPreviewResponse403
    | PostSpacesSpaceIdPoolPreviewResponse404
    | PostSpacesSpaceIdPoolPreviewResponse409
    | PostSpacesSpaceIdPoolPreviewResponse422
    | None
):
    """Preview a Sandbox Pool change

     Prices a pool size without changing anything: what kind of change it is, the monthly price of the
    size, what it charges now (prorated to the day for an increase), what applies at the end of the
    period and what the next renewal charges. A decrease that the space's usage would block is refused
    with the same 409 as the real change, so the refusal can be shown before the customer confirms.
    Needs `billing.view`.

    Args:
        space_id (str):
        body (PostSpacesSpaceIdPoolPreviewBody): The pool size to price. Example: {'vcpu': 2,
            'diskGb': 40}.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PostSpacesSpaceIdPoolPreviewResponse200 | PostSpacesSpaceIdPoolPreviewResponse403 | PostSpacesSpaceIdPoolPreviewResponse404 | PostSpacesSpaceIdPoolPreviewResponse409 | PostSpacesSpaceIdPoolPreviewResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            body=body,
        )
    ).parsed
