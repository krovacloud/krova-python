from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.patch_spaces_space_id_cube_update_settings_response_200 import (
    PatchSpacesSpaceIdCubeUpdateSettingsResponse200,
)
from ...models.patch_spaces_space_id_cube_update_settings_response_400 import (
    PatchSpacesSpaceIdCubeUpdateSettingsResponse400,
)
from ...models.patch_spaces_space_id_cube_update_settings_response_401 import (
    PatchSpacesSpaceIdCubeUpdateSettingsResponse401,
)
from ...models.patch_spaces_space_id_cube_update_settings_response_403 import (
    PatchSpacesSpaceIdCubeUpdateSettingsResponse403,
)
from ...models.patch_spaces_space_id_cube_update_settings_response_404 import (
    PatchSpacesSpaceIdCubeUpdateSettingsResponse404,
)
from ...models.patch_spaces_space_id_cube_update_settings_response_409 import (
    PatchSpacesSpaceIdCubeUpdateSettingsResponse409,
)
from ...models.patch_spaces_space_id_cube_update_settings_response_422 import (
    PatchSpacesSpaceIdCubeUpdateSettingsResponse422,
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
        "method": "patch",
        "url": "/spaces/{space_id}/cube/update-settings".format(
            space_id=quote(str(space_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    PatchSpacesSpaceIdCubeUpdateSettingsResponse200
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse400
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse401
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse403
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse404
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse409
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse422
    | None
):
    if response.status_code == 200:
        response_200 = PatchSpacesSpaceIdCubeUpdateSettingsResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = PatchSpacesSpaceIdCubeUpdateSettingsResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = PatchSpacesSpaceIdCubeUpdateSettingsResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = PatchSpacesSpaceIdCubeUpdateSettingsResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = PatchSpacesSpaceIdCubeUpdateSettingsResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = PatchSpacesSpaceIdCubeUpdateSettingsResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = PatchSpacesSpaceIdCubeUpdateSettingsResponse422.from_dict(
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
    PatchSpacesSpaceIdCubeUpdateSettingsResponse200
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse400
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse401
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse403
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse404
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse409
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse422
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
    PatchSpacesSpaceIdCubeUpdateSettingsResponse200
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse400
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse401
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse403
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse404
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse409
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse422
]:
    """Platform update auto/window settings (session/OAuth only).

     Platform update auto/window settings (session/OAuth only). Requires the `Cube` permissions and scope
    `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PatchSpacesSpaceIdCubeUpdateSettingsResponse200 | PatchSpacesSpaceIdCubeUpdateSettingsResponse400 | PatchSpacesSpaceIdCubeUpdateSettingsResponse401 | PatchSpacesSpaceIdCubeUpdateSettingsResponse403 | PatchSpacesSpaceIdCubeUpdateSettingsResponse404 | PatchSpacesSpaceIdCubeUpdateSettingsResponse409 | PatchSpacesSpaceIdCubeUpdateSettingsResponse422]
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
    PatchSpacesSpaceIdCubeUpdateSettingsResponse200
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse400
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse401
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse403
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse404
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse409
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse422
    | None
):
    """Platform update auto/window settings (session/OAuth only).

     Platform update auto/window settings (session/OAuth only). Requires the `Cube` permissions and scope
    `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PatchSpacesSpaceIdCubeUpdateSettingsResponse200 | PatchSpacesSpaceIdCubeUpdateSettingsResponse400 | PatchSpacesSpaceIdCubeUpdateSettingsResponse401 | PatchSpacesSpaceIdCubeUpdateSettingsResponse403 | PatchSpacesSpaceIdCubeUpdateSettingsResponse404 | PatchSpacesSpaceIdCubeUpdateSettingsResponse409 | PatchSpacesSpaceIdCubeUpdateSettingsResponse422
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
    PatchSpacesSpaceIdCubeUpdateSettingsResponse200
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse400
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse401
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse403
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse404
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse409
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse422
]:
    """Platform update auto/window settings (session/OAuth only).

     Platform update auto/window settings (session/OAuth only). Requires the `Cube` permissions and scope
    `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PatchSpacesSpaceIdCubeUpdateSettingsResponse200 | PatchSpacesSpaceIdCubeUpdateSettingsResponse400 | PatchSpacesSpaceIdCubeUpdateSettingsResponse401 | PatchSpacesSpaceIdCubeUpdateSettingsResponse403 | PatchSpacesSpaceIdCubeUpdateSettingsResponse404 | PatchSpacesSpaceIdCubeUpdateSettingsResponse409 | PatchSpacesSpaceIdCubeUpdateSettingsResponse422]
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
    PatchSpacesSpaceIdCubeUpdateSettingsResponse200
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse400
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse401
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse403
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse404
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse409
    | PatchSpacesSpaceIdCubeUpdateSettingsResponse422
    | None
):
    """Platform update auto/window settings (session/OAuth only).

     Platform update auto/window settings (session/OAuth only). Requires the `Cube` permissions and scope
    `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PatchSpacesSpaceIdCubeUpdateSettingsResponse200 | PatchSpacesSpaceIdCubeUpdateSettingsResponse400 | PatchSpacesSpaceIdCubeUpdateSettingsResponse401 | PatchSpacesSpaceIdCubeUpdateSettingsResponse403 | PatchSpacesSpaceIdCubeUpdateSettingsResponse404 | PatchSpacesSpaceIdCubeUpdateSettingsResponse409 | PatchSpacesSpaceIdCubeUpdateSettingsResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
