from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.backup import Backup
    from ..models.backup_share import BackupShare


T = TypeVar("T", bound="PostSpacesSpaceIdBackupSharesShareIdAcceptResponse200")


@_attrs_define
class PostSpacesSpaceIdBackupSharesShareIdAcceptResponse200:
    """
    Attributes:
        backup (Backup):  Example: {'completedAt': '2026-01-01T00:00:00Z', 'config': {'diskLimitGb': 5, 'domains':
            [{'domain': 'app.example.com', 'port': 8080}], 'imageId': 'ubuntu-24.04', 'ramMb': 1024, 'regionId':
            'ps7d2qk0m4wx9bn1ahe8tyfc', 'regionName': 'United States', 'tcpPorts': [{'cubePort': 5432, 'label': 'db'}],
            'vcpus': 1}, 'createdAt': '2026-01-01T00:00:00Z', 'diskSizeGb': 5, 'id': 'bk5n8d2xw0q7ja1ctm3yrhze', 'name':
            'my-cube backup', 'originalCubeId': 'tz4a98xxat96iws9zmbrgj3a', 'originalCubeName': 'my-cube',
            'redeployedCubeId': None, 'sharedFromBackupId': None, 'sizeBytes': 1073741824, 'status': 'complete'}.
        share (BackupShare):  Example: {'backupId': 'bk5n8d2xw0q7ja1ctm3yrhze', 'backupName': 'my-cube backup',
            'copyBackupId': None, 'counterpartySpaceName': 'Staging', 'createdAt': '2026-01-01T00:00:00Z',
            'destinationSpaceId': 'dq7m2x5ja9wc1ke4rtz8nhbp', 'expiresAt': '2026-01-03T00:00:00Z', 'id':
            'sh3q9v6mf1xk4ze8ntd2wyab', 'sourceSpaceId': 'ck9w3p0n5h2rj8t4yq6dbxe7', 'status': 'pending'}.
    """

    backup: Backup
    share: BackupShare
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        backup = self.backup.to_dict()

        share = self.share.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "backup": backup,
                "share": share,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.backup import Backup
        from ..models.backup_share import BackupShare

        d = dict(src_dict)
        backup = Backup.from_dict(d.pop("backup"))

        share = BackupShare.from_dict(d.pop("share"))

        post_spaces_space_id_backup_shares_share_id_accept_response_200 = cls(
            backup=backup,
            share=share,
        )

        post_spaces_space_id_backup_shares_share_id_accept_response_200.additional_properties = d
        return post_spaces_space_id_backup_shares_share_id_accept_response_200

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
