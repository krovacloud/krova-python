from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.dns_record_status_state import DnsRecordStatusState
from ..models.dns_record_status_type import DnsRecordStatusType
from ..types import UNSET, Unset

T = TypeVar("T", bound="DnsRecordStatus")


@_attrs_define
class DnsRecordStatus:
    """
    Example:
        {'detail': 'Found — this name points at Krova.', 'host': 'app.example.com', 'id': 'routing', 'mustBeGrey':
            False, 'note': None, 'proxyOk': True, 'purpose': 'routing', 'state': 'found', 'type': 'CNAME', 'value':
            'dns.krova.cloud'}

    Attributes:
        detail (str):
        host (str):
        id (str):
        purpose (str):
        state (DnsRecordStatusState):
        type_ (DnsRecordStatusType):
        value (str):
        must_be_grey (bool | Unset):
        note (None | str | Unset):
        observed (list[str] | None | Unset):
        proxy_ok (bool | Unset):
    """

    detail: str
    host: str
    id: str
    purpose: str
    state: DnsRecordStatusState
    type_: DnsRecordStatusType
    value: str
    must_be_grey: bool | Unset = UNSET
    note: None | str | Unset = UNSET
    observed: list[str] | None | Unset = UNSET
    proxy_ok: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        detail = self.detail

        host = self.host

        id = self.id

        purpose = self.purpose

        state = self.state.value

        type_ = self.type_.value

        value = self.value

        must_be_grey = self.must_be_grey

        note: None | str | Unset
        if isinstance(self.note, Unset):
            note = UNSET
        else:
            note = self.note

        observed: list[str] | None | Unset
        if isinstance(self.observed, Unset):
            observed = UNSET
        elif isinstance(self.observed, list):
            observed = self.observed

        else:
            observed = self.observed

        proxy_ok = self.proxy_ok

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "detail": detail,
                "host": host,
                "id": id,
                "purpose": purpose,
                "state": state,
                "type": type_,
                "value": value,
            }
        )
        if must_be_grey is not UNSET:
            field_dict["mustBeGrey"] = must_be_grey
        if note is not UNSET:
            field_dict["note"] = note
        if observed is not UNSET:
            field_dict["observed"] = observed
        if proxy_ok is not UNSET:
            field_dict["proxyOk"] = proxy_ok

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        detail = d.pop("detail")

        host = d.pop("host")

        id = d.pop("id")

        purpose = d.pop("purpose")

        state = DnsRecordStatusState(d.pop("state"))

        type_ = DnsRecordStatusType(d.pop("type"))

        value = d.pop("value")

        must_be_grey = d.pop("mustBeGrey", UNSET)

        def _parse_note(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        note = _parse_note(d.pop("note", UNSET))

        def _parse_observed(data: object) -> list[str] | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, list):
                    raise TypeError()
                observed_type_0 = cast(list[str], data)

                return observed_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(list[str] | None | Unset, data)

        observed = _parse_observed(d.pop("observed", UNSET))

        proxy_ok = d.pop("proxyOk", UNSET)

        dns_record_status = cls(
            detail=detail,
            host=host,
            id=id,
            purpose=purpose,
            state=state,
            type_=type_,
            value=value,
            must_be_grey=must_be_grey,
            note=note,
            observed=observed,
            proxy_ok=proxy_ok,
        )

        dns_record_status.additional_properties = d
        return dns_record_status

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
