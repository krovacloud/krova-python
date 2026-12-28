from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_backup_shares_response_200 import (
    GetSpacesSpaceIdBackupSharesResponse200,
)
from ...models.get_spaces_space_id_backup_shares_response_403 import (
    GetSpacesSpaceIdBackupSharesResponse403,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    *,
    page: int | Unset = 1,
    limit: int | Unset = 10,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["page"] = page

    params["limit"] = limit

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/backup-shares".format(
            space_id=quote(str(space_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdBackupSharesResponse200
    | GetSpacesSpaceIdBackupSharesResponse403
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdBackupSharesResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdBackupSharesResponse403.from_dict(
            response.json()
        )

        return response_403

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdBackupSharesResponse200 | GetSpacesSpaceIdBackupSharesResponse403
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
    page: int | Unset = 1,
    limit: int | Unset = 10,
) -> Response[
    GetSpacesSpaceIdBackupSharesResponse200 | GetSpacesSpaceIdBackupSharesResponse403
]:
    """List pending backup shares into and out of this space

     Each list is paginated independently with the same `page`/`limit` (default 10, max 100);
    `pagination.incoming` and `pagination.outgoing` carry each side's bounds and totals.

    Args:
        space_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdBackupSharesResponse200 | GetSpacesSpaceIdBackupSharesResponse403]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        page=page,
        limit=limit,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    page: int | Unset = 1,
    limit: int | Unset = 10,
) -> (
    GetSpacesSpaceIdBackupSharesResponse200
    | GetSpacesSpaceIdBackupSharesResponse403
    | None
):
    """List pending backup shares into and out of this space

     Each list is paginated independently with the same `page`/`limit` (default 10, max 100);
    `pagination.incoming` and `pagination.outgoing` carry each side's bounds and totals.

    Args:
        space_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdBackupSharesResponse200 | GetSpacesSpaceIdBackupSharesResponse403
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
        page=page,
        limit=limit,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    page: int | Unset = 1,
    limit: int | Unset = 10,
) -> Response[
    GetSpacesSpaceIdBackupSharesResponse200 | GetSpacesSpaceIdBackupSharesResponse403
]:
    """List pending backup shares into and out of this space

     Each list is paginated independently with the same `page`/`limit` (default 10, max 100);
    `pagination.incoming` and `pagination.outgoing` carry each side's bounds and totals.

    Args:
        space_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdBackupSharesResponse200 | GetSpacesSpaceIdBackupSharesResponse403]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        page=page,
        limit=limit,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    page: int | Unset = 1,
    limit: int | Unset = 10,
) -> (
    GetSpacesSpaceIdBackupSharesResponse200
    | GetSpacesSpaceIdBackupSharesResponse403
    | None
):
    """List pending backup shares into and out of this space

     Each list is paginated independently with the same `page`/`limit` (default 10, max 100);
    `pagination.incoming` and `pagination.outgoing` carry each side's bounds and totals.

    Args:
        space_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdBackupSharesResponse200 | GetSpacesSpaceIdBackupSharesResponse403
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            page=page,
            limit=limit,
        )
    ).parsed
