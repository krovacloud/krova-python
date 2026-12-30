from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_apps_app_deployments_response_200 import (
    GetSpacesSpaceIdAppsAppDeploymentsResponse200,
)
from ...models.get_spaces_space_id_apps_app_deployments_response_400 import (
    GetSpacesSpaceIdAppsAppDeploymentsResponse400,
)
from ...models.get_spaces_space_id_apps_app_deployments_response_401 import (
    GetSpacesSpaceIdAppsAppDeploymentsResponse401,
)
from ...models.get_spaces_space_id_apps_app_deployments_response_403 import (
    GetSpacesSpaceIdAppsAppDeploymentsResponse403,
)
from ...models.get_spaces_space_id_apps_app_deployments_response_404 import (
    GetSpacesSpaceIdAppsAppDeploymentsResponse404,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    *,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["limit"] = limit

    params["cursor"] = cursor

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/apps/{app}/deployments".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdAppsAppDeploymentsResponse200
    | GetSpacesSpaceIdAppsAppDeploymentsResponse400
    | GetSpacesSpaceIdAppsAppDeploymentsResponse401
    | GetSpacesSpaceIdAppsAppDeploymentsResponse403
    | GetSpacesSpaceIdAppsAppDeploymentsResponse404
    | None
):
    if response.status_code == 200:
        response_200 = GetSpacesSpaceIdAppsAppDeploymentsResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = GetSpacesSpaceIdAppsAppDeploymentsResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = GetSpacesSpaceIdAppsAppDeploymentsResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = GetSpacesSpaceIdAppsAppDeploymentsResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = GetSpacesSpaceIdAppsAppDeploymentsResponse404.from_dict(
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
    GetSpacesSpaceIdAppsAppDeploymentsResponse200
    | GetSpacesSpaceIdAppsAppDeploymentsResponse400
    | GetSpacesSpaceIdAppsAppDeploymentsResponse401
    | GetSpacesSpaceIdAppsAppDeploymentsResponse403
    | GetSpacesSpaceIdAppsAppDeploymentsResponse404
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
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdAppsAppDeploymentsResponse200
    | GetSpacesSpaceIdAppsAppDeploymentsResponse400
    | GetSpacesSpaceIdAppsAppDeploymentsResponse401
    | GetSpacesSpaceIdAppsAppDeploymentsResponse403
    | GetSpacesSpaceIdAppsAppDeploymentsResponse404
]:
    """List deployments for an app.

     List deployments newest first with the applicable step timeline, timings and duration, trigger and
    actor, source repo/branch/commit or image and digest, release number and short digest, verify
    result, and mapped error copy. Requires the `Deployments` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppDeploymentsResponse200 | GetSpacesSpaceIdAppsAppDeploymentsResponse400 | GetSpacesSpaceIdAppsAppDeploymentsResponse401 | GetSpacesSpaceIdAppsAppDeploymentsResponse403 | GetSpacesSpaceIdAppsAppDeploymentsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        limit=limit,
        cursor=cursor,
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
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdAppsAppDeploymentsResponse200
    | GetSpacesSpaceIdAppsAppDeploymentsResponse400
    | GetSpacesSpaceIdAppsAppDeploymentsResponse401
    | GetSpacesSpaceIdAppsAppDeploymentsResponse403
    | GetSpacesSpaceIdAppsAppDeploymentsResponse404
    | None
):
    """List deployments for an app.

     List deployments newest first with the applicable step timeline, timings and duration, trigger and
    actor, source repo/branch/commit or image and digest, release number and short digest, verify
    result, and mapped error copy. Requires the `Deployments` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppDeploymentsResponse200 | GetSpacesSpaceIdAppsAppDeploymentsResponse400 | GetSpacesSpaceIdAppsAppDeploymentsResponse401 | GetSpacesSpaceIdAppsAppDeploymentsResponse403 | GetSpacesSpaceIdAppsAppDeploymentsResponse404
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        client=client,
        limit=limit,
        cursor=cursor,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
) -> Response[
    GetSpacesSpaceIdAppsAppDeploymentsResponse200
    | GetSpacesSpaceIdAppsAppDeploymentsResponse400
    | GetSpacesSpaceIdAppsAppDeploymentsResponse401
    | GetSpacesSpaceIdAppsAppDeploymentsResponse403
    | GetSpacesSpaceIdAppsAppDeploymentsResponse404
]:
    """List deployments for an app.

     List deployments newest first with the applicable step timeline, timings and duration, trigger and
    actor, source repo/branch/commit or image and digest, release number and short digest, verify
    result, and mapped error copy. Requires the `Deployments` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppDeploymentsResponse200 | GetSpacesSpaceIdAppsAppDeploymentsResponse400 | GetSpacesSpaceIdAppsAppDeploymentsResponse401 | GetSpacesSpaceIdAppsAppDeploymentsResponse403 | GetSpacesSpaceIdAppsAppDeploymentsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        limit=limit,
        cursor=cursor,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    limit: int | Unset = 20,
    cursor: str | Unset = UNSET,
) -> (
    GetSpacesSpaceIdAppsAppDeploymentsResponse200
    | GetSpacesSpaceIdAppsAppDeploymentsResponse400
    | GetSpacesSpaceIdAppsAppDeploymentsResponse401
    | GetSpacesSpaceIdAppsAppDeploymentsResponse403
    | GetSpacesSpaceIdAppsAppDeploymentsResponse404
    | None
):
    """List deployments for an app.

     List deployments newest first with the applicable step timeline, timings and duration, trigger and
    actor, source repo/branch/commit or image and digest, release number and short digest, verify
    result, and mapped error copy. Requires the `Deployments` permissions and an API key scope per api-
    design/01 §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        limit (int | Unset):  Default: 20.
        cursor (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppDeploymentsResponse200 | GetSpacesSpaceIdAppsAppDeploymentsResponse400 | GetSpacesSpaceIdAppsAppDeploymentsResponse401 | GetSpacesSpaceIdAppsAppDeploymentsResponse403 | GetSpacesSpaceIdAppsAppDeploymentsResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            limit=limit,
            cursor=cursor,
        )
    ).parsed
