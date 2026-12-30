from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_backup_destinations_response_200 import (
    GetSpacesSpaceIdBackupDestinationsResponse200,
)
from ...models.get_spaces_space_id_backup_destinations_response_400 import (
    GetSpacesSpaceIdBackupDestinationsResponse400,
)
from ...models.get_spaces_space_id_backup_destinations_response_401 import (
    GetSpacesSpaceIdBackupDestinationsResponse401,
)
from ...models.get_spaces_space_id_backup_destinations_response_403 import (
    GetSpacesSpaceIdBackupDestinationsResponse403,
)
from ...models.get_spaces_space_id_backup_destinations_response_404 import (
    GetSpacesSpaceIdBackupDestinationsResponse404,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/backup-destinations".format(
            space_id=quote(str(space_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdBackupDestinationsResponse200
    | GetSpacesSpaceIdBackupDestinationsResponse400
    | GetSpacesSpaceIdBackupDestinationsResponse401
    | GetSpacesSpaceIdBackupDestinationsResponse403
    | GetSpacesSpaceIdBackupDestinationsResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdBackupDestinationsResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdBackupDestinationsResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdBackupDestinationsResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdBackupDestinationsResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdBackupDestinationsResponse404.from_dict(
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
    GetSpacesSpaceIdBackupDestinationsResponse200
    | GetSpacesSpaceIdBackupDestinationsResponse400
    | GetSpacesSpaceIdBackupDestinationsResponse401
    | GetSpacesSpaceIdBackupDestinationsResponse403
    | GetSpacesSpaceIdBackupDestinationsResponse404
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
) -> Response[
    GetSpacesSpaceIdBackupDestinationsResponse200
    | GetSpacesSpaceIdBackupDestinationsResponse400
    | GetSpacesSpaceIdBackupDestinationsResponse401
    | GetSpacesSpaceIdBackupDestinationsResponse403
    | GetSpacesSpaceIdBackupDestinationsResponse404
]:
    """List backup destinations, starting with the managed Krova Cloud Storage destination (kind platform,
    isDefault true, managed true).

     List backup destinations, starting with the managed Krova Cloud Storage destination (kind platform,
    isDefault true, managed true). Requires the `Backups` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdBackupDestinationsResponse200 | GetSpacesSpaceIdBackupDestinationsResponse400 | GetSpacesSpaceIdBackupDestinationsResponse401 | GetSpacesSpaceIdBackupDestinationsResponse403 | GetSpacesSpaceIdBackupDestinationsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    GetSpacesSpaceIdBackupDestinationsResponse200
    | GetSpacesSpaceIdBackupDestinationsResponse400
    | GetSpacesSpaceIdBackupDestinationsResponse401
    | GetSpacesSpaceIdBackupDestinationsResponse403
    | GetSpacesSpaceIdBackupDestinationsResponse404
    | None
):
    """List backup destinations, starting with the managed Krova Cloud Storage destination (kind platform,
    isDefault true, managed true).

     List backup destinations, starting with the managed Krova Cloud Storage destination (kind platform,
    isDefault true, managed true). Requires the `Backups` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdBackupDestinationsResponse200 | GetSpacesSpaceIdBackupDestinationsResponse400 | GetSpacesSpaceIdBackupDestinationsResponse401 | GetSpacesSpaceIdBackupDestinationsResponse403 | GetSpacesSpaceIdBackupDestinationsResponse404
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    GetSpacesSpaceIdBackupDestinationsResponse200
    | GetSpacesSpaceIdBackupDestinationsResponse400
    | GetSpacesSpaceIdBackupDestinationsResponse401
    | GetSpacesSpaceIdBackupDestinationsResponse403
    | GetSpacesSpaceIdBackupDestinationsResponse404
]:
    """List backup destinations, starting with the managed Krova Cloud Storage destination (kind platform,
    isDefault true, managed true).

     List backup destinations, starting with the managed Krova Cloud Storage destination (kind platform,
    isDefault true, managed true). Requires the `Backups` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdBackupDestinationsResponse200 | GetSpacesSpaceIdBackupDestinationsResponse400 | GetSpacesSpaceIdBackupDestinationsResponse401 | GetSpacesSpaceIdBackupDestinationsResponse403 | GetSpacesSpaceIdBackupDestinationsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    GetSpacesSpaceIdBackupDestinationsResponse200
    | GetSpacesSpaceIdBackupDestinationsResponse400
    | GetSpacesSpaceIdBackupDestinationsResponse401
    | GetSpacesSpaceIdBackupDestinationsResponse403
    | GetSpacesSpaceIdBackupDestinationsResponse404
    | None
):
    """List backup destinations, starting with the managed Krova Cloud Storage destination (kind platform,
    isDefault true, managed true).

     List backup destinations, starting with the managed Krova Cloud Storage destination (kind platform,
    isDefault true, managed true). Requires the `Backups` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdBackupDestinationsResponse200 | GetSpacesSpaceIdBackupDestinationsResponse400 | GetSpacesSpaceIdBackupDestinationsResponse401 | GetSpacesSpaceIdBackupDestinationsResponse403 | GetSpacesSpaceIdBackupDestinationsResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
        )
    ).parsed
