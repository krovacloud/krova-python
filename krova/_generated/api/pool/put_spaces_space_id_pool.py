from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.put_spaces_space_id_pool_body import PutSpacesSpaceIdPoolBody
from ...models.put_spaces_space_id_pool_response_200 import (
    PutSpacesSpaceIdPoolResponse200,
)
from ...models.put_spaces_space_id_pool_response_402 import (
    PutSpacesSpaceIdPoolResponse402,
)
from ...models.put_spaces_space_id_pool_response_403 import (
    PutSpacesSpaceIdPoolResponse403,
)
from ...models.put_spaces_space_id_pool_response_404 import (
    PutSpacesSpaceIdPoolResponse404,
)
from ...models.put_spaces_space_id_pool_response_409 import (
    PutSpacesSpaceIdPoolResponse409,
)
from ...models.put_spaces_space_id_pool_response_422 import (
    PutSpacesSpaceIdPoolResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    *,
    body: PutSpacesSpaceIdPoolBody,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/spaces/{space_id}/pool".format(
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
    | PutSpacesSpaceIdPoolResponse200
    | PutSpacesSpaceIdPoolResponse402
    | PutSpacesSpaceIdPoolResponse403
    | PutSpacesSpaceIdPoolResponse404
    | PutSpacesSpaceIdPoolResponse409
    | PutSpacesSpaceIdPoolResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PutSpacesSpaceIdPoolResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = Error.from_dict(response.json())

        return response_401

    if response.status_code == 402:
        response_402 = PutSpacesSpaceIdPoolResponse402.from_dict(response.json())

        return response_402

    if response.status_code == 403:
        response_403 = PutSpacesSpaceIdPoolResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = PutSpacesSpaceIdPoolResponse404.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = PutSpacesSpaceIdPoolResponse409.from_dict(response.json())

        return response_409

    if response.status_code == 422:
        response_422 = PutSpacesSpaceIdPoolResponse422.from_dict(response.json())

        return response_422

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
    Error
    | PutSpacesSpaceIdPoolResponse200
    | PutSpacesSpaceIdPoolResponse402
    | PutSpacesSpaceIdPoolResponse403
    | PutSpacesSpaceIdPoolResponse404
    | PutSpacesSpaceIdPoolResponse409
    | PutSpacesSpaceIdPoolResponse422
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
    body: PutSpacesSpaceIdPoolBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    Error
    | PutSpacesSpaceIdPoolResponse200
    | PutSpacesSpaceIdPoolResponse402
    | PutSpacesSpaceIdPoolResponse403
    | PutSpacesSpaceIdPoolResponse404
    | PutSpacesSpaceIdPoolResponse409
    | PutSpacesSpaceIdPoolResponse422
]:
    """Set the space's Sandbox Pool

     Buys the first pool, or resizes it, by vCPU and GB of disk. The first purchase starts the pool's one
    anniversary and is charged in full. An increase is charged at once for the difference prorated to
    the day and takes effect immediately. A decrease takes effect at the end of the period and is
    refused while the space uses more than the new size. Sending 0 and 0 cancels the pool at the end of
    the period; nothing is deleted. `Idempotency-Key` deduplicates the request itself (the documented
    replay and 422 reuse rules); `requestId` remains the charge ledger key so the same id never charges
    twice. The charge draws on the plan credit first, then the balance, then the saved card for any
    shortfall. A refusal sent to a key whose member lacks `billing.view` carries no amounts. Needs the
    `billing.manage` and `billing.view` permissions, and writes an audit-log entry. A key limited to one
    Cube is refused with 403 `forbidden_cube_scoped_key`.

    Args:
        space_id (str):
        idempotency_key (str | Unset):
        body (PutSpacesSpaceIdPoolBody): The pool size to set. Example: {'diskGb': 40, 'vcpu': 2}.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PutSpacesSpaceIdPoolResponse200 | PutSpacesSpaceIdPoolResponse402 | PutSpacesSpaceIdPoolResponse403 | PutSpacesSpaceIdPoolResponse404 | PutSpacesSpaceIdPoolResponse409 | PutSpacesSpaceIdPoolResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        body=body,
        idempotency_key=idempotency_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PutSpacesSpaceIdPoolBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    Error
    | PutSpacesSpaceIdPoolResponse200
    | PutSpacesSpaceIdPoolResponse402
    | PutSpacesSpaceIdPoolResponse403
    | PutSpacesSpaceIdPoolResponse404
    | PutSpacesSpaceIdPoolResponse409
    | PutSpacesSpaceIdPoolResponse422
    | None
):
    """Set the space's Sandbox Pool

     Buys the first pool, or resizes it, by vCPU and GB of disk. The first purchase starts the pool's one
    anniversary and is charged in full. An increase is charged at once for the difference prorated to
    the day and takes effect immediately. A decrease takes effect at the end of the period and is
    refused while the space uses more than the new size. Sending 0 and 0 cancels the pool at the end of
    the period; nothing is deleted. `Idempotency-Key` deduplicates the request itself (the documented
    replay and 422 reuse rules); `requestId` remains the charge ledger key so the same id never charges
    twice. The charge draws on the plan credit first, then the balance, then the saved card for any
    shortfall. A refusal sent to a key whose member lacks `billing.view` carries no amounts. Needs the
    `billing.manage` and `billing.view` permissions, and writes an audit-log entry. A key limited to one
    Cube is refused with 403 `forbidden_cube_scoped_key`.

    Args:
        space_id (str):
        idempotency_key (str | Unset):
        body (PutSpacesSpaceIdPoolBody): The pool size to set. Example: {'diskGb': 40, 'vcpu': 2}.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PutSpacesSpaceIdPoolResponse200 | PutSpacesSpaceIdPoolResponse402 | PutSpacesSpaceIdPoolResponse403 | PutSpacesSpaceIdPoolResponse404 | PutSpacesSpaceIdPoolResponse409 | PutSpacesSpaceIdPoolResponse422
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
        body=body,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PutSpacesSpaceIdPoolBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    Error
    | PutSpacesSpaceIdPoolResponse200
    | PutSpacesSpaceIdPoolResponse402
    | PutSpacesSpaceIdPoolResponse403
    | PutSpacesSpaceIdPoolResponse404
    | PutSpacesSpaceIdPoolResponse409
    | PutSpacesSpaceIdPoolResponse422
]:
    """Set the space's Sandbox Pool

     Buys the first pool, or resizes it, by vCPU and GB of disk. The first purchase starts the pool's one
    anniversary and is charged in full. An increase is charged at once for the difference prorated to
    the day and takes effect immediately. A decrease takes effect at the end of the period and is
    refused while the space uses more than the new size. Sending 0 and 0 cancels the pool at the end of
    the period; nothing is deleted. `Idempotency-Key` deduplicates the request itself (the documented
    replay and 422 reuse rules); `requestId` remains the charge ledger key so the same id never charges
    twice. The charge draws on the plan credit first, then the balance, then the saved card for any
    shortfall. A refusal sent to a key whose member lacks `billing.view` carries no amounts. Needs the
    `billing.manage` and `billing.view` permissions, and writes an audit-log entry. A key limited to one
    Cube is refused with 403 `forbidden_cube_scoped_key`.

    Args:
        space_id (str):
        idempotency_key (str | Unset):
        body (PutSpacesSpaceIdPoolBody): The pool size to set. Example: {'diskGb': 40, 'vcpu': 2}.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | PutSpacesSpaceIdPoolResponse200 | PutSpacesSpaceIdPoolResponse402 | PutSpacesSpaceIdPoolResponse403 | PutSpacesSpaceIdPoolResponse404 | PutSpacesSpaceIdPoolResponse409 | PutSpacesSpaceIdPoolResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        body=body,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PutSpacesSpaceIdPoolBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    Error
    | PutSpacesSpaceIdPoolResponse200
    | PutSpacesSpaceIdPoolResponse402
    | PutSpacesSpaceIdPoolResponse403
    | PutSpacesSpaceIdPoolResponse404
    | PutSpacesSpaceIdPoolResponse409
    | PutSpacesSpaceIdPoolResponse422
    | None
):
    """Set the space's Sandbox Pool

     Buys the first pool, or resizes it, by vCPU and GB of disk. The first purchase starts the pool's one
    anniversary and is charged in full. An increase is charged at once for the difference prorated to
    the day and takes effect immediately. A decrease takes effect at the end of the period and is
    refused while the space uses more than the new size. Sending 0 and 0 cancels the pool at the end of
    the period; nothing is deleted. `Idempotency-Key` deduplicates the request itself (the documented
    replay and 422 reuse rules); `requestId` remains the charge ledger key so the same id never charges
    twice. The charge draws on the plan credit first, then the balance, then the saved card for any
    shortfall. A refusal sent to a key whose member lacks `billing.view` carries no amounts. Needs the
    `billing.manage` and `billing.view` permissions, and writes an audit-log entry. A key limited to one
    Cube is refused with 403 `forbidden_cube_scoped_key`.

    Args:
        space_id (str):
        idempotency_key (str | Unset):
        body (PutSpacesSpaceIdPoolBody): The pool size to set. Example: {'diskGb': 40, 'vcpu': 2}.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | PutSpacesSpaceIdPoolResponse200 | PutSpacesSpaceIdPoolResponse402 | PutSpacesSpaceIdPoolResponse403 | PutSpacesSpaceIdPoolResponse404 | PutSpacesSpaceIdPoolResponse409 | PutSpacesSpaceIdPoolResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            body=body,
            idempotency_key=idempotency_key,
        )
    ).parsed
