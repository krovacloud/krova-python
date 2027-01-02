from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.post_spaces_space_id_backup_destinations_destination_id_test_response_200 import (
    PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse200,
)
from ...models.post_spaces_space_id_backup_destinations_destination_id_test_response_400 import (
    PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse400,
)
from ...models.post_spaces_space_id_backup_destinations_destination_id_test_response_401 import (
    PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse401,
)
from ...models.post_spaces_space_id_backup_destinations_destination_id_test_response_403 import (
    PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse403,
)
from ...models.post_spaces_space_id_backup_destinations_destination_id_test_response_404 import (
    PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse404,
)
from ...models.post_spaces_space_id_backup_destinations_destination_id_test_response_409 import (
    PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse409,
)
from ...models.post_spaces_space_id_backup_destinations_destination_id_test_response_422 import (
    PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse422,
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
        "method": "post",
        "url": "/spaces/{space_id}/backup-destinations/{destination_id}/test".format(
            space_id=quote(str(space_id), safe=""),
            destination_id=quote(str(destination_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse200
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse400
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse401
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse403
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse404
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse409
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse422
    | None
):
    if response.status_code == 200:
        response_200 = (
            PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse200.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 400:
        response_400 = (
            PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse400.from_dict(
                response.json()
            )
        )

        return response_400

    if response.status_code == 401:
        response_401 = (
            PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse401.from_dict(
                response.json()
            )
        )

        return response_401

    if response.status_code == 403:
        response_403 = (
            PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse403.from_dict(
                response.json()
            )
        )

        return response_403

    if response.status_code == 404:
        response_404 = (
            PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse404.from_dict(
                response.json()
            )
        )

        return response_404

    if response.status_code == 409:
        response_409 = (
            PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse409.from_dict(
                response.json()
            )
        )

        return response_409

    if response.status_code == 422:
        response_422 = (
            PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse422.from_dict(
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
    PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse200
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse400
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse401
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse403
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse404
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse409
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse422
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
    PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse200
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse400
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse401
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse403
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse404
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse409
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse422
]:
    """Test a backup destination connection; the managed platform destination answers ok (session/OAuth
    only).

     Test a backup destination connection; the managed platform destination answers ok (session/OAuth
    only). Requires the `Backups` permissions and scope `apps:write` for an OAuth connection (dashboard
    session or OAuth only; API keys are refused with `forbidden_key_scope`).

    Args:
        space_id (str):  Example: space_1.
        destination_id (str):  Example: destinationId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse200 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse400 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse401 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse403 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse404 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse409 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse422]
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
    PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse200
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse400
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse401
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse403
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse404
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse409
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse422
    | None
):
    """Test a backup destination connection; the managed platform destination answers ok (session/OAuth
    only).

     Test a backup destination connection; the managed platform destination answers ok (session/OAuth
    only). Requires the `Backups` permissions and scope `apps:write` for an OAuth connection (dashboard
    session or OAuth only; API keys are refused with `forbidden_key_scope`).

    Args:
        space_id (str):  Example: space_1.
        destination_id (str):  Example: destinationId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse200 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse400 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse401 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse403 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse404 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse409 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse422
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
    PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse200
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse400
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse401
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse403
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse404
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse409
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse422
]:
    """Test a backup destination connection; the managed platform destination answers ok (session/OAuth
    only).

     Test a backup destination connection; the managed platform destination answers ok (session/OAuth
    only). Requires the `Backups` permissions and scope `apps:write` for an OAuth connection (dashboard
    session or OAuth only; API keys are refused with `forbidden_key_scope`).

    Args:
        space_id (str):  Example: space_1.
        destination_id (str):  Example: destinationId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse200 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse400 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse401 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse403 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse404 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse409 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse422]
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
    PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse200
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse400
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse401
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse403
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse404
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse409
    | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse422
    | None
):
    """Test a backup destination connection; the managed platform destination answers ok (session/OAuth
    only).

     Test a backup destination connection; the managed platform destination answers ok (session/OAuth
    only). Requires the `Backups` permissions and scope `apps:write` for an OAuth connection (dashboard
    session or OAuth only; API keys are refused with `forbidden_key_scope`).

    Args:
        space_id (str):  Example: space_1.
        destination_id (str):  Example: destinationId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse200 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse400 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse401 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse403 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse404 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse409 | PostSpacesSpaceIdBackupDestinationsDestinationIdTestResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            destination_id=destination_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
