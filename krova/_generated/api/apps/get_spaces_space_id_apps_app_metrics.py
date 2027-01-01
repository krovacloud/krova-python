from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_apps_app_metrics_range import (
    GetSpacesSpaceIdAppsAppMetricsRange,
)
from ...models.get_spaces_space_id_apps_app_metrics_response_200 import (
    GetSpacesSpaceIdAppsAppMetricsResponse200,
)
from ...models.get_spaces_space_id_apps_app_metrics_response_400 import (
    GetSpacesSpaceIdAppsAppMetricsResponse400,
)
from ...models.get_spaces_space_id_apps_app_metrics_response_401 import (
    GetSpacesSpaceIdAppsAppMetricsResponse401,
)
from ...models.get_spaces_space_id_apps_app_metrics_response_403 import (
    GetSpacesSpaceIdAppsAppMetricsResponse403,
)
from ...models.get_spaces_space_id_apps_app_metrics_response_404 import (
    GetSpacesSpaceIdAppsAppMetricsResponse404,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    *,
    range_: GetSpacesSpaceIdAppsAppMetricsRange | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_range_: str | Unset = UNSET
    if not isinstance(range_, Unset):
        json_range_ = range_.value

    params["range"] = json_range_

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/apps/{app}/metrics".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdAppsAppMetricsResponse200
    | GetSpacesSpaceIdAppsAppMetricsResponse400
    | GetSpacesSpaceIdAppsAppMetricsResponse401
    | GetSpacesSpaceIdAppsAppMetricsResponse403
    | GetSpacesSpaceIdAppsAppMetricsResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdAppsAppMetricsResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdAppsAppMetricsResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdAppsAppMetricsResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdAppsAppMetricsResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdAppsAppMetricsResponse404.from_dict(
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
    GetSpacesSpaceIdAppsAppMetricsResponse200
    | GetSpacesSpaceIdAppsAppMetricsResponse400
    | GetSpacesSpaceIdAppsAppMetricsResponse401
    | GetSpacesSpaceIdAppsAppMetricsResponse403
    | GetSpacesSpaceIdAppsAppMetricsResponse404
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
    range_: GetSpacesSpaceIdAppsAppMetricsRange | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdAppsAppMetricsResponse200
    | GetSpacesSpaceIdAppsAppMetricsResponse400
    | GetSpacesSpaceIdAppsAppMetricsResponse401
    | GetSpacesSpaceIdAppsAppMetricsResponse403
    | GetSpacesSpaceIdAppsAppMetricsResponse404
]:
    """Display-only app runtime metrics (CPU, memory, restarts, stale state) for 1h/6h/24h/7d.

     Display-only app runtime metrics (CPU, memory, restarts, stale state) for 1h/6h/24h/7d. Requires the
    `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        range_ (GetSpacesSpaceIdAppsAppMetricsRange | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppMetricsResponse200 | GetSpacesSpaceIdAppsAppMetricsResponse400 | GetSpacesSpaceIdAppsAppMetricsResponse401 | GetSpacesSpaceIdAppsAppMetricsResponse403 | GetSpacesSpaceIdAppsAppMetricsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        range_=range_,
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
    range_: GetSpacesSpaceIdAppsAppMetricsRange | Unset = UNSET,
) -> (
    GetSpacesSpaceIdAppsAppMetricsResponse200
    | GetSpacesSpaceIdAppsAppMetricsResponse400
    | GetSpacesSpaceIdAppsAppMetricsResponse401
    | GetSpacesSpaceIdAppsAppMetricsResponse403
    | GetSpacesSpaceIdAppsAppMetricsResponse404
    | None
):
    """Display-only app runtime metrics (CPU, memory, restarts, stale state) for 1h/6h/24h/7d.

     Display-only app runtime metrics (CPU, memory, restarts, stale state) for 1h/6h/24h/7d. Requires the
    `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        range_ (GetSpacesSpaceIdAppsAppMetricsRange | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppMetricsResponse200 | GetSpacesSpaceIdAppsAppMetricsResponse400 | GetSpacesSpaceIdAppsAppMetricsResponse401 | GetSpacesSpaceIdAppsAppMetricsResponse403 | GetSpacesSpaceIdAppsAppMetricsResponse404
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        client=client,
        range_=range_,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    range_: GetSpacesSpaceIdAppsAppMetricsRange | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdAppsAppMetricsResponse200
    | GetSpacesSpaceIdAppsAppMetricsResponse400
    | GetSpacesSpaceIdAppsAppMetricsResponse401
    | GetSpacesSpaceIdAppsAppMetricsResponse403
    | GetSpacesSpaceIdAppsAppMetricsResponse404
]:
    """Display-only app runtime metrics (CPU, memory, restarts, stale state) for 1h/6h/24h/7d.

     Display-only app runtime metrics (CPU, memory, restarts, stale state) for 1h/6h/24h/7d. Requires the
    `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        range_ (GetSpacesSpaceIdAppsAppMetricsRange | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppMetricsResponse200 | GetSpacesSpaceIdAppsAppMetricsResponse400 | GetSpacesSpaceIdAppsAppMetricsResponse401 | GetSpacesSpaceIdAppsAppMetricsResponse403 | GetSpacesSpaceIdAppsAppMetricsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        range_=range_,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    range_: GetSpacesSpaceIdAppsAppMetricsRange | Unset = UNSET,
) -> (
    GetSpacesSpaceIdAppsAppMetricsResponse200
    | GetSpacesSpaceIdAppsAppMetricsResponse400
    | GetSpacesSpaceIdAppsAppMetricsResponse401
    | GetSpacesSpaceIdAppsAppMetricsResponse403
    | GetSpacesSpaceIdAppsAppMetricsResponse404
    | None
):
    """Display-only app runtime metrics (CPU, memory, restarts, stale state) for 1h/6h/24h/7d.

     Display-only app runtime metrics (CPU, memory, restarts, stale state) for 1h/6h/24h/7d. Requires the
    `Apps` permissions and an API key scope per api-design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        range_ (GetSpacesSpaceIdAppsAppMetricsRange | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppMetricsResponse200 | GetSpacesSpaceIdAppsAppMetricsResponse400 | GetSpacesSpaceIdAppsAppMetricsResponse401 | GetSpacesSpaceIdAppsAppMetricsResponse403 | GetSpacesSpaceIdAppsAppMetricsResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            range_=range_,
        )
    ).parsed
