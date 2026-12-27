from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.error import Error
from ...models.post_spaces_space_id_cubes_cube_id_guest_access_response_200 import (
    PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    cube_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/cubes/{cube_id}/guest-access".format(
            space_id=quote(str(space_id), safe=""),
            cube_id=quote(str(cube_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Any | Error | PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200 | None:
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 403:
        response_403 = cast(Any, None)
        return response_403

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = cast(Any, None)
        return response_409

    if response.status_code == 429:
        response_429 = Error.from_dict(response.json())

        return response_429

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[Any | Error | PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any | Error | PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200]:
    """Get a short-lived exec and files token for a Cube

     Returns a token and the base URL of the Cube's exec and files API (`/exec`, `/processes`, `/files`).
    Send the token as `Authorization: Bearer` to that URL. It lasts 5 minutes and works only for that
    Cube. Needs an API key created with permission to run commands and access files, and a running Cube
    on a host that serves the guest gateway.

    Args:
        space_id (str):
        cube_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        cube_id=cube_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Any | Error | PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200 | None:
    """Get a short-lived exec and files token for a Cube

     Returns a token and the base URL of the Cube's exec and files API (`/exec`, `/processes`, `/files`).
    Send the token as `Authorization: Bearer` to that URL. It lasts 5 minutes and works only for that
    Cube. Needs an API key created with permission to run commands and access files, and a running Cube
    on a host that serves the guest gateway.

    Args:
        space_id (str):
        cube_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200
    """

    return sync_detailed(
        space_id=space_id,
        cube_id=cube_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any | Error | PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200]:
    """Get a short-lived exec and files token for a Cube

     Returns a token and the base URL of the Cube's exec and files API (`/exec`, `/processes`, `/files`).
    Send the token as `Authorization: Bearer` to that URL. It lasts 5 minutes and works only for that
    Cube. Needs an API key created with permission to run commands and access files, and a running Cube
    on a host that serves the guest gateway.

    Args:
        space_id (str):
        cube_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | Error | PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        cube_id=cube_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    cube_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Any | Error | PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200 | None:
    """Get a short-lived exec and files token for a Cube

     Returns a token and the base URL of the Cube's exec and files API (`/exec`, `/processes`, `/files`).
    Send the token as `Authorization: Bearer` to that URL. It lasts 5 minutes and works only for that
    Cube. Needs an API key created with permission to run commands and access files, and a running Cube
    on a host that serves the guest gateway.

    Args:
        space_id (str):
        cube_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | Error | PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            cube_id=cube_id,
            client=client,
        )
    ).parsed
