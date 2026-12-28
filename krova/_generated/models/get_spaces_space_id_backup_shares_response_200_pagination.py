from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.pagination import Pagination


T = TypeVar("T", bound="GetSpacesSpaceIdBackupSharesResponse200Pagination")


@_attrs_define
class GetSpacesSpaceIdBackupSharesResponse200Pagination:
    """
    Attributes:
        incoming (Pagination):  Example: {'page': 1, 'limit': 10, 'total': 1, 'totalPages': 1}.
        outgoing (Pagination):  Example: {'page': 1, 'limit': 10, 'total': 1, 'totalPages': 1}.
    """

    incoming: Pagination
    outgoing: Pagination
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        incoming = self.incoming.to_dict()

        outgoing = self.outgoing.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "incoming": incoming,
                "outgoing": outgoing,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.pagination import Pagination

        d = dict(src_dict)
        incoming = Pagination.from_dict(d.pop("incoming"))

        outgoing = Pagination.from_dict(d.pop("outgoing"))

        get_spaces_space_id_backup_shares_response_200_pagination = cls(
            incoming=incoming,
            outgoing=outgoing,
        )

        get_spaces_space_id_backup_shares_response_200_pagination.additional_properties = d
        return get_spaces_space_id_backup_shares_response_200_pagination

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
