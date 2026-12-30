from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_apps_app_build_estimate_response_200 import (
    GetSpacesSpaceIdAppsAppBuildEstimateResponse200,
)
from ...models.get_spaces_space_id_apps_app_build_estimate_response_400 import (
    GetSpacesSpaceIdAppsAppBuildEstimateResponse400,
)
from ...models.get_spaces_space_id_apps_app_build_estimate_response_401 import (
    GetSpacesSpaceIdAppsAppBuildEstimateResponse401,
)
from ...models.get_spaces_space_id_apps_app_build_estimate_response_403 import (
    GetSpacesSpaceIdAppsAppBuildEstimateResponse403,
)
from ...models.get_spaces_space_id_apps_app_build_estimate_response_404 import (
    GetSpacesSpaceIdAppsAppBuildEstimateResponse404,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    app: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/apps/{app}/build-estimate".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdAppsAppBuildEstimateResponse200
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse400
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse401
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse403
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdAppsAppBuildEstimateResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdAppsAppBuildEstimateResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdAppsAppBuildEstimateResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdAppsAppBuildEstimateResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdAppsAppBuildEstimateResponse404.from_dict(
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
    GetSpacesSpaceIdAppsAppBuildEstimateResponse200
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse400
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse401
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse403
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse404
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
    GetSpacesSpaceIdAppsAppBuildEstimateResponse200
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse400
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse401
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse403
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse404
]:
    """Build memory estimate for the app's repository (versioned table, 6 GB build budget, 4 vCPU / 8 GiB /
    40 GB lease; never blocks in P0).

     Build memory estimate for the app's repository (versioned table, 6 GB build budget, 4 vCPU / 8 GiB /
    40 GB lease; never blocks in P0). Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppBuildEstimateResponse200 | GetSpacesSpaceIdAppsAppBuildEstimateResponse400 | GetSpacesSpaceIdAppsAppBuildEstimateResponse401 | GetSpacesSpaceIdAppsAppBuildEstimateResponse403 | GetSpacesSpaceIdAppsAppBuildEstimateResponse404]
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
    GetSpacesSpaceIdAppsAppBuildEstimateResponse200
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse400
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse401
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse403
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse404
    | None
):
    """Build memory estimate for the app's repository (versioned table, 6 GB build budget, 4 vCPU / 8 GiB /
    40 GB lease; never blocks in P0).

     Build memory estimate for the app's repository (versioned table, 6 GB build budget, 4 vCPU / 8 GiB /
    40 GB lease; never blocks in P0). Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppBuildEstimateResponse200 | GetSpacesSpaceIdAppsAppBuildEstimateResponse400 | GetSpacesSpaceIdAppsAppBuildEstimateResponse401 | GetSpacesSpaceIdAppsAppBuildEstimateResponse403 | GetSpacesSpaceIdAppsAppBuildEstimateResponse404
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
    GetSpacesSpaceIdAppsAppBuildEstimateResponse200
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse400
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse401
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse403
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse404
]:
    """Build memory estimate for the app's repository (versioned table, 6 GB build budget, 4 vCPU / 8 GiB /
    40 GB lease; never blocks in P0).

     Build memory estimate for the app's repository (versioned table, 6 GB build budget, 4 vCPU / 8 GiB /
    40 GB lease; never blocks in P0). Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppBuildEstimateResponse200 | GetSpacesSpaceIdAppsAppBuildEstimateResponse400 | GetSpacesSpaceIdAppsAppBuildEstimateResponse401 | GetSpacesSpaceIdAppsAppBuildEstimateResponse403 | GetSpacesSpaceIdAppsAppBuildEstimateResponse404]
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
    GetSpacesSpaceIdAppsAppBuildEstimateResponse200
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse400
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse401
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse403
    | GetSpacesSpaceIdAppsAppBuildEstimateResponse404
    | None
):
    """Build memory estimate for the app's repository (versioned table, 6 GB build budget, 4 vCPU / 8 GiB /
    40 GB lease; never blocks in P0).

     Build memory estimate for the app's repository (versioned table, 6 GB build budget, 4 vCPU / 8 GiB /
    40 GB lease; never blocks in P0). Requires the `Apps` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppBuildEstimateResponse200 | GetSpacesSpaceIdAppsAppBuildEstimateResponse400 | GetSpacesSpaceIdAppsAppBuildEstimateResponse401 | GetSpacesSpaceIdAppsAppBuildEstimateResponse403 | GetSpacesSpaceIdAppsAppBuildEstimateResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
        )
    ).parsed
