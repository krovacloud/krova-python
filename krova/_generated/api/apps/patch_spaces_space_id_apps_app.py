from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.patch_spaces_space_id_apps_app_body import PatchSpacesSpaceIdAppsAppBody
from ...models.patch_spaces_space_id_apps_app_response_200 import (
    PatchSpacesSpaceIdAppsAppResponse200,
)
from ...models.patch_spaces_space_id_apps_app_response_400 import (
    PatchSpacesSpaceIdAppsAppResponse400,
)
from ...models.patch_spaces_space_id_apps_app_response_401 import (
    PatchSpacesSpaceIdAppsAppResponse401,
)
from ...models.patch_spaces_space_id_apps_app_response_403 import (
    PatchSpacesSpaceIdAppsAppResponse403,
)
from ...models.patch_spaces_space_id_apps_app_response_404 import (
    PatchSpacesSpaceIdAppsAppResponse404,
)
from ...models.patch_spaces_space_id_apps_app_response_409 import (
    PatchSpacesSpaceIdAppsAppResponse409,
)
from ...models.patch_spaces_space_id_apps_app_response_422 import (
    PatchSpacesSpaceIdAppsAppResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    *,
    body: PatchSpacesSpaceIdAppsAppBody,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/spaces/{space_id}/apps/{app}".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PatchSpacesSpaceIdAppsAppResponse200
    | PatchSpacesSpaceIdAppsAppResponse400
    | PatchSpacesSpaceIdAppsAppResponse401
    | PatchSpacesSpaceIdAppsAppResponse403
    | PatchSpacesSpaceIdAppsAppResponse404
    | PatchSpacesSpaceIdAppsAppResponse409
    | PatchSpacesSpaceIdAppsAppResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PatchSpacesSpaceIdAppsAppResponse200.from_dict(response.json())

        return response_200

    if response.status_code == 400:
        response_400 = PatchSpacesSpaceIdAppsAppResponse400.from_dict(response.json())

        return response_400

    if response.status_code == 401:
        response_401 = PatchSpacesSpaceIdAppsAppResponse401.from_dict(response.json())

        return response_401

    if response.status_code == 403:
        response_403 = PatchSpacesSpaceIdAppsAppResponse403.from_dict(response.json())

        return response_403

    if response.status_code == 404:
        response_404 = PatchSpacesSpaceIdAppsAppResponse404.from_dict(response.json())

        return response_404

    if response.status_code == 409:
        response_409 = PatchSpacesSpaceIdAppsAppResponse409.from_dict(response.json())

        return response_409

    if response.status_code == 422:
        response_422 = PatchSpacesSpaceIdAppsAppResponse422.from_dict(response.json())

        return response_422

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    PatchSpacesSpaceIdAppsAppResponse200
    | PatchSpacesSpaceIdAppsAppResponse400
    | PatchSpacesSpaceIdAppsAppResponse401
    | PatchSpacesSpaceIdAppsAppResponse403
    | PatchSpacesSpaceIdAppsAppResponse404
    | PatchSpacesSpaceIdAppsAppResponse409
    | PatchSpacesSpaceIdAppsAppResponse422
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
    body: PatchSpacesSpaceIdAppsAppBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PatchSpacesSpaceIdAppsAppResponse200
    | PatchSpacesSpaceIdAppsAppResponse400
    | PatchSpacesSpaceIdAppsAppResponse401
    | PatchSpacesSpaceIdAppsAppResponse403
    | PatchSpacesSpaceIdAppsAppResponse404
    | PatchSpacesSpaceIdAppsAppResponse409
    | PatchSpacesSpaceIdAppsAppResponse422
]:
    """Update spec fields incl. port (requires revision).

     Update an app with the current `revision`. `source` accepts the same `git`, `image`, `compose` and
    uploaded-archive `drop` shapes as create, including `archiveKey`, `filename`, `bytes` and `sha256`
    for a drop source; `gitToken` changes the per-source clone token. Requires the `Apps` permissions
    and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PatchSpacesSpaceIdAppsAppBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PatchSpacesSpaceIdAppsAppResponse200 | PatchSpacesSpaceIdAppsAppResponse400 | PatchSpacesSpaceIdAppsAppResponse401 | PatchSpacesSpaceIdAppsAppResponse403 | PatchSpacesSpaceIdAppsAppResponse404 | PatchSpacesSpaceIdAppsAppResponse409 | PatchSpacesSpaceIdAppsAppResponse422]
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
    body: PatchSpacesSpaceIdAppsAppBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    PatchSpacesSpaceIdAppsAppResponse200
    | PatchSpacesSpaceIdAppsAppResponse400
    | PatchSpacesSpaceIdAppsAppResponse401
    | PatchSpacesSpaceIdAppsAppResponse403
    | PatchSpacesSpaceIdAppsAppResponse404
    | PatchSpacesSpaceIdAppsAppResponse409
    | PatchSpacesSpaceIdAppsAppResponse422
    | None
):
    """Update spec fields incl. port (requires revision).

     Update an app with the current `revision`. `source` accepts the same `git`, `image`, `compose` and
    uploaded-archive `drop` shapes as create, including `archiveKey`, `filename`, `bytes` and `sha256`
    for a drop source; `gitToken` changes the per-source clone token. Requires the `Apps` permissions
    and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PatchSpacesSpaceIdAppsAppBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PatchSpacesSpaceIdAppsAppResponse200 | PatchSpacesSpaceIdAppsAppResponse400 | PatchSpacesSpaceIdAppsAppResponse401 | PatchSpacesSpaceIdAppsAppResponse403 | PatchSpacesSpaceIdAppsAppResponse404 | PatchSpacesSpaceIdAppsAppResponse409 | PatchSpacesSpaceIdAppsAppResponse422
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
    body: PatchSpacesSpaceIdAppsAppBody,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    PatchSpacesSpaceIdAppsAppResponse200
    | PatchSpacesSpaceIdAppsAppResponse400
    | PatchSpacesSpaceIdAppsAppResponse401
    | PatchSpacesSpaceIdAppsAppResponse403
    | PatchSpacesSpaceIdAppsAppResponse404
    | PatchSpacesSpaceIdAppsAppResponse409
    | PatchSpacesSpaceIdAppsAppResponse422
]:
    """Update spec fields incl. port (requires revision).

     Update an app with the current `revision`. `source` accepts the same `git`, `image`, `compose` and
    uploaded-archive `drop` shapes as create, including `archiveKey`, `filename`, `bytes` and `sha256`
    for a drop source; `gitToken` changes the per-source clone token. Requires the `Apps` permissions
    and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PatchSpacesSpaceIdAppsAppBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PatchSpacesSpaceIdAppsAppResponse200 | PatchSpacesSpaceIdAppsAppResponse400 | PatchSpacesSpaceIdAppsAppResponse401 | PatchSpacesSpaceIdAppsAppResponse403 | PatchSpacesSpaceIdAppsAppResponse404 | PatchSpacesSpaceIdAppsAppResponse409 | PatchSpacesSpaceIdAppsAppResponse422]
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
    body: PatchSpacesSpaceIdAppsAppBody,
    idempotency_key: str | Unset = UNSET,
) -> (
    PatchSpacesSpaceIdAppsAppResponse200
    | PatchSpacesSpaceIdAppsAppResponse400
    | PatchSpacesSpaceIdAppsAppResponse401
    | PatchSpacesSpaceIdAppsAppResponse403
    | PatchSpacesSpaceIdAppsAppResponse404
    | PatchSpacesSpaceIdAppsAppResponse409
    | PatchSpacesSpaceIdAppsAppResponse422
    | None
):
    """Update spec fields incl. port (requires revision).

     Update an app with the current `revision`. `source` accepts the same `git`, `image`, `compose` and
    uploaded-archive `drop` shapes as create, including `archiveKey`, `filename`, `bytes` and `sha256`
    for a drop source; `gitToken` changes the per-source clone token. Requires the `Apps` permissions
    and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):
        body (PatchSpacesSpaceIdAppsAppBody):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PatchSpacesSpaceIdAppsAppResponse200 | PatchSpacesSpaceIdAppsAppResponse400 | PatchSpacesSpaceIdAppsAppResponse401 | PatchSpacesSpaceIdAppsAppResponse403 | PatchSpacesSpaceIdAppsAppResponse404 | PatchSpacesSpaceIdAppsAppResponse409 | PatchSpacesSpaceIdAppsAppResponse422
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
