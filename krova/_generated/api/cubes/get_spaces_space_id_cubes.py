from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.get_spaces_space_id_cubes_response_200 import (
    GetSpacesSpaceIdCubesResponse200,
)
from ...models.get_spaces_space_id_cubes_response_403 import (
    GetSpacesSpaceIdCubesResponse403,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    *,
    page: int | Unset = 1,
    limit: int | Unset = 10,
    label: list[str] | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["page"] = page

    params["limit"] = limit

    json_label: list[str] | Unset = UNSET
    if not isinstance(label, Unset):
        json_label = label

    params["label"] = json_label

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/cubes".format(
            space_id=quote(str(space_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Error | GetSpacesSpaceIdCubesResponse200 | GetSpacesSpaceIdCubesResponse403 | None:
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdCubesResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = Error.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdCubesResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 503:
        response_503 = Error.from_dict(response.json())

        return response_503

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    Error | GetSpacesSpaceIdCubesResponse200 | GetSpacesSpaceIdCubesResponse403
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
    label: list[str] | Unset = UNSET,
) -> Response[
    Error | GetSpacesSpaceIdCubesResponse200 | GetSpacesSpaceIdCubesResponse403
]:
    """List Cubes in a Space

    Args:
        space_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.
        label (list[str] | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GetSpacesSpaceIdCubesResponse200 | GetSpacesSpaceIdCubesResponse403]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        page=page,
        limit=limit,
        label=label,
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
    label: list[str] | Unset = UNSET,
) -> Error | GetSpacesSpaceIdCubesResponse200 | GetSpacesSpaceIdCubesResponse403 | None:
    """List Cubes in a Space

    Args:
        space_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.
        label (list[str] | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GetSpacesSpaceIdCubesResponse200 | GetSpacesSpaceIdCubesResponse403
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
        page=page,
        limit=limit,
        label=label,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    page: int | Unset = 1,
    limit: int | Unset = 10,
    label: list[str] | Unset = UNSET,
) -> Response[
    Error | GetSpacesSpaceIdCubesResponse200 | GetSpacesSpaceIdCubesResponse403
]:
    """List Cubes in a Space

    Args:
        space_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.
        label (list[str] | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Error | GetSpacesSpaceIdCubesResponse200 | GetSpacesSpaceIdCubesResponse403]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        page=page,
        limit=limit,
        label=label,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    page: int | Unset = 1,
    limit: int | Unset = 10,
    label: list[str] | Unset = UNSET,
) -> Error | GetSpacesSpaceIdCubesResponse200 | GetSpacesSpaceIdCubesResponse403 | None:
    """List Cubes in a Space

    Args:
        space_id (str):
        page (int | Unset):  Default: 1.
        limit (int | Unset):  Default: 10.
        label (list[str] | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Error | GetSpacesSpaceIdCubesResponse200 | GetSpacesSpaceIdCubesResponse403
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            page=page,
            limit=limit,
            label=label,
        )
    ).parsed
