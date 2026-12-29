from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.delete_spaces_space_id_apps_app_domains_domain_id_response_200 import (
    DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse200,
)
from ...models.delete_spaces_space_id_apps_app_domains_domain_id_response_400 import (
    DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse400,
)
from ...models.delete_spaces_space_id_apps_app_domains_domain_id_response_401 import (
    DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse401,
)
from ...models.delete_spaces_space_id_apps_app_domains_domain_id_response_403 import (
    DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse403,
)
from ...models.delete_spaces_space_id_apps_app_domains_domain_id_response_404 import (
    DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse404,
)
from ...models.delete_spaces_space_id_apps_app_domains_domain_id_response_409 import (
    DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse409,
)
from ...models.delete_spaces_space_id_apps_app_domains_domain_id_response_422 import (
    DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse422,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    space_id: str,
    app: str,
    domain_id: str,
    *,
    idempotency_key: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}
    if not isinstance(idempotency_key, Unset):
        headers["Idempotency-Key"] = idempotency_key

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/spaces/{space_id}/apps/{app}/domains/{domain_id}".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
            domain_id=quote(str(domain_id), safe=""),
        ),
    }

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse200
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse400
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse401
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse403
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse404
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse409
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse422
    | None
):
    if response.status_code == 200:
        response_200 = DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse200.from_dict(
            response.json()
        )

        return response_200

    if response.status_code == 400:
        response_400 = DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse400.from_dict(
            response.json()
        )

        return response_400

    if response.status_code == 401:
        response_401 = DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse401.from_dict(
            response.json()
        )

        return response_401

    if response.status_code == 403:
        response_403 = DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse403.from_dict(
            response.json()
        )

        return response_403

    if response.status_code == 404:
        response_404 = DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse404.from_dict(
            response.json()
        )

        return response_404

    if response.status_code == 409:
        response_409 = DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse409.from_dict(
            response.json()
        )

        return response_409

    if response.status_code == 422:
        response_422 = DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse422.from_dict(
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
    DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse200
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse400
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse401
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse403
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse404
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse409
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse422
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
    domain_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse200
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse400
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse401
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse403
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse404
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse409
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse422
]:
    """Detach a custom domain.

     Detach a custom domain. Requires the `Domains` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        domain_id (str):  Example: domainId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse200 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse400 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse401 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse403 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse404 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse409 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        domain_id=domain_id,
        idempotency_key=idempotency_key,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    space_id: str,
    app: str,
    domain_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse200
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse400
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse401
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse403
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse404
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse409
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse422
    | None
):
    """Detach a custom domain.

     Detach a custom domain. Requires the `Domains` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        domain_id (str):  Example: domainId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse200 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse400 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse401 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse403 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse404 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse409 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse422
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        domain_id=domain_id,
        client=client,
        idempotency_key=idempotency_key,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    domain_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> Response[
    DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse200
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse400
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse401
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse403
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse404
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse409
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse422
]:
    """Detach a custom domain.

     Detach a custom domain. Requires the `Domains` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        domain_id (str):  Example: domainId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse200 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse400 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse401 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse403 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse404 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse409 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse422]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        domain_id=domain_id,
        idempotency_key=idempotency_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    domain_id: str,
    *,
    client: AuthenticatedClient | Client,
    idempotency_key: str | Unset = UNSET,
) -> (
    DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse200
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse400
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse401
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse403
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse404
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse409
    | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse422
    | None
):
    """Detach a custom domain.

     Detach a custom domain. Requires the `Domains` permissions and an API key scope per api-design/01
    §2.4.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        domain_id (str):  Example: domainId_1.
        idempotency_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse200 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse400 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse401 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse403 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse404 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse409 | DeleteSpacesSpaceIdAppsAppDomainsDomainIdResponse422
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            domain_id=domain_id,
            client=client,
            idempotency_key=idempotency_key,
        )
    ).parsed
