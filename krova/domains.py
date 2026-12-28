"""Custom domains on a Cube: list, add, update, DNS records and delete."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
from typing import Any, Literal

from ._generated.api.domains import (
    delete_spaces_space_id_cubes_cube_id_domains_mapping_id as _delete_domain,
)
from ._generated.api.domains import (
    get_spaces_space_id_cubes_cube_id_domains as _list_domains,
)
from ._generated.api.domains import (
    get_spaces_space_id_cubes_cube_id_domains_mapping_id_records as _get_records,
)
from ._generated.api.domains import (
    patch_spaces_space_id_cubes_cube_id_domains_mapping_id as _update_domain,
)
from ._generated.api.domains import (
    post_spaces_space_id_cubes_cube_id_domains as _create_domain,
)
from ._generated.models.dns_record import DnsRecord
from ._generated.models.domain import Domain
from ._generated.models.get_spaces_space_id_cubes_cube_id_domains_mapping_id_records_response_200 import (  # noqa: E501
    GetSpacesSpaceIdCubesCubeIdDomainsMappingIdRecordsResponse200,
)
from ._generated.models.get_spaces_space_id_cubes_cube_id_domains_response_200 import (
    GetSpacesSpaceIdCubesCubeIdDomainsResponse200,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_domains_body_origin_scheme import (
    PostSpacesSpaceIdCubesCubeIdDomainsBodyOriginScheme,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_domains_body_proxy_protocol_type_0 import (  # noqa: E501
    PostSpacesSpaceIdCubesCubeIdDomainsBodyProxyProtocolType0,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_domains_body_security_headers_mode import (  # noqa: E501
    PostSpacesSpaceIdCubesCubeIdDomainsBodySecurityHeadersMode,
)
from ._generated.types import UNSET, Unset
from ._http import JsonBody, Transport, body_dict, complete_page


def _enum(cls: type[Enum], value: str | None) -> str | None:
    """Check ``value`` against the spec's enum before it is sent; ``None`` passes through."""
    return None if value is None else str(cls(value).value)


# The most items the API returns per page.
_MAX_PAGE_SIZE = 100


@dataclass(frozen=True)
class DomainPage:
    """One page of ``Domains.list_page``: the domains on it and where they sit in the list."""

    domains: list[Domain]
    page: int
    limit: int
    total: int
    total_pages: int


@dataclass(frozen=True)
class DomainCreated:
    """A new domain and the DNS records you must publish for it to work.

    An ordinary subdomain needs one CNAME. A wildcard needs three: an ownership TXT, the routing
    CNAME and an ``_acme-challenge`` CNAME. The routing record may sit behind Cloudflare's proxy
    (``proxy_ok``); the ``_acme-challenge`` record must not (``must_be_grey``).
    """

    domain: Domain
    records: list[DnsRecord]


class Domains:
    """``client.domains``: the custom domains of a Space's Cubes."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list_page(
        self,
        cube_id: str,
        *,
        page: int | None = None,
        limit: int | None = None,
    ) -> DomainPage:
        """Fetch one page of the domains attached to a Cube, with their place in the whole list.

        Leave ``page`` and ``limit`` out to take the API's defaults (page 1, 10 per page); the
        API clamps ``limit`` to 1 to 100. For every domain, call ``list`` instead.
        """
        response = self._transport.call(
            _list_domains,
            self._space_id,
            cube_id,
            page=UNSET if page is None else page,
            limit=UNSET if limit is None else limit,
        )
        data = response.json()
        if "pagination" not in data:
            data["pagination"] = complete_page(data["domains"])
        parsed = GetSpacesSpaceIdCubesCubeIdDomainsResponse200.from_dict(data)
        return DomainPage(
            domains=parsed.domains,
            page=parsed.pagination.page,
            limit=parsed.pagination.limit,
            total=parsed.pagination.total,
            total_pages=parsed.pagination.total_pages,
        )

    def list(self, cube_id: str) -> list[Domain]:
        """List every domain attached to a Cube.

        The API returns 10 domains per page unless asked for more, so this reads each page at 100
        until the last one. The pages are read one after another, so a domain added or removed
        while the walk runs shifts the later ones: one that moves down a page is seen twice and
        returned once, and one that moves up a page can be missed. Call ``list`` again if domains
        are changing while you read them.
        """
        domains: dict[str, Domain] = {}
        page = 1
        while True:
            result = self.list_page(cube_id, page=page, limit=_MAX_PAGE_SIZE)
            for domain in result.domains:
                domains.setdefault(domain.id, domain)
            if page >= result.total_pages:
                return list(domains.values())
            page += 1

    def create(
        self,
        cube_id: str,
        *,
        domain: str,
        port: int,
        security_headers_mode: Literal["enforced", "app_managed"] | Unset = UNSET,
        response_header_timeout_secs: int | Unset = UNSET,
        response_header_overrides: Mapping[str, Any] | None | Unset = UNSET,
        request_header_overrides: Mapping[str, Any] | None | Unset = UNSET,
        max_request_body_mb: int | None | Unset = UNSET,
        cors_config: Mapping[str, Any] | None | Unset = UNSET,
        origin_scheme: Literal["http", "https"] | Unset = UNSET,
        proxy_protocol: Literal["v1", "v2"] | None | Unset = UNSET,
        confirm_mixed_proxy_protocol: bool | Unset = UNSET,
        response_compression: bool | Unset = UNSET,
        ip_allow_list: Sequence[str] | None | Unset = UNSET,
        ip_deny_list: Sequence[str] | None | Unset = UNSET,
        basic_auth_user: str | None | Unset = UNSET,
        basic_auth_password: str | Unset = UNSET,
        idempotency_key: str | None = None,
    ) -> DomainCreated:
        """Attach a hostname to a Cube port. Returns the domain and the DNS records to publish.

        Every setting is optional; leave one out to take the API's default. ``None`` clears the
        nullable ones. See ``update`` for what each setting does. An ``idempotency_key`` makes a
        retried create return the original domain.
        """
        body = self._body(
            domain=domain,
            port=port,
            security_headers_mode=security_headers_mode,
            response_header_timeout_secs=response_header_timeout_secs,
            response_header_overrides=response_header_overrides,
            request_header_overrides=request_header_overrides,
            max_request_body_mb=max_request_body_mb,
            cors_config=cors_config,
            origin_scheme=origin_scheme,
            proxy_protocol=proxy_protocol,
            confirm_mixed_proxy_protocol=confirm_mixed_proxy_protocol,
            response_compression=response_compression,
            ip_allow_list=ip_allow_list,
            ip_deny_list=ip_deny_list,
            basic_auth_user=basic_auth_user,
            basic_auth_password=basic_auth_password,
        )
        response = self._transport.call(
            _create_domain,
            self._space_id,
            cube_id,
            body=body,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )
        data = response.json()
        return DomainCreated(
            domain=Domain.from_dict(data["domain"]),
            records=[DnsRecord.from_dict(r) for r in data["records"]],
        )

    def update(
        self,
        cube_id: str,
        mapping_id: str,
        *,
        security_headers_mode: Literal["enforced", "app_managed"] | Unset = UNSET,
        response_header_timeout_secs: int | Unset = UNSET,
        response_header_overrides: Mapping[str, Any] | None | Unset = UNSET,
        request_header_overrides: Mapping[str, Any] | None | Unset = UNSET,
        max_request_body_mb: int | None | Unset = UNSET,
        cors_config: Mapping[str, Any] | None | Unset = UNSET,
        origin_scheme: Literal["http", "https"] | Unset = UNSET,
        proxy_protocol: Literal["v1", "v2"] | None | Unset = UNSET,
        confirm_mixed_proxy_protocol: bool | Unset = UNSET,
        response_compression: bool | Unset = UNSET,
        ip_allow_list: Sequence[str] | None | Unset = UNSET,
        ip_deny_list: Sequence[str] | None | Unset = UNSET,
        basic_auth_user: str | None | Unset = UNSET,
        basic_auth_password: str | Unset = UNSET,
    ) -> Domain:
        """Change a domain's settings and return it, updated. Only what you pass is sent.

        - ``security_headers_mode``: ``"enforced"`` (default) lets the proxy set the platform
          security headers; ``"app_managed"`` lets the app's own headers through.
        - ``response_header_timeout_secs``: how long the app may take to send response headers
          (default 300). Streaming is unaffected.
        - ``response_header_overrides``, ``request_header_overrides``: ``{"set": {name: value},
          "remove": [name, ...]}``. ``None`` clears all.
        - ``max_request_body_mb``: largest request body; ``None`` is unlimited (the default).
        - ``cors_config``: a CORS policy answered at the edge, in the API's own key names, for
          example ``{"allowedOrigins": ["https://example.com"], "maxAgeSeconds": 600}``. ``None``
          turns CORS off.
        - ``origin_scheme``: ``"http"`` (default) or ``"https"``, the scheme the edge speaks to the
          Cube.
        - ``proxy_protocol``: ``"v1"`` or ``"v2"`` sends a PROXY protocol header to the Cube;
          ``None`` turns it off. Every domain on one Cube port must agree: otherwise the API
          answers 409 unless ``confirm_mixed_proxy_protocol`` is true.
        - ``response_compression``: edge gzip/zstd compression (default off).
        - ``ip_allow_list``, ``ip_deny_list``: visitor IPs or CIDRs; an allow-list lets only those
          through, a deny-list answers 403. ``None`` or empty means open.
        - ``basic_auth_user`` and ``basic_auth_password``: HTTP Basic Auth. Setting a user needs a
          password, which is hashed on the server and never returned. ``None`` for the user clears
          it.
        """
        body = self._body(
            security_headers_mode=security_headers_mode,
            response_header_timeout_secs=response_header_timeout_secs,
            response_header_overrides=response_header_overrides,
            request_header_overrides=request_header_overrides,
            max_request_body_mb=max_request_body_mb,
            cors_config=cors_config,
            origin_scheme=origin_scheme,
            proxy_protocol=proxy_protocol,
            confirm_mixed_proxy_protocol=confirm_mixed_proxy_protocol,
            response_compression=response_compression,
            ip_allow_list=ip_allow_list,
            ip_deny_list=ip_deny_list,
            basic_auth_user=basic_auth_user,
            basic_auth_password=basic_auth_password,
        )
        response = self._transport.call(
            _update_domain, self._space_id, cube_id, mapping_id, body=body
        )
        return Domain.from_dict(response.json()["domain"])

    def records(
        self, cube_id: str, mapping_id: str
    ) -> GetSpacesSpaceIdCubesCubeIdDomainsMappingIdRecordsResponse200:
        """The DNS records a domain needs, and for each what Krova currently sees in public DNS.

        A record in state ``missing`` is not published yet, which is expected before you create it.
        """
        response = self._transport.call(_get_records, self._space_id, cube_id, mapping_id)
        return GetSpacesSpaceIdCubesCubeIdDomainsMappingIdRecordsResponse200.from_dict(
            response.json()
        )

    def delete(self, cube_id: str, mapping_id: str) -> None:
        """Detach a domain from the Cube."""
        self._transport.call(_delete_domain, self._space_id, cube_id, mapping_id)

    @staticmethod
    def _body(**fields: Any) -> JsonBody:
        """Check the enum settings against the spec, then build the JSON body."""
        for key, enum in (
            ("security_headers_mode", PostSpacesSpaceIdCubesCubeIdDomainsBodySecurityHeadersMode),
            ("origin_scheme", PostSpacesSpaceIdCubesCubeIdDomainsBodyOriginScheme),
            ("proxy_protocol", PostSpacesSpaceIdCubesCubeIdDomainsBodyProxyProtocolType0),
        ):
            if not isinstance(fields[key], Unset):
                fields[key] = _enum(enum, fields[key])
        for key in ("ip_allow_list", "ip_deny_list"):
            if isinstance(fields[key], Sequence) and not isinstance(fields[key], str):
                fields[key] = list(fields[key])
        return JsonBody(body_dict(**fields))
