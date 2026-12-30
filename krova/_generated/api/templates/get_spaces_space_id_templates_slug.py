from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_templates_slug_response_200 import (
    GetSpacesSpaceIdTemplatesSlugResponse200,
)
from ...models.get_spaces_space_id_templates_slug_response_400 import (
    GetSpacesSpaceIdTemplatesSlugResponse400,
)
from ...models.get_spaces_space_id_templates_slug_response_401 import (
    GetSpacesSpaceIdTemplatesSlugResponse401,
)
from ...models.get_spaces_space_id_templates_slug_response_403 import (
    GetSpacesSpaceIdTemplatesSlugResponse403,
)
from ...models.get_spaces_space_id_templates_slug_response_404 import (
    GetSpacesSpaceIdTemplatesSlugResponse404,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    slug: str,
    *,
    version: int | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["version"] = version

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/templates/{slug}".format(
            space_id=quote(str(space_id), safe=""),
            slug=quote(str(slug), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdTemplatesSlugResponse200
    | GetSpacesSpaceIdTemplatesSlugResponse400
    | GetSpacesSpaceIdTemplatesSlugResponse401
    | GetSpacesSpaceIdTemplatesSlugResponse403
    | GetSpacesSpaceIdTemplatesSlugResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdTemplatesSlugResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdTemplatesSlugResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdTemplatesSlugResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdTemplatesSlugResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdTemplatesSlugResponse404.from_dict(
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
    GetSpacesSpaceIdTemplatesSlugResponse200
    | GetSpacesSpaceIdTemplatesSlugResponse400
    | GetSpacesSpaceIdTemplatesSlugResponse401
    | GetSpacesSpaceIdTemplatesSlugResponse403
    | GetSpacesSpaceIdTemplatesSlugResponse404
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    slug: str,
    *,
    client: AuthenticatedClient | Client,
    version: int | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdTemplatesSlugResponse200
    | GetSpacesSpaceIdTemplatesSlugResponse400
    | GetSpacesSpaceIdTemplatesSlugResponse401
    | GetSpacesSpaceIdTemplatesSlugResponse403
    | GetSpacesSpaceIdTemplatesSlugResponse404
]:
    """Template detail with requires, heavy, cube capacity fitness, shortfall and readyForCube; inputs
    carry required, secret and generated.

     Template detail with requires, heavy, cube capacity fitness, shortfall and readyForCube; inputs
    carry required, secret and generated. Requires the `Templates` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        slug (str):  Example: slug_1.
        version (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdTemplatesSlugResponse200 | GetSpacesSpaceIdTemplatesSlugResponse400 | GetSpacesSpaceIdTemplatesSlugResponse401 | GetSpacesSpaceIdTemplatesSlugResponse403 | GetSpacesSpaceIdTemplatesSlugResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        slug=slug,
        version=version,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    slug: str,
    *,
    client: AuthenticatedClient | Client,
    version: int | Unset = UNSET,
) -> (
    GetSpacesSpaceIdTemplatesSlugResponse200
    | GetSpacesSpaceIdTemplatesSlugResponse400
    | GetSpacesSpaceIdTemplatesSlugResponse401
    | GetSpacesSpaceIdTemplatesSlugResponse403
    | GetSpacesSpaceIdTemplatesSlugResponse404
    | None
):
    """Template detail with requires, heavy, cube capacity fitness, shortfall and readyForCube; inputs
    carry required, secret and generated.

     Template detail with requires, heavy, cube capacity fitness, shortfall and readyForCube; inputs
    carry required, secret and generated. Requires the `Templates` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        slug (str):  Example: slug_1.
        version (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdTemplatesSlugResponse200 | GetSpacesSpaceIdTemplatesSlugResponse400 | GetSpacesSpaceIdTemplatesSlugResponse401 | GetSpacesSpaceIdTemplatesSlugResponse403 | GetSpacesSpaceIdTemplatesSlugResponse404
    """

    return sync_detailed(
        space_id=space_id,
        slug=slug,
        client=client,
        version=version,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    slug: str,
    *,
    client: AuthenticatedClient | Client,
    version: int | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdTemplatesSlugResponse200
    | GetSpacesSpaceIdTemplatesSlugResponse400
    | GetSpacesSpaceIdTemplatesSlugResponse401
    | GetSpacesSpaceIdTemplatesSlugResponse403
    | GetSpacesSpaceIdTemplatesSlugResponse404
]:
    """Template detail with requires, heavy, cube capacity fitness, shortfall and readyForCube; inputs
    carry required, secret and generated.

     Template detail with requires, heavy, cube capacity fitness, shortfall and readyForCube; inputs
    carry required, secret and generated. Requires the `Templates` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        slug (str):  Example: slug_1.
        version (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdTemplatesSlugResponse200 | GetSpacesSpaceIdTemplatesSlugResponse400 | GetSpacesSpaceIdTemplatesSlugResponse401 | GetSpacesSpaceIdTemplatesSlugResponse403 | GetSpacesSpaceIdTemplatesSlugResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        slug=slug,
        version=version,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    slug: str,
    *,
    client: AuthenticatedClient | Client,
    version: int | Unset = UNSET,
) -> (
    GetSpacesSpaceIdTemplatesSlugResponse200
    | GetSpacesSpaceIdTemplatesSlugResponse400
    | GetSpacesSpaceIdTemplatesSlugResponse401
    | GetSpacesSpaceIdTemplatesSlugResponse403
    | GetSpacesSpaceIdTemplatesSlugResponse404
    | None
):
    """Template detail with requires, heavy, cube capacity fitness, shortfall and readyForCube; inputs
    carry required, secret and generated.

     Template detail with requires, heavy, cube capacity fitness, shortfall and readyForCube; inputs
    carry required, secret and generated. Requires the `Templates` permissions and an API key scope per
    api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        slug (str):  Example: slug_1.
        version (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdTemplatesSlugResponse200 | GetSpacesSpaceIdTemplatesSlugResponse400 | GetSpacesSpaceIdTemplatesSlugResponse401 | GetSpacesSpaceIdTemplatesSlugResponse403 | GetSpacesSpaceIdTemplatesSlugResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            slug=slug,
            client=client,
            version=version,
        )
    ).parsed
