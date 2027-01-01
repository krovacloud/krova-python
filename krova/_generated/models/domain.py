from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.domain_origin_scheme import DomainOriginScheme
from ..models.domain_proxy_protocol_type_0 import DomainProxyProtocolType0
from ..models.domain_security_headers_mode import DomainSecurityHeadersMode
from ..models.domain_wildcard_cert_state_type_0 import DomainWildcardCertStateType0

if TYPE_CHECKING:
    from ..models.domain_cors_config_type_0 import DomainCorsConfigType0
    from ..models.domain_request_header_overrides_type_0 import (
        DomainRequestHeaderOverridesType0,
    )
    from ..models.domain_response_header_overrides_type_0 import (
        DomainResponseHeaderOverridesType0,
    )


T = TypeVar("T", bound="Domain")


@_attrs_define
class Domain:
    """
    Example:
        {'acmeDelegationTarget': None, 'basicAuthEnabled': False, 'basicAuthUser': None, 'corsConfig': None,
            'createdAt': '2026-01-01T00:00:00Z', 'cubeId': 'tz4a98xxat96iws9zmbrgj3a', 'domain': 'app.example.com', 'id':
            'm6f2jx0pe9tk4wb1ra8dsnyc', 'ingressStatus': 'live', 'ipAllowList': None, 'ipDenyList': None, 'isWildcard':
            False, 'maxRequestBodyMb': None, 'originScheme': 'http', 'port': 8080, 'proxyProtocol': None,
            'requestHeaderOverrides': None, 'responseCompression': False, 'responseHeaderOverrides': None,
            'responseHeaderTimeoutSecs': 60, 'securityHeadersMode': 'enforced', 'status': 'active', 'updatedAt':
            '2026-01-01T00:00:00Z', 'wildcardCertState': None}

    Attributes:
        acme_delegation_target (None | str):
        basic_auth_enabled (bool):
        basic_auth_user (None | str):
        cors_config (DomainCorsConfigType0 | None):
        created_at (datetime.datetime):
        cube_id (str):
        domain (str):
        id (str):
        ingress_status (None | str):
        ip_allow_list (list[str] | None):
        ip_deny_list (list[str] | None):
        is_wildcard (bool):
        max_request_body_mb (int | None):
        origin_scheme (DomainOriginScheme):
        port (int | None):
        proxy_protocol (DomainProxyProtocolType0 | None):
        request_header_overrides (DomainRequestHeaderOverridesType0 | None): Header rewrites: `set` adds/overwrites,
            `remove` deletes. Null clears all.
        response_compression (bool):
        response_header_overrides (DomainResponseHeaderOverridesType0 | None): Header rewrites: `set` adds/overwrites,
            `remove` deletes. Null clears all.
        response_header_timeout_secs (int):
        security_headers_mode (DomainSecurityHeadersMode):
        status (str):
        updated_at (datetime.datetime):
        wildcard_cert_state (DomainWildcardCertStateType0 | None):
    """

    acme_delegation_target: None | str
    basic_auth_enabled: bool
    basic_auth_user: None | str
    cors_config: DomainCorsConfigType0 | None
    created_at: datetime.datetime
    cube_id: str
    domain: str
    id: str
    ingress_status: None | str
    ip_allow_list: list[str] | None
    ip_deny_list: list[str] | None
    is_wildcard: bool
    max_request_body_mb: int | None
    origin_scheme: DomainOriginScheme
    port: int | None
    proxy_protocol: DomainProxyProtocolType0 | None
    request_header_overrides: DomainRequestHeaderOverridesType0 | None
    response_compression: bool
    response_header_overrides: DomainResponseHeaderOverridesType0 | None
    response_header_timeout_secs: int
    security_headers_mode: DomainSecurityHeadersMode
    status: str
    updated_at: datetime.datetime
    wildcard_cert_state: DomainWildcardCertStateType0 | None
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.domain_cors_config_type_0 import DomainCorsConfigType0
        from ..models.domain_request_header_overrides_type_0 import (
            DomainRequestHeaderOverridesType0,
        )
        from ..models.domain_response_header_overrides_type_0 import (
            DomainResponseHeaderOverridesType0,
        )

        acme_delegation_target: None | str
        acme_delegation_target = self.acme_delegation_target

        basic_auth_enabled = self.basic_auth_enabled

        basic_auth_user: None | str
        basic_auth_user = self.basic_auth_user

        cors_config: dict[str, Any] | None
        if isinstance(self.cors_config, DomainCorsConfigType0):
            cors_config = self.cors_config.to_dict()
        else:
            cors_config = self.cors_config

        created_at = self.created_at.isoformat()

        cube_id = self.cube_id

        domain = self.domain

        id = self.id

        ingress_status: None | str
        ingress_status = self.ingress_status

        ip_allow_list: list[str] | None
        if isinstance(self.ip_allow_list, list):
            ip_allow_list = self.ip_allow_list

        else:
            ip_allow_list = self.ip_allow_list

        ip_deny_list: list[str] | None
        if isinstance(self.ip_deny_list, list):
            ip_deny_list = self.ip_deny_list

        else:
            ip_deny_list = self.ip_deny_list

        is_wildcard = self.is_wildcard

        max_request_body_mb: int | None
        max_request_body_mb = self.max_request_body_mb

        origin_scheme = self.origin_scheme.value

        port: int | None
        port = self.port

        proxy_protocol: None | str
        if isinstance(self.proxy_protocol, DomainProxyProtocolType0):
            proxy_protocol = self.proxy_protocol.value
        else:
            proxy_protocol = self.proxy_protocol

        request_header_overrides: dict[str, Any] | None
        if isinstance(self.request_header_overrides, DomainRequestHeaderOverridesType0):
            request_header_overrides = self.request_header_overrides.to_dict()
        else:
            request_header_overrides = self.request_header_overrides

        response_compression = self.response_compression

        response_header_overrides: dict[str, Any] | None
        if isinstance(
            self.response_header_overrides, DomainResponseHeaderOverridesType0
        ):
            response_header_overrides = self.response_header_overrides.to_dict()
        else:
            response_header_overrides = self.response_header_overrides

        response_header_timeout_secs = self.response_header_timeout_secs

        security_headers_mode = self.security_headers_mode.value

        status = self.status

        updated_at = self.updated_at.isoformat()

        wildcard_cert_state: None | str
        if isinstance(self.wildcard_cert_state, DomainWildcardCertStateType0):
            wildcard_cert_state = self.wildcard_cert_state.value
        else:
            wildcard_cert_state = self.wildcard_cert_state

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "acmeDelegationTarget": acme_delegation_target,
                "basicAuthEnabled": basic_auth_enabled,
                "basicAuthUser": basic_auth_user,
                "corsConfig": cors_config,
                "createdAt": created_at,
                "cubeId": cube_id,
                "domain": domain,
                "id": id,
                "ingressStatus": ingress_status,
                "ipAllowList": ip_allow_list,
                "ipDenyList": ip_deny_list,
                "isWildcard": is_wildcard,
                "maxRequestBodyMb": max_request_body_mb,
                "originScheme": origin_scheme,
                "port": port,
                "proxyProtocol": proxy_protocol,
                "requestHeaderOverrides": request_header_overrides,
                "responseCompression": response_compression,
                "responseHeaderOverrides": response_header_overrides,
                "responseHeaderTimeoutSecs": response_header_timeout_secs,
                "securityHeadersMode": security_headers_mode,
                "status": status,
                "updatedAt": updated_at,
                "wildcardCertState": wildcard_cert_state,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.domain_cors_config_type_0 import DomainCorsConfigType0
        from ..models.domain_request_header_overrides_type_0 import (
            DomainRequestHeaderOverridesType0,
        )
        from ..models.domain_response_header_overrides_type_0 import (
            DomainResponseHeaderOverridesType0,
        )

        d = dict(src_dict)

        def _parse_acme_delegation_target(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        acme_delegation_target = _parse_acme_delegation_target(
            d.pop("acmeDelegationTarget")
        )

        basic_auth_enabled = d.pop("basicAuthEnabled")

        def _parse_basic_auth_user(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        basic_auth_user = _parse_basic_auth_user(d.pop("basicAuthUser"))

        def _parse_cors_config(data: object) -> DomainCorsConfigType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                cors_config_type_0 = DomainCorsConfigType0.from_dict(data)

                return cors_config_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DomainCorsConfigType0 | None, data)

        cors_config = _parse_cors_config(d.pop("corsConfig"))

        created_at = isoparse(d.pop("createdAt"))

        cube_id = d.pop("cubeId")

        domain = d.pop("domain")

        id = d.pop("id")

        def _parse_ingress_status(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        ingress_status = _parse_ingress_status(d.pop("ingressStatus"))

        def _parse_ip_allow_list(data: object) -> list[str] | None:
            if data is None:
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                ip_allow_list_type_0 = cast(list[str], data)

                return ip_allow_list_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None, data)

        ip_allow_list = _parse_ip_allow_list(d.pop("ipAllowList"))

        def _parse_ip_deny_list(data: object) -> list[str] | None:
            if data is None:
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                ip_deny_list_type_0 = cast(list[str], data)

                return ip_deny_list_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None, data)

        ip_deny_list = _parse_ip_deny_list(d.pop("ipDenyList"))

        is_wildcard = d.pop("isWildcard")

        def _parse_max_request_body_mb(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        max_request_body_mb = _parse_max_request_body_mb(d.pop("maxRequestBodyMb"))

        origin_scheme = DomainOriginScheme(d.pop("originScheme"))

        def _parse_port(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        port = _parse_port(d.pop("port"))

        def _parse_proxy_protocol(data: object) -> DomainProxyProtocolType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                proxy_protocol_type_0 = DomainProxyProtocolType0(data)

                return proxy_protocol_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DomainProxyProtocolType0 | None, data)

        proxy_protocol = _parse_proxy_protocol(d.pop("proxyProtocol"))

        def _parse_request_header_overrides(
            data: object,
        ) -> DomainRequestHeaderOverridesType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                request_header_overrides_type_0 = (
                    DomainRequestHeaderOverridesType0.from_dict(data)
                )

                return request_header_overrides_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DomainRequestHeaderOverridesType0 | None, data)

        request_header_overrides = _parse_request_header_overrides(
            d.pop("requestHeaderOverrides")
        )

        response_compression = d.pop("responseCompression")

        def _parse_response_header_overrides(
            data: object,
        ) -> DomainResponseHeaderOverridesType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                response_header_overrides_type_0 = (
                    DomainResponseHeaderOverridesType0.from_dict(data)
                )

                return response_header_overrides_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DomainResponseHeaderOverridesType0 | None, data)

        response_header_overrides = _parse_response_header_overrides(
            d.pop("responseHeaderOverrides")
        )

        response_header_timeout_secs = d.pop("responseHeaderTimeoutSecs")

        security_headers_mode = DomainSecurityHeadersMode(d.pop("securityHeadersMode"))

        status = d.pop("status")

        updated_at = isoparse(d.pop("updatedAt"))

        def _parse_wildcard_cert_state(
            data: object,
        ) -> DomainWildcardCertStateType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                wildcard_cert_state_type_0 = DomainWildcardCertStateType0(data)

                return wildcard_cert_state_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(DomainWildcardCertStateType0 | None, data)

        wildcard_cert_state = _parse_wildcard_cert_state(d.pop("wildcardCertState"))

        domain = cls(
            acme_delegation_target=acme_delegation_target,
            basic_auth_enabled=basic_auth_enabled,
            basic_auth_user=basic_auth_user,
            cors_config=cors_config,
            created_at=created_at,
            cube_id=cube_id,
            domain=domain,
            id=id,
            ingress_status=ingress_status,
            ip_allow_list=ip_allow_list,
            ip_deny_list=ip_deny_list,
            is_wildcard=is_wildcard,
            max_request_body_mb=max_request_body_mb,
            origin_scheme=origin_scheme,
            port=port,
            proxy_protocol=proxy_protocol,
            request_header_overrides=request_header_overrides,
            response_compression=response_compression,
            response_header_overrides=response_header_overrides,
            response_header_timeout_secs=response_header_timeout_secs,
            security_headers_mode=security_headers_mode,
            status=status,
            updated_at=updated_at,
            wildcard_cert_state=wildcard_cert_state,
        )

        domain.additional_properties = d
        return domain

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
