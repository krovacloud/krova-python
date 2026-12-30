from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.put_spaces_space_id_apps_app_env_body import (
    PutSpacesSpaceIdAppsAppEnvBody,
)
from ...models.put_spaces_space_id_apps_app_env_response_200 import (
    PutSpacesSpaceIdAppsAppEnvResponse200,
)
from ...models.put_spaces_space_id_apps_app_env_response_400 import (
    PutSpacesSpaceIdAppsAppEnvResponse400,
)
from ...models.put_spaces_space_id_apps_app_env_response_401 import (
    PutSpacesSpaceIdAppsAppEnvResponse401,
)
from ...models.put_spaces_space_id_apps_app_env_response_403 import (
    PutSpacesSpaceIdAppsAppEnvResponse403,
)
from ...models.put_spaces_space_id_apps_app_env_response_404 import (
    PutSpacesSpaceIdAppsAppEnvResponse404,
)
from ...models.put_spaces_space_id_apps_app_env_response_409 import (
    PutSpacesSpaceIdAppsAppEnvResponse409,
)
from ...models.put_spaces_space_id_apps_app_env_response_422 import (
    PutSpacesSpaceIdAppsAppEnvResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    *,
    body: PutSpacesSpaceIdAppsAppEnvBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/spaces/{space_id}/apps/{app}/env".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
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
    PutSpacesSpaceIdAppsAppEnvResponse200
    | PutSpacesSpaceIdAppsAppEnvResponse400
    | PutSpacesSpaceIdAppsAppEnvResponse401
    | PutSpacesSpaceIdAppsAppEnvResponse403
    | PutSpacesSpaceIdAppsAppEnvResponse404
    | PutSpacesSpaceIdAppsAppEnvResponse409
    | PutSpacesSpaceIdAppsAppEnvResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PutSpacesSpaceIdAppsAppEnvResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = PutSpacesSpaceIdAppsAppEnvResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = PutSpacesSpaceIdAppsAppEnvResponse401.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = PutSpacesSpaceIdAppsAppEnvResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = PutSpacesSpaceIdAppsAppEnvResponse404.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = PutSpacesSpaceIdAppsAppEnvResponse409.from_dict(response.json())

        return response_409

    if response.status_code == 422:
        response_422 = PutSpacesSpaceIdAppsAppEnvResponse422.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    PutSpacesSpaceIdAppsAppEnvResponse200
    | PutSpacesSpaceIdAppsAppEnvResponse400
    | PutSpacesSpaceIdAppsAppEnvResponse401
    | PutSpacesSpaceIdAppsAppEnvResponse403
    | PutSpacesSpaceIdAppsAppEnvResponse404
    | PutSpacesSpaceIdAppsAppEnvResponse409
    | PutSpacesSpaceIdAppsAppEnvResponse422
]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    body: PutSpacesSpaceIdAppsAppEnvBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PutSpacesSpaceIdAppsAppEnvResponse200
    | PutSpacesSpaceIdAppsAppEnvResponse400
    | PutSpacesSpaceIdAppsAppEnvResponse401
    | PutSpacesSpaceIdAppsAppEnvResponse403
    | PutSpacesSpaceIdAppsAppEnvResponse404
    | PutSpacesSpaceIdAppsAppEnvResponse409
    | PutSpacesSpaceIdAppsAppEnvResponse422
]:
    """Merge-only env write (set/unset, secret and scope flags); values are never echoed.

     Merge-only env write (set/unset, secret and scope flags); values are never echoed. Requires the
    `Env` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PutSpacesSpaceIdAppsAppEnvBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PutSpacesSpaceIdAppsAppEnvResponse200 | PutSpacesSpaceIdAppsAppEnvResponse400 | PutSpacesSpaceIdAppsAppEnvResponse401 | PutSpacesSpaceIdAppsAppEnvResponse403 | PutSpacesSpaceIdAppsAppEnvResponse404 | PutSpacesSpaceIdAppsAppEnvResponse409 | PutSpacesSpaceIdAppsAppEnvResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        body=body,
        idempotency_key=idempotency_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    body: PutSpacesSpaceIdAppsAppEnvBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> (
    PutSpacesSpaceIdAppsAppEnvResponse200
    | PutSpacesSpaceIdAppsAppEnvResponse400
    | PutSpacesSpaceIdAppsAppEnvResponse401
    | PutSpacesSpaceIdAppsAppEnvResponse403
    | PutSpacesSpaceIdAppsAppEnvResponse404
    | PutSpacesSpaceIdAppsAppEnvResponse409
    | PutSpacesSpaceIdAppsAppEnvResponse422
    | None
):
    """Merge-only env write (set/unset, secret and scope flags); values are never echoed.

     Merge-only env write (set/unset, secret and scope flags); values are never echoed. Requires the
    `Env` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PutSpacesSpaceIdAppsAppEnvBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PutSpacesSpaceIdAppsAppEnvResponse200 | PutSpacesSpaceIdAppsAppEnvResponse400 | PutSpacesSpaceIdAppsAppEnvResponse401 | PutSpacesSpaceIdAppsAppEnvResponse403 | PutSpacesSpaceIdAppsAppEnvResponse404 | PutSpacesSpaceIdAppsAppEnvResponse409 | PutSpacesSpaceIdAppsAppEnvResponse422
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        client=client,
        body=body,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    body: PutSpacesSpaceIdAppsAppEnvBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PutSpacesSpaceIdAppsAppEnvResponse200
    | PutSpacesSpaceIdAppsAppEnvResponse400
    | PutSpacesSpaceIdAppsAppEnvResponse401
    | PutSpacesSpaceIdAppsAppEnvResponse403
    | PutSpacesSpaceIdAppsAppEnvResponse404
    | PutSpacesSpaceIdAppsAppEnvResponse409
    | PutSpacesSpaceIdAppsAppEnvResponse422
]:
    """Merge-only env write (set/unset, secret and scope flags); values are never echoed.

     Merge-only env write (set/unset, secret and scope flags); values are never echoed. Requires the
    `Env` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PutSpacesSpaceIdAppsAppEnvBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PutSpacesSpaceIdAppsAppEnvResponse200 | PutSpacesSpaceIdAppsAppEnvResponse400 | PutSpacesSpaceIdAppsAppEnvResponse401 | PutSpacesSpaceIdAppsAppEnvResponse403 | PutSpacesSpaceIdAppsAppEnvResponse404 | PutSpacesSpaceIdAppsAppEnvResponse409 | PutSpacesSpaceIdAppsAppEnvResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        body=body,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    body: PutSpacesSpaceIdAppsAppEnvBody | Unset = UNSET,
    idempotency_key: str | Unset = UNSET,
) -> (
    PutSpacesSpaceIdAppsAppEnvResponse200
    | PutSpacesSpaceIdAppsAppEnvResponse400
    | PutSpacesSpaceIdAppsAppEnvResponse401
    | PutSpacesSpaceIdAppsAppEnvResponse403
    | PutSpacesSpaceIdAppsAppEnvResponse404
    | PutSpacesSpaceIdAppsAppEnvResponse409
    | PutSpacesSpaceIdAppsAppEnvResponse422
    | None
):
    """Merge-only env write (set/unset, secret and scope flags); values are never echoed.

     Merge-only env write (set/unset, secret and scope flags); values are never echoed. Requires the
    `Env` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PutSpacesSpaceIdAppsAppEnvBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PutSpacesSpaceIdAppsAppEnvResponse200 | PutSpacesSpaceIdAppsAppEnvResponse400 | PutSpacesSpaceIdAppsAppEnvResponse401 | PutSpacesSpaceIdAppsAppEnvResponse403 | PutSpacesSpaceIdAppsAppEnvResponse404 | PutSpacesSpaceIdAppsAppEnvResponse409 | PutSpacesSpaceIdAppsAppEnvResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            body=body,
            idempotency_key=idempotency_key,
        )
    ).parsed
