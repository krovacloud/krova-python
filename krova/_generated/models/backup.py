from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.backup_status import BackupStatus

if TYPE_CHECKING:
    from ..models.backup_config import BackupConfig


T = TypeVar("T", bound="Backup")


@_attrs_define
class Backup:
    """
    Example:
        {'completedAt': '2026-01-01T00:00:00Z', 'config': {'diskLimitGb': 5, 'domains': [{'domain': 'app.example.com',
            'port': 8080}], 'imageId': 'ubuntu-24.04', 'ramMb': 1024, 'regionId': 'ps7d2qk0m4wx9bn1ahe8tyfc', 'regionName':
            'United States', 'tcpPorts': [{'cubePort': 5432, 'label': 'db'}], 'vcpus': 1}, 'createdAt':
            '2026-01-01T00:00:00Z', 'diskSizeGb': 5, 'id': 'bk5n8d2xw0q7ja1ctm3yrhze', 'name': 'my-cube backup',
            'originalCubeId': 'tz4a98xxat96iws9zmbrgj3a', 'originalCubeName': 'my-cube', 'redeployedCubeId': None,
            'sharedFromBackupId': None, 'sizeBytes': 1073741824, 'status': 'complete'}

    Attributes:
        completed_at (datetime.datetime | None):
        config (BackupConfig): The Cube configuration captured with the backup, used by redeploy. A shared copy carries
            no domains.
        created_at (datetime.datetime):
        disk_size_gb (int):
        id (str):
        name (str):
        original_cube_id (str):
        original_cube_name (str):
        redeployed_cube_id (None | str):
        shared_from_backup_id (None | str): Set on a shared copy: the backup it was shared from, which may since have
            been deleted. Null for a backup this space made itself.
        size_bytes (int | None):
        status (BackupStatus):
    """

    completed_at: datetime.datetime | None
    config: BackupConfig
    created_at: datetime.datetime
    disk_size_gb: int
    id: str
    name: str
    original_cube_id: str
    original_cube_name: str
    redeployed_cube_id: None | str
    shared_from_backup_id: None | str
    size_bytes: int | None
    status: BackupStatus
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        completed_at: None | str
        if isinstance(self.completed_at, datetime.datetime):
            completed_at = self.completed_at.isoformat()
        else:
            completed_at = self.completed_at

        config = self.config.to_dict()

        created_at = self.created_at.isoformat()

        disk_size_gb = self.disk_size_gb

        id = self.id

        name = self.name

        original_cube_id = self.original_cube_id

        original_cube_name = self.original_cube_name

        redeployed_cube_id: None | str
        redeployed_cube_id = self.redeployed_cube_id

        shared_from_backup_id: None | str
        shared_from_backup_id = self.shared_from_backup_id

        size_bytes: int | None
        size_bytes = self.size_bytes

        status = self.status.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "completedAt": completed_at,
                "config": config,
                "createdAt": created_at,
                "diskSizeGb": disk_size_gb,
                "id": id,
                "name": name,
                "originalCubeId": original_cube_id,
                "originalCubeName": original_cube_name,
                "redeployedCubeId": redeployed_cube_id,
                "sharedFromBackupId": shared_from_backup_id,
                "sizeBytes": size_bytes,
                "status": status,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.backup_config import BackupConfig

        d = dict(src_dict)

        def _parse_completed_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                completed_at_type_0 = isoparse(data)

                return completed_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        completed_at = _parse_completed_at(d.pop("completedAt"))

        config = BackupConfig.from_dict(d.pop("config"))

        created_at = isoparse(d.pop("createdAt"))

        disk_size_gb = d.pop("diskSizeGb")

        id = d.pop("id")

        name = d.pop("name")

        original_cube_id = d.pop("originalCubeId")

        original_cube_name = d.pop("originalCubeName")

        def _parse_redeployed_cube_id(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        redeployed_cube_id = _parse_redeployed_cube_id(d.pop("redeployedCubeId"))

        def _parse_shared_from_backup_id(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        shared_from_backup_id = _parse_shared_from_backup_id(
            d.pop("sharedFromBackupId")
        )

        def _parse_size_bytes(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        size_bytes = _parse_size_bytes(d.pop("sizeBytes"))

        status = BackupStatus(d.pop("status"))

        backup = cls(
            completed_at=completed_at,
            config=config,
            created_at=created_at,
            disk_size_gb=disk_size_gb,
            id=id,
            name=name,
            original_cube_id=original_cube_id,
            original_cube_name=original_cube_name,
            redeployed_cube_id=redeployed_cube_id,
            shared_from_backup_id=shared_from_backup_id,
            size_bytes=size_bytes,
            status=status,
        )

        backup.additional_properties = d
        return backup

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
