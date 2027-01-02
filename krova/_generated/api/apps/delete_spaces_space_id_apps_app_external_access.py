from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.delete_spaces_space_id_apps_app_external_access_response_200 import (
    DeleteSpacesSpaceIdAppsAppExternalAccessResponse200,
)
from ...models.delete_spaces_space_id_apps_app_external_access_response_400 import (
    DeleteSpacesSpaceIdAppsAppExternalAccessResponse400,
)
from ...models.delete_spaces_space_id_apps_app_external_access_response_401 import (
    DeleteSpacesSpaceIdAppsAppExternalAccessResponse401,
)
from ...models.delete_spaces_space_id_apps_app_external_access_response_403 import (
    DeleteSpacesSpaceIdAppsAppExternalAccessResponse403,
)
from ...models.delete_spaces_space_id_apps_app_external_access_response_404 import (
    DeleteSpacesSpaceIdAppsAppExternalAccessResponse404,
)
from ...models.delete_spaces_space_id_apps_app_external_access_response_409 import (
    DeleteSpacesSpaceIdAppsAppExternalAccessResponse409,
)
from ...models.delete_spaces_space_id_apps_app_external_access_response_422 import (
    DeleteSpacesSpaceIdAppsAppExternalAccessResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/spaces/{space_id}/apps/{app}/external-access".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    DeleteSpacesSpaceIdAppsAppExternalAccessResponse200
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse400
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse401
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse403
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse404
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse409
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse422
    | None
):
    if response.status_code == 200:
        response_200 = DeleteSpacesSpaceIdAppsAppExternalAccessResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = DeleteSpacesSpaceIdAppsAppExternalAccessResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = DeleteSpacesSpaceIdAppsAppExternalAccessResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = DeleteSpacesSpaceIdAppsAppExternalAccessResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = DeleteSpacesSpaceIdAppsAppExternalAccessResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = DeleteSpacesSpaceIdAppsAppExternalAccessResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = DeleteSpacesSpaceIdAppsAppExternalAccessResponse422.from_dict(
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
    DeleteSpacesSpaceIdAppsAppExternalAccessResponse200
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse400
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse401
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse403
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse404
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse409
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse422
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
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsAppExternalAccessResponse200
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse400
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse401
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse403
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse404
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse409
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse422
]:
    """Disable external database access (confirm: true; session/OAuth only).

     Disable external database access (confirm: true; session/OAuth only). Requires the `Apps`
    permissions and scope `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsAppExternalAccessResponse200 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse400 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse401 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse403 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse404 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse409 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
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
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsAppExternalAccessResponse200
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse400
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse401
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse403
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse404
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse409
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse422
    | None
):
    """Disable external database access (confirm: true; session/OAuth only).

     Disable external database access (confirm: true; session/OAuth only). Requires the `Apps`
    permissions and scope `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsAppExternalAccessResponse200 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse400 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse401 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse403 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse404 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse409 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse422
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsAppExternalAccessResponse200
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse400
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse401
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse403
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse404
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse409
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse422
]:
    """Disable external database access (confirm: true; session/OAuth only).

     Disable external database access (confirm: true; session/OAuth only). Requires the `Apps`
    permissions and scope `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsAppExternalAccessResponse200 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse400 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse401 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse403 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse404 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse409 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsAppExternalAccessResponse200
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse400
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse401
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse403
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse404
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse409
    | DeleteSpacesSpaceIdAppsAppExternalAccessResponse422
    | None
):
    """Disable external database access (confirm: true; session/OAuth only).

     Disable external database access (confirm: true; session/OAuth only). Requires the `Apps`
    permissions and scope `dashboard_session` (dashboard session or OAuth only; API keys are refused).

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsAppExternalAccessResponse200 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse400 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse401 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse403 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse404 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse409 | DeleteSpacesSpaceIdAppsAppExternalAccessResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
