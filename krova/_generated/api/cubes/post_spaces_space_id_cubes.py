from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.billing_error import BillingError
from ...models.cube_size_error import CubeSizeError
from ...models.error import Error
from ...models.post_spaces_space_id_cubes_body import PostSpacesSpaceIdCubesBody
from ...models.post_spaces_space_id_cubes_response_201 import (
    PostSpacesSpaceIdCubesResponse201,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    *,
    body: PostSpacesSpaceIdCubesBody,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/spaces/{space_id}/cubes".format(
            space_id=quote(str(space_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> BillingError | CubeSizeError | Error | PostSpacesSpaceIdCubesResponse201 | None:
    if response.status_code == 201:
        response_201 = PostSpacesSpaceIdCubesResponse201.from_dict(response.json())

        return response_201

    if response.status_code == 400:
        response_400 = Error.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = Error.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = Error.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = Error.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = BillingError.from_dict(response.json())

        return response_409

    if response.status_code == 422:

        def _parse_response_422(data: object) -> CubeSizeError | Error:
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                response_422_type_0 = Error.from_dict(data)

                return response_422_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            if not isinstance(data, dict):
                raise TypeError()
            response_422_type_1 = CubeSizeError.from_dict(data)

            return response_422_type_1

        response_422 = _parse_response_422(response.json())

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
) -> Response[BillingError | CubeSizeError | Error | PostSpacesSpaceIdCubesResponse201]:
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
    body: PostSpacesSpaceIdCubesBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[BillingError | CubeSizeError | Error | PostSpacesSpaceIdCubesResponse201]:
    """Create a Cube

     Creates a Cube from an image, or from a snapshot when you send `snapshotId` (then send no `image`).
    A Cube created from a snapshot is provisioned like any other Cube and answers 201 with the same Cube
    object; it starts from the snapshot's disk contents and its own fresh SSH host keys, and your
    `sshPublicKey` is installed on it.

    Args:
        space_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BillingError | CubeSizeError | Error | Error | PostSpacesSpaceIdCubesResponse201]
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
    body: PostSpacesSpaceIdCubesBody,
    idempotency_key: str | Unset = UNSET,
) -> BillingError | CubeSizeError | Error | PostSpacesSpaceIdCubesResponse201 | None:
    """Create a Cube

     Creates a Cube from an image, or from a snapshot when you send `snapshotId` (then send no `image`).
    A Cube created from a snapshot is provisioned like any other Cube and answers 201 with the same Cube
    object; it starts from the snapshot's disk contents and its own fresh SSH host keys, and your
    `sshPublicKey` is installed on it.

    Args:
        space_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BillingError | CubeSizeError | Error | Error | PostSpacesSpaceIdCubesResponse201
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
    body: PostSpacesSpaceIdCubesBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[BillingError | CubeSizeError | Error | PostSpacesSpaceIdCubesResponse201]:
    """Create a Cube

     Creates a Cube from an image, or from a snapshot when you send `snapshotId` (then send no `image`).
    A Cube created from a snapshot is provisioned like any other Cube and answers 201 with the same Cube
    object; it starts from the snapshot's disk contents and its own fresh SSH host keys, and your
    `sshPublicKey` is installed on it.

    Args:
        space_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[BillingError | CubeSizeError | Error | Error | PostSpacesSpaceIdCubesResponse201]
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
    body: PostSpacesSpaceIdCubesBody,
    idempotency_key: str | Unset = UNSET,
) -> BillingError | CubeSizeError | Error | PostSpacesSpaceIdCubesResponse201 | None:
    """Create a Cube

     Creates a Cube from an image, or from a snapshot when you send `snapshotId` (then send no `image`).
    A Cube created from a snapshot is provisioned like any other Cube and answers 201 with the same Cube
    object; it starts from the snapshot's disk contents and its own fresh SSH host keys, and your
    `sshPublicKey` is installed on it.

    Args:
        space_id (str):
        idempotency_key (str | Unset):
        body (PostSpacesSpaceIdCubesBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        BillingError | CubeSizeError | Error | Error | PostSpacesSpaceIdCubesResponse201
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            body=body,
            idempotency_key=idempotency_key,
        )
    ).parsed
