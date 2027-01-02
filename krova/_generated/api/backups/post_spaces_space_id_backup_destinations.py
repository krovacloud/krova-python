from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_backup_destinations_response_200 import (
    PostSpacesSpaceIdBackupDestinationsResponse200,
)
from ...models.post_spaces_space_id_backup_destinations_response_400 import (
    PostSpacesSpaceIdBackupDestinationsResponse400,
)
from ...models.post_spaces_space_id_backup_destinations_response_401 import (
    PostSpacesSpaceIdBackupDestinationsResponse401,
)
from ...models.post_spaces_space_id_backup_destinations_response_403 import (
    PostSpacesSpaceIdBackupDestinationsResponse403,
)
from ...models.post_spaces_space_id_backup_destinations_response_404 import (
    PostSpacesSpaceIdBackupDestinationsResponse404,
)
from ...models.post_spaces_space_id_backup_destinations_response_409 import (
    PostSpacesSpaceIdBackupDestinationsResponse409,
)
from ...models.post_spaces_space_id_backup_destinations_response_422 import (
    PostSpacesSpaceIdBackupDestinationsResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/backup-destinations".format(
            space_id=quote(str(space_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdBackupDestinationsResponse200
    | PostSpacesSpaceIdBackupDestinationsResponse400
    | PostSpacesSpaceIdBackupDestinationsResponse401
    | PostSpacesSpaceIdBackupDestinationsResponse403
    | PostSpacesSpaceIdBackupDestinationsResponse404
    | PostSpacesSpaceIdBackupDestinationsResponse409
    | PostSpacesSpaceIdBackupDestinationsResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PostSpacesSpaceIdBackupDestinationsResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = PostSpacesSpaceIdBackupDestinationsResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = PostSpacesSpaceIdBackupDestinationsResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = PostSpacesSpaceIdBackupDestinationsResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PostSpacesSpaceIdBackupDestinationsResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = PostSpacesSpaceIdBackupDestinationsResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PostSpacesSpaceIdBackupDestinationsResponse422.from_dict(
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
    PostSpacesSpaceIdBackupDestinationsResponse200
    | PostSpacesSpaceIdBackupDestinationsResponse400
    | PostSpacesSpaceIdBackupDestinationsResponse401
    | PostSpacesSpaceIdBackupDestinationsResponse403
    | PostSpacesSpaceIdBackupDestinationsResponse404
    | PostSpacesSpaceIdBackupDestinationsResponse409
    | PostSpacesSpaceIdBackupDestinationsResponse422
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
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdBackupDestinationsResponse200
    | PostSpacesSpaceIdBackupDestinationsResponse400
    | PostSpacesSpaceIdBackupDestinationsResponse401
    | PostSpacesSpaceIdBackupDestinationsResponse403
    | PostSpacesSpaceIdBackupDestinationsResponse404
    | PostSpacesSpaceIdBackupDestinationsResponse409
    | PostSpacesSpaceIdBackupDestinationsResponse422
]:
    """Create a custom S3-compatible backup destination (secrets never returned; encryption none|age, age
    generates and escrows an age key and returns its fingerprint; the platform destination is created
    automatically and cannot be created here).

     Create a custom S3-compatible backup destination (secrets never returned; encryption none|age, age
    generates and escrows an age key and returns its fingerprint; the platform destination is created
    automatically and cannot be created here). Requires the `Backups` permissions and no API key scope
    (OAuth or dashboard session only; API keys are refused with `forbidden_key_scope`).

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdBackupDestinationsResponse200 | PostSpacesSpaceIdBackupDestinationsResponse400 | PostSpacesSpaceIdBackupDestinationsResponse401 | PostSpacesSpaceIdBackupDestinationsResponse403 | PostSpacesSpaceIdBackupDestinationsResponse404 | PostSpacesSpaceIdBackupDestinationsResponse409 | PostSpacesSpaceIdBackupDestinationsResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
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
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdBackupDestinationsResponse200
    | PostSpacesSpaceIdBackupDestinationsResponse400
    | PostSpacesSpaceIdBackupDestinationsResponse401
    | PostSpacesSpaceIdBackupDestinationsResponse403
    | PostSpacesSpaceIdBackupDestinationsResponse404
    | PostSpacesSpaceIdBackupDestinationsResponse409
    | PostSpacesSpaceIdBackupDestinationsResponse422
    | None
):
    """Create a custom S3-compatible backup destination (secrets never returned; encryption none|age, age
    generates and escrows an age key and returns its fingerprint; the platform destination is created
    automatically and cannot be created here).

     Create a custom S3-compatible backup destination (secrets never returned; encryption none|age, age
    generates and escrows an age key and returns its fingerprint; the platform destination is created
    automatically and cannot be created here). Requires the `Backups` permissions and no API key scope
    (OAuth or dashboard session only; API keys are refused with `forbidden_key_scope`).

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdBackupDestinationsResponse200 | PostSpacesSpaceIdBackupDestinationsResponse400 | PostSpacesSpaceIdBackupDestinationsResponse401 | PostSpacesSpaceIdBackupDestinationsResponse403 | PostSpacesSpaceIdBackupDestinationsResponse404 | PostSpacesSpaceIdBackupDestinationsResponse409 | PostSpacesSpaceIdBackupDestinationsResponse422
    """

    return sync_detailed(
        space_id=space_id,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PostSpacesSpaceIdBackupDestinationsResponse200
    | PostSpacesSpaceIdBackupDestinationsResponse400
    | PostSpacesSpaceIdBackupDestinationsResponse401
    | PostSpacesSpaceIdBackupDestinationsResponse403
    | PostSpacesSpaceIdBackupDestinationsResponse404
    | PostSpacesSpaceIdBackupDestinationsResponse409
    | PostSpacesSpaceIdBackupDestinationsResponse422
]:
    """Create a custom S3-compatible backup destination (secrets never returned; encryption none|age, age
    generates and escrows an age key and returns its fingerprint; the platform destination is created
    automatically and cannot be created here).

     Create a custom S3-compatible backup destination (secrets never returned; encryption none|age, age
    generates and escrows an age key and returns its fingerprint; the platform destination is created
    automatically and cannot be created here). Requires the `Backups` permissions and no API key scope
    (OAuth or dashboard session only; API keys are refused with `forbidden_key_scope`).

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdBackupDestinationsResponse200 | PostSpacesSpaceIdBackupDestinationsResponse400 | PostSpacesSpaceIdBackupDestinationsResponse401 | PostSpacesSpaceIdBackupDestinationsResponse403 | PostSpacesSpaceIdBackupDestinationsResponse404 | PostSpacesSpaceIdBackupDestinationsResponse409 | PostSpacesSpaceIdBackupDestinationsResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    PostSpacesSpaceIdBackupDestinationsResponse200
    | PostSpacesSpaceIdBackupDestinationsResponse400
    | PostSpacesSpaceIdBackupDestinationsResponse401
    | PostSpacesSpaceIdBackupDestinationsResponse403
    | PostSpacesSpaceIdBackupDestinationsResponse404
    | PostSpacesSpaceIdBackupDestinationsResponse409
    | PostSpacesSpaceIdBackupDestinationsResponse422
    | None
):
    """Create a custom S3-compatible backup destination (secrets never returned; encryption none|age, age
    generates and escrows an age key and returns its fingerprint; the platform destination is created
    automatically and cannot be created here).

     Create a custom S3-compatible backup destination (secrets never returned; encryption none|age, age
    generates and escrows an age key and returns its fingerprint; the platform destination is created
    automatically and cannot be created here). Requires the `Backups` permissions and no API key scope
    (OAuth or dashboard session only; API keys are refused with `forbidden_key_scope`).

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdBackupDestinationsResponse200 | PostSpacesSpaceIdBackupDestinationsResponse400 | PostSpacesSpaceIdBackupDestinationsResponse401 | PostSpacesSpaceIdBackupDestinationsResponse403 | PostSpacesSpaceIdBackupDestinationsResponse404 | PostSpacesSpaceIdBackupDestinationsResponse409 | PostSpacesSpaceIdBackupDestinationsResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
