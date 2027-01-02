from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.get_spaces_space_id_apps_app_domains_domain_id_records_response_200_kind import (
    GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Kind,
)

if TYPE_CHECKING:
    from ..models.dns_record_status import DnsRecordStatus
    from ..models.get_spaces_space_id_apps_app_domains_domain_id_records_response_200_summary import (
        GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Summary,
    )
    from ..models.get_spaces_space_id_apps_app_domains_domain_id_records_response_200_tls import (
        GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Tls,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200")


@_attrs_define
class GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200:
    """
    Example:
        {'domainId': 'dom_1', 'hostname': 'app.example.com', 'kind': 'custom', 'lastCheckedAt': None, 'records':
            [{'detail': 'Not published yet.', 'host': 'app.example.com', 'id': 'routing', 'mustBeGrey': False, 'note': None,
            'observed': None, 'proxyOk': True, 'purpose': 'routing', 'state': 'missing', 'type': 'CNAME', 'value': 'atlas-
            web.k3f9.a04.2sc.dev'}], 'summary': {'complete': False, 'found': 0, 'total': 1}, 'tls': {'expiresAt': None,
            'renewalAt': None, 'state': 'pending'}, 'verificationError': None, 'verified': False}

    Attributes:
        domain_id (str):
        hostname (str):  Example: app.example.com.
        kind (GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Kind):
        last_checked_at (datetime.datetime | None):
        records (list[DnsRecordStatus]):
        summary (GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Summary):
        tls (GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Tls):
        verification_error (None | str):
        verified (bool):
    """

    domain_id: str
    hostname: str
    kind: GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Kind
    last_checked_at: datetime.datetime | None
    records: list[DnsRecordStatus]
    summary: GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Summary
    tls: GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Tls
    verification_error: None | str
    verified: bool
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        domain_id = self.domain_id

        hostname = self.hostname

        kind = self.kind.value

        last_checked_at: None | str
        if isinstance(self.last_checked_at, datetime.datetime):
            last_checked_at = self.last_checked_at.isoformat()
        else:
            last_checked_at = self.last_checked_at

        records = []
        for records_item_data in self.records:
            records_item = records_item_data.to_dict()
            records.append(records_item)

        summary = self.summary.to_dict()

        tls = self.tls.to_dict()

        verification_error: None | str
        verification_error = self.verification_error

        verified = self.verified

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "domainId": domain_id,
                "hostname": hostname,
                "kind": kind,
                "lastCheckedAt": last_checked_at,
                "records": records,
                "summary": summary,
                "tls": tls,
                "verificationError": verification_error,
                "verified": verified,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.dns_record_status import DnsRecordStatus
        from ..models.get_spaces_space_id_apps_app_domains_domain_id_records_response_200_summary import (
            GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Summary,
        )
        from ..models.get_spaces_space_id_apps_app_domains_domain_id_records_response_200_tls import (
            GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Tls,
        )

        d = dict(src_dict)
        domain_id = d.pop("domainId")

        hostname = d.pop("hostname")

        kind = GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Kind(
            d.pop("kind")
        )

        def _parse_last_checked_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                last_checked_at_type_0 = isoparse(data)

                return last_checked_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        last_checked_at = _parse_last_checked_at(d.pop("lastCheckedAt"))

        records = []
        _records = d.pop("records")
        for records_item_data in _records:
            records_item = DnsRecordStatus.from_dict(records_item_data)

            records.append(records_item)

        summary = (
            GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Summary.from_dict(
                d.pop("summary")
            )
        )

        tls = GetSpacesSpaceIdAppsAppDomainsDomainIdRecordsResponse200Tls.from_dict(
            d.pop("tls")
        )

        def _parse_verification_error(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        verification_error = _parse_verification_error(d.pop("verificationError"))

        verified = d.pop("verified")

        get_spaces_space_id_apps_app_domains_domain_id_records_response_200 = cls(
            domain_id=domain_id,
            hostname=hostname,
            kind=kind,
            last_checked_at=last_checked_at,
            records=records,
            summary=summary,
            tls=tls,
            verification_error=verification_error,
            verified=verified,
        )

        get_spaces_space_id_apps_app_domains_domain_id_records_response_200.additional_properties = d
        return get_spaces_space_id_apps_app_domains_domain_id_records_response_200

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
