from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.backup import Backup


T = TypeVar("T", bound="GetSpacesSpaceIdBackupsBackupIdResponse200")


@_attrs_define
class GetSpacesSpaceIdBackupsBackupIdResponse200:
    """
    Attributes:
        backup (Backup):  Example: {'id': 'bk5n8d2xw0q7ja1ctm3yrhze', 'name': 'my-cube backup', 'status': 'complete',
            'originalCubeId': 'tz4a98xxat96iws9zmbrgj3a', 'originalCubeName': 'my-cube', 'sizeBytes': 1073741824,
            'diskSizeGb': 5, 'config': {'vcpus': 1, 'ramMb': 1024, 'diskLimitGb': 5, 'imageId': 'ubuntu-24.04', 'regionId':
            'ps7d2qk0m4wx9bn1ahe8tyfc', 'regionName': 'United States', 'domains': [{'domain': 'app.example.com', 'port':
            8080}], 'tcpPorts': [{'cubePort': 5432, 'label': 'db'}]}, 'sharedFromBackupId': None, 'redeployedCubeId': None,
            'completedAt': '2026-01-01T00:00:00Z', 'createdAt': '2026-01-01T00:00:00Z'}.
    """

    backup: Backup
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        backup = self.backup.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "backup": backup,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.backup import Backup

        d = dict(src_dict)
        backup = Backup.from_dict(d.pop("backup"))

        get_spaces_space_id_backups_backup_id_response_200 = cls(
            backup=backup,
        )

        get_spaces_space_id_backups_backup_id_response_200.additional_properties = d
        return get_spaces_space_id_backups_backup_id_response_200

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
