from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.get_spaces_space_id_apps_app_domains_domain_id_records_response_200_tls_state import (
    GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200TlsState,
)

T = TypeVar("T", bound="GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Tls")


@_attrs_define
class GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Tls:
    """
    Attributes:
        expires_at (datetime.datetime | None):
        renewal_at (datetime.datetime | None):
        state (GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200TlsState):
    """

    expires_at: datetime.datetime | None
    renewal_at: datetime.datetime | None
    state: GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200TlsState
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        expires_at: None | str
        if isinstance(self.expires_at, datetime.datetime):
            expires_at = self.expires_at.isoformat()
        else:
            expires_at = self.expires_at

        renewal_at: None | str
        if isinstance(self.renewal_at, datetime.datetime):
            renewal_at = self.renewal_at.isoformat()
        else:
            renewal_at = self.renewal_at

        state = self.state.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "expiresAt": expires_at,
                "renewalAt": renewal_at,
                "state": state,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)

        def _parse_expires_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                expires_at_type_0 = isoparse(data)

                return expires_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        expires_at = _parse_expires_at(d.pop("expiresAt"))

        def _parse_renewal_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                renewal_at_type_0 = isoparse(data)

                return renewal_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        renewal_at = _parse_renewal_at(d.pop("renewalAt"))

        state = GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200TlsState(
            d.pop("state")
        )

        get_spaces_space_id_apps_app_domains_domain_id_records_response_200_tls = cls(
            expires_at=expires_at,
            renewal_at=renewal_at,
            state=state,
        )

        get_spaces_space_id_apps_app_domains_domain_id_records_response_200_tls.additional_properties = d
        return get_spaces_space_id_apps_app_domains_domain_id_records_response_200_tls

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
