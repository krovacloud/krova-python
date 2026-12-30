from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.put_spaces_space_id_env_body import PutSpacesSpaceIdEnvBody
from ...models.put_spaces_space_id_env_response_200 import (
    PutSpacesSpaceIdEnvResponse200,
)
from ...models.put_spaces_space_id_env_response_400 import (
    PutSpacesSpaceIdEnvResponse400,
)
from ...models.put_spaces_space_id_env_response_401 import (
    PutSpacesSpaceIdEnvResponse401,
)
from ...models.put_spaces_space_id_env_response_403 import (
    PutSpacesSpaceIdEnvResponse403,
)
from ...models.put_spaces_space_id_env_response_404 import (
    PutSpacesSpaceIdEnvResponse404,
)
from ...models.put_spaces_space_id_env_response_409 import (
    PutSpacesSpaceIdEnvResponse409,
)
from ...models.put_spaces_space_id_env_response_422 import (
    PutSpacesSpaceIdEnvResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    *,
    body: PutSpacesSpaceIdEnvBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/spaces/{space_id}/env".format(
            space_id=quote(str(space_id), safe=""),
        ),
    }

    if not isinstance(body, Unset):
        _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PutSpacesSpaceIdEnvResponse200
    | PutSpacesSpaceIdEnvResponse400
    | PutSpacesSpaceIdEnvResponse401
    | PutSpacesSpaceIdEnvResponse403
    | PutSpacesSpaceIdEnvResponse404
    | PutSpacesSpaceIdEnvResponse409
    | PutSpacesSpaceIdEnvResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PutSpacesSpaceIdEnvResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = PutSpacesSpaceIdEnvResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = PutSpacesSpaceIdEnvResponse401.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = PutSpacesSpaceIdEnvResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = PutSpacesSpaceIdEnvResponse404.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = PutSpacesSpaceIdEnvResponse409.from_dict(response.json())

        return response_409

    if response.status_code == 422:
        response_422 = PutSpacesSpaceIdEnvResponse422.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    PutSpacesSpaceIdEnvResponse200
    | PutSpacesSpaceIdEnvResponse400
    | PutSpacesSpaceIdEnvResponse401
    | PutSpacesSpaceIdEnvResponse403
    | PutSpacesSpaceIdEnvResponse404
    | PutSpacesSpaceIdEnvResponse409
    | PutSpacesSpaceIdEnvResponse422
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
    body: PutSpacesSpaceIdEnvBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PutSpacesSpaceIdEnvResponse200
    | PutSpacesSpaceIdEnvResponse400
    | PutSpacesSpaceIdEnvResponse401
    | PutSpacesSpaceIdEnvResponse403
    | PutSpacesSpaceIdEnvResponse404
    | PutSpacesSpaceIdEnvResponse409
    | PutSpacesSpaceIdEnvResponse422
]:
    """Merge-only write of workspace-shared variables; merged under every app's own variables (the app
    value wins on a shared key).

     Merge-only write of workspace-shared variables; merged under every app's own variables (the app
    value wins on a shared key). Requires the `Env` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):
        body (PutSpacesSpaceIdEnvBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PutSpacesSpaceIdEnvResponse200 | PutSpacesSpaceIdEnvResponse400 | PutSpacesSpaceIdEnvResponse401 | PutSpacesSpaceIdEnvResponse403 | PutSpacesSpaceIdEnvResponse404 | PutSpacesSpaceIdEnvResponse409 | PutSpacesSpaceIdEnvResponse422]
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
    body: PutSpacesSpaceIdEnvBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> (
    PutSpacesSpaceIdEnvResponse200
    | PutSpacesSpaceIdEnvResponse400
    | PutSpacesSpaceIdEnvResponse401
    | PutSpacesSpaceIdEnvResponse403
    | PutSpacesSpaceIdEnvResponse404
    | PutSpacesSpaceIdEnvResponse409
    | PutSpacesSpaceIdEnvResponse422
    | None
):
    """Merge-only write of workspace-shared variables; merged under every app's own variables (the app
    value wins on a shared key).

     Merge-only write of workspace-shared variables; merged under every app's own variables (the app
    value wins on a shared key). Requires the `Env` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):
        body (PutSpacesSpaceIdEnvBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PutSpacesSpaceIdEnvResponse200 | PutSpacesSpaceIdEnvResponse400 | PutSpacesSpaceIdEnvResponse401 | PutSpacesSpaceIdEnvResponse403 | PutSpacesSpaceIdEnvResponse404 | PutSpacesSpaceIdEnvResponse409 | PutSpacesSpaceIdEnvResponse422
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
    body: PutSpacesSpaceIdEnvBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PutSpacesSpaceIdEnvResponse200
    | PutSpacesSpaceIdEnvResponse400
    | PutSpacesSpaceIdEnvResponse401
    | PutSpacesSpaceIdEnvResponse403
    | PutSpacesSpaceIdEnvResponse404
    | PutSpacesSpaceIdEnvResponse409
    | PutSpacesSpaceIdEnvResponse422
]:
    """Merge-only write of workspace-shared variables; merged under every app's own variables (the app
    value wins on a shared key).

     Merge-only write of workspace-shared variables; merged under every app's own variables (the app
    value wins on a shared key). Requires the `Env` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):
        body (PutSpacesSpaceIdEnvBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PutSpacesSpaceIdEnvResponse200 | PutSpacesSpaceIdEnvResponse400 | PutSpacesSpaceIdEnvResponse401 | PutSpacesSpaceIdEnvResponse403 | PutSpacesSpaceIdEnvResponse404 | PutSpacesSpaceIdEnvResponse409 | PutSpacesSpaceIdEnvResponse422]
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
    body: PutSpacesSpaceIdEnvBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> (
    PutSpacesSpaceIdEnvResponse200
    | PutSpacesSpaceIdEnvResponse400
    | PutSpacesSpaceIdEnvResponse401
    | PutSpacesSpaceIdEnvResponse403
    | PutSpacesSpaceIdEnvResponse404
    | PutSpacesSpaceIdEnvResponse409
    | PutSpacesSpaceIdEnvResponse422
    | None
):
    """Merge-only write of workspace-shared variables; merged under every app's own variables (the app
    value wins on a shared key).

     Merge-only write of workspace-shared variables; merged under every app's own variables (the app
    value wins on a shared key). Requires the `Env` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):
        body (PutSpacesSpaceIdEnvBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PutSpacesSpaceIdEnvResponse200 | PutSpacesSpaceIdEnvResponse400 | PutSpacesSpaceIdEnvResponse401 | PutSpacesSpaceIdEnvResponse403 | PutSpacesSpaceIdEnvResponse404 | PutSpacesSpaceIdEnvResponse409 | PutSpacesSpaceIdEnvResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            body=body,
            idempotency_key=idempotency_key,
        )
    ).parsed
