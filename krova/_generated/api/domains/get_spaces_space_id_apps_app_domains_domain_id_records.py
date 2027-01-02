from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.get_spaces_space_id_apps_app_domains_domain_id_records_response_200 import (
    GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200,
)
from ...models.get_spaces_space_id_apps_app_domains_domain_id_records_response_400 import (
    GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse400,
)
from ...models.get_spaces_space_id_apps_app_domains_domain_id_records_response_401 import (
    GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse401,
)
from ...models.get_spaces_space_id_apps_app_domains_domain_id_records_response_403 import (
    GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse403,
)
from ...models.get_spaces_space_id_apps_app_domains_domain_id_records_response_404 import (
    GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse404,
)
from ...types import Response


def _get_kwargs(
    space_id: str,
    app: str,
    domain_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/spaces/{space_id}/apps/{app}/domains/{domain_id}/records".format(
            space_id=quote(str(space_id), safe=""),
            app=quote(str(app), safe=""),
            domain_id=quote(str(domain_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> (
    GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse400
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse401
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse403
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse404
    | None
):
    if response.status_code == 200:
        response_200 = (
            GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200.from_dict(
                response.json()
            )
        )

        return response_200

    if response.status_code == 400:
        response_400 = (
            GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse400.from_dict(
                response.json()
            )
        )

        return response_400

    if response.status_code == 401:
        response_401 = (
            GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse401.from_dict(
                response.json()
            )
        )

        return response_401

    if response.status_code == 403:
        response_403 = (
            GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse403.from_dict(
                response.json()
            )
        )

        return response_403

    if response.status_code == 404:
        response_404 = (
            GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse404.from_dict(
                response.json()
            )
        )

        return response_404

    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx.Response
) -> Response[
    GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse400
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse401
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse403
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse404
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
) -> Response[
    GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse400
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse401
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse403
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse404
]:
    """DNS records this app domain needs, with their live status and TLS state.

     Every DNS record required for the domain to work, each checked against live DNS: the routing CNAME
    or A record points at this workspace's Cube host (never a fixed placeholder), a wildcard also needs
    the ownership TXT and `_acme-challenge` records, and a default domain has no records to create.
    `state` is per record: `found`, `missing` (not published yet, expected before you add it and never
    an error), `mismatch` (something else is there) or `unknown` (we could not check, never a statement
    about your DNS). The response also carries the domain's `verified` state, `lastCheckedAt`,
    `verificationError` and derived `tls` state. Each call performs live DNS lookups and is rate limited
    (429 with Retry-After). Requires the `Domains` permissions and API key scope `apps:read`.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        domain_id (str):  Example: domainId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse400 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse401 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse403 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        domain_id=domain_id,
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
) -> (
    GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse400
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse401
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse403
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse404
    | None
):
    """DNS records this app domain needs, with their live status and TLS state.

     Every DNS record required for the domain to work, each checked against live DNS: the routing CNAME
    or A record points at this workspace's Cube host (never a fixed placeholder), a wildcard also needs
    the ownership TXT and `_acme-challenge` records, and a default domain has no records to create.
    `state` is per record: `found`, `missing` (not published yet, expected before you add it and never
    an error), `mismatch` (something else is there) or `unknown` (we could not check, never a statement
    about your DNS). The response also carries the domain's `verified` state, `lastCheckedAt`,
    `verificationError` and derived `tls` state. Each call performs live DNS lookups and is rate limited
    (429 with Retry-After). Requires the `Domains` permissions and API key scope `apps:read`.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        domain_id (str):  Example: domainId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse400 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse401 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse403 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse404
    """

    return sync_detailed(
        space_id=space_id,
        app=app,
        domain_id=domain_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    space_id: str,
    app: str,
    domain_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[
    GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse400
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse401
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse403
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse404
]:
    """DNS records this app domain needs, with their live status and TLS state.

     Every DNS record required for the domain to work, each checked against live DNS: the routing CNAME
    or A record points at this workspace's Cube host (never a fixed placeholder), a wildcard also needs
    the ownership TXT and `_acme-challenge` records, and a default domain has no records to create.
    `state` is per record: `found`, `missing` (not published yet, expected before you add it and never
    an error), `mismatch` (something else is there) or `unknown` (we could not check, never a statement
    about your DNS). The response also carries the domain's `verified` state, `lastCheckedAt`,
    `verificationError` and derived `tls` state. Each call performs live DNS lookups and is rate limited
    (429 with Retry-After). Requires the `Domains` permissions and API key scope `apps:read`.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        domain_id (str):  Example: domainId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse400 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse401 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse403 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse404]
    """

    kwargs = _get_kwargs(
        space_id=space_id,
        app=app,
        domain_id=domain_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    space_id: str,
    app: str,
    domain_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> (
    GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse400
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse401
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse403
    | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse404
    | None
):
    """DNS records this app domain needs, with their live status and TLS state.

     Every DNS record required for the domain to work, each checked against live DNS: the routing CNAME
    or A record points at this workspace's Cube host (never a fixed placeholder), a wildcard also needs
    the ownership TXT and `_acme-challenge` records, and a default domain has no records to create.
    `state` is per record: `found`, `missing` (not published yet, expected before you add it and never
    an error), `mismatch` (something else is there) or `unknown` (we could not check, never a statement
    about your DNS). The response also carries the domain's `verified` state, `lastCheckedAt`,
    `verificationError` and derived `tls` state. Each call performs live DNS lookups and is rate limited
    (429 with Retry-After). Requires the `Domains` permissions and API key scope `apps:read`.

    Args:
        space_id (str):  Example: space_1.
        app (str):  Example: app_1.
        domain_id (str):  Example: domainId_1.

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse400 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse401 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse403 | GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse404
    """

    return (
        await asyncio_detailed(
            space_id=space_id,
            app=app,
            domain_id=domain_id,
            client=client,
        )
    ).parsed
