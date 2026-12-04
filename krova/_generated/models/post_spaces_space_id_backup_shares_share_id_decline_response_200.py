from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.backup_share import BackupShare


T = TypeVar("T", bound="PostSpacesSpaceIdBackupSharesShareIdDeclineResponse200")


@_attrs_define
class PostSpacesSpaceIdBackupSharesShareIdDeclineResponse200:
    """
    Attributes:
        share (BackupShare):  Example: {'id': 'sh3q9v6mf1xk4ze8ntd2wyab', 'status': 'pending', 'backupId':
            'bk5n8d2xw0q7ja1ctm3yrhze', 'backupName': 'my-cube backup', 'sourceSpaceId': 'ck9w3p0n5h2rj8t4yq6dbxe7',
            'destinationSpaceId': 'dq7m2x5ja9wc1ke4rtz8nhbp', 'counterpartySpaceName': 'Staging', 'copyBackupId': None,
            'expiresAt': '2026-01-03T00:00:00Z', 'createdAt': '2026-01-01T00:00:00Z'}.
    """

    share: BackupShare
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        share = self.share.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "share": share,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.backup_share import BackupShare

        d = dict(src_dict)
        share = BackupShare.from_dict(d.pop("share"))

        post_spaces_space_id_backup_shares_share_id_decline_response_200 = cls(
            share=share,
        )

        post_spaces_space_id_backup_shares_share_id_decline_response_200.additional_properties = d
        return post_spaces_space_id_backup_shares_share_id_decline_response_200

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
