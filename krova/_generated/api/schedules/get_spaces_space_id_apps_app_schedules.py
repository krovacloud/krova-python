from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_apps_app_schedules_response_200 import (
    GetSpacesSpaceIdAppsAppSchedulesResponse200,
)
from ...models.get_spaces_space_id_apps_app_schedules_response_400 import (
    GetSpacesSpaceIdAppsAppSchedulesResponse400,
)
from ...models.get_spaces_space_id_apps_app_schedules_response_401 import (
    GetSpacesSpaceIdAppsAppSchedulesResponse401,
)
from ...models.get_spaces_space_id_apps_app_schedules_response_403 import (
    GetSpacesSpaceIdAppsAppSchedulesResponse403,
)
from ...models.get_spaces_space_id_apps_app_schedules_response_404 import (
    GetSpacesSpaceIdAppsAppSchedulesResponse404,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    app: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/apps/{app}/schedules".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdAppsAppSchedulesResponse200
    | GetSpacesSpaceIdAppsAppSchedulesResponse400
    | GetSpacesSpaceIdAppsAppSchedulesResponse401
    | GetSpacesSpaceIdAppsAppSchedulesResponse403
    | GetSpacesSpaceIdAppsAppSchedulesResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdAppsAppSchedulesResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdAppsAppSchedulesResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdAppsAppSchedulesResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdAppsAppSchedulesResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdAppsAppSchedulesResponse404.from_dict(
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
    GetSpacesSpaceIdAppsAppSchedulesResponse200
    | GetSpacesSpaceIdAppsAppSchedulesResponse400
    | GetSpacesSpaceIdAppsAppSchedulesResponse401
    | GetSpacesSpaceIdAppsAppSchedulesResponse403
    | GetSpacesSpaceIdAppsAppSchedulesResponse404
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
) -> Response[
    GetSpacesSpaceIdAppsAppSchedulesResponse200
    | GetSpacesSpaceIdAppsAppSchedulesResponse400
    | GetSpacesSpaceIdAppsAppSchedulesResponse401
    | GetSpacesSpaceIdAppsAppSchedulesResponse403
    | GetSpacesSpaceIdAppsAppSchedulesResponse404
]:
    """List service schedules.

     List service schedules. Requires the `Schedules` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppSchedulesResponse200 | GetSpacesSpaceIdAppsAppSchedulesResponse400 | GetSpacesSpaceIdAppsAppSchedulesResponse401 | GetSpacesSpaceIdAppsAppSchedulesResponse403 | GetSpacesSpaceIdAppsAppSchedulesResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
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
) -> (
    GetSpacesSpaceIdAppsAppSchedulesResponse200
    | GetSpacesSpaceIdAppsAppSchedulesResponse400
    | GetSpacesSpaceIdAppsAppSchedulesResponse401
    | GetSpacesSpaceIdAppsAppSchedulesResponse403
    | GetSpacesSpaceIdAppsAppSchedulesResponse404
    | None
):
    """List service schedules.

     List service schedules. Requires the `Schedules` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppSchedulesResponse200 | GetSpacesSpaceIdAppsAppSchedulesResponse400 | GetSpacesSpaceIdAppsAppSchedulesResponse401 | GetSpacesSpaceIdAppsAppSchedulesResponse403 | GetSpacesSpaceIdAppsAppSchedulesResponse404
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        client=client,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    GetSpacesSpaceIdAppsAppSchedulesResponse200
    | GetSpacesSpaceIdAppsAppSchedulesResponse400
    | GetSpacesSpaceIdAppsAppSchedulesResponse401
    | GetSpacesSpaceIdAppsAppSchedulesResponse403
    | GetSpacesSpaceIdAppsAppSchedulesResponse404
]:
    """List service schedules.

     List service schedules. Requires the `Schedules` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppSchedulesResponse200 | GetSpacesSpaceIdAppsAppSchedulesResponse400 | GetSpacesSpaceIdAppsAppSchedulesResponse401 | GetSpacesSpaceIdAppsAppSchedulesResponse403 | GetSpacesSpaceIdAppsAppSchedulesResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    GetSpacesSpaceIdAppsAppSchedulesResponse200
    | GetSpacesSpaceIdAppsAppSchedulesResponse400
    | GetSpacesSpaceIdAppsAppSchedulesResponse401
    | GetSpacesSpaceIdAppsAppSchedulesResponse403
    | GetSpacesSpaceIdAppsAppSchedulesResponse404
    | None
):
    """List service schedules.

     List service schedules. Requires the `Schedules` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppSchedulesResponse200 | GetSpacesSpaceIdAppsAppSchedulesResponse400 | GetSpacesSpaceIdAppsAppSchedulesResponse401 | GetSpacesSpaceIdAppsAppSchedulesResponse403 | GetSpacesSpaceIdAppsAppSchedulesResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
        )
    ).parsed
