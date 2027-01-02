from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.delete_spaces_space_id_backup_destinations_destination_id_response_200 import (
    DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse200,
)
from ...models.delete_spaces_space_id_backup_destinations_destination_id_response_400 import (
    DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse400,
)
from ...models.delete_spaces_space_id_backup_destinations_destination_id_response_401 import (
    DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse401,
)
from ...models.delete_spaces_space_id_backup_destinations_destination_id_response_403 import (
    DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse403,
)
from ...models.delete_spaces_space_id_backup_destinations_destination_id_response_404 import (
    DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse404,
)
from ...models.delete_spaces_space_id_backup_destinations_destination_id_response_409 import (
    DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse409,
)
from ...models.delete_spaces_space_id_backup_destinations_destination_id_response_422 import (
    DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    destination_id: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/spaces/{space_id}/backup-destinations/{destination_id}".format(
            space_id=quote(str(space_id), safe=""),
            destination_id=quote(str(destination_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse200
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse400
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse401
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse403
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse404
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse409
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse422
    | None
):
    if response.status_code == 200:
        response_200 = (
            DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse200.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 400:
        response_400 = (
            DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse400.from_dict(
                response.json()
            )
        )

        return response_400

    if response.status_code == 401:
        response_401 = (
            DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse401.from_dict(
                response.json()
            )
        )

        return response_401

    if response.status_code == 403:
        response_403 = (
            DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse403.from_dict(
                response.json()
            )
        )

        return response_403

    if response.status_code == 404:
        response_404 = (
            DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse404.from_dict(
                response.json()
            )
        )

        return response_404

    if response.status_code == 409:
        response_409 = (
            DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse409.from_dict(
                response.json()
            )
        )

        return response_409

    if response.status_code == 422:
        response_422 = (
            DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse422.from_dict(
                response.json()
            )
        )

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse200
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse400
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse401
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse403
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse404
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse409
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse422
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    destination_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse200
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse400
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse401
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse403
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse404
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse409
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse422
]:
    """Delete a custom backup destination (the managed platform destination is refused with 409
    backup_destination_managed).

     Delete a custom backup destination (the managed platform destination is refused with 409
    backup_destination_managed). Requires the `Backups` permissions and no API key scope (OAuth or
    dashboard session only; API keys are refused with `forbidden_key_scope`).

    Args:
        space_id (str):  Example: space_1.
        destination_id (str):  Example: destinationId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse200 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse400 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse401 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse403 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse404 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse409 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        destination_id=destination_id,
        idempotency_key=idempotency_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    destination_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse200
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse400
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse401
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse403
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse404
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse409
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse422
    | None
):
    """Delete a custom backup destination (the managed platform destination is refused with 409
    backup_destination_managed).

     Delete a custom backup destination (the managed platform destination is refused with 409
    backup_destination_managed). Requires the `Backups` permissions and no API key scope (OAuth or
    dashboard session only; API keys are refused with `forbidden_key_scope`).

    Args:
        space_id (str):  Example: space_1.
        destination_id (str):  Example: destinationId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse200 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse400 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse401 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse403 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse404 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse409 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse422
    """

    return sync_detailed(
        space_id=space_id,
        destination_id=destination_id,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    destination_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse200
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse400
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse401
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse403
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse404
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse409
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse422
]:
    """Delete a custom backup destination (the managed platform destination is refused with 409
    backup_destination_managed).

     Delete a custom backup destination (the managed platform destination is refused with 409
    backup_destination_managed). Requires the `Backups` permissions and no API key scope (OAuth or
    dashboard session only; API keys are refused with `forbidden_key_scope`).

    Args:
        space_id (str):  Example: space_1.
        destination_id (str):  Example: destinationId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse200 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse400 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse401 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse403 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse404 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse409 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        destination_id=destination_id,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    destination_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse200
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse400
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse401
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse403
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse404
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse409
    | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse422
    | None
):
    """Delete a custom backup destination (the managed platform destination is refused with 409
    backup_destination_managed).

     Delete a custom backup destination (the managed platform destination is refused with 409
    backup_destination_managed). Requires the `Backups` permissions and no API key scope (OAuth or
    dashboard session only; API keys are refused with `forbidden_key_scope`).

    Args:
        space_id (str):  Example: space_1.
        destination_id (str):  Example: destinationId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse200 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse400 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse401 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse403 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse404 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse409 | DeleteSpacesSpaceIdBackupDestinationsDestinationIdResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            destination_id=destination_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
