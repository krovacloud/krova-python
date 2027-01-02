from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.backup_share_status import BackupShareStatus

T = TypeVar("T", bound="BackupShare")


@_attrs_define
class BackupShare:
    """
    Example:
        {'backupId': 'bk5n8d2xw0q7ja1ctm3yrhze', 'backupName': 'my-cube backup', 'copyBackupId': None,
            'counterpartySpaceName': 'Staging', 'createdAt': '2026-01-01T00:00:00Z', 'destinationSpaceId':
            'dq7m2x5ja9wc1ke4rtz8nhbp', 'expiresAt': '2026-01-03T00:00:00Z', 'id': 'sh3q9v6mf1xk4ze8ntd2wyab',
            'sourceSpaceId': 'ck9w3p0n5h2rj8t4yq6dbxe7', 'status': 'pending'}

    Attributes:
        backup_id (str): The SOURCE backup being shared.
        backup_name (str):
        copy_backup_id (None | str): The destination space's own copy, once the share is accepted.
        counterparty_space_name (str): The other space in this share: the destination on an outgoing share, the source
            on an incoming one.
        created_at (datetime.datetime):
        destination_space_id (str):
        expires_at (datetime.datetime):
        id (str):
        source_space_id (str):
        status (BackupShareStatus):
    """

    backup_id: str
    backup_name: str
    copy_backup_id: None | str
    counterparty_space_name: str
    created_at: datetime.datetime
    destination_space_id: str
    expires_at: datetime.datetime
    id: str
    source_space_id: str
    status: BackupShareStatus
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        backup_id = self.backup_id

        backup_name = self.backup_name

        copy_backup_id: None | str
        copy_backup_id = self.copy_backup_id

        counterparty_space_name = self.counterparty_space_name

        created_at = self.created_at.isoformat()

        destination_space_id = self.destination_space_id

        expires_at = self.expires_at.isoformat()

        id = self.id

        source_space_id = self.source_space_id

        status = self.status.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "backupId": backup_id,
                "backupName": backup_name,
                "copyBackupId": copy_backup_id,
                "counterpartySpaceName": counterparty_space_name,
                "createdAt": created_at,
                "destinationSpaceId": destination_space_id,
                "expiresAt": expires_at,
                "id": id,
                "sourceSpaceId": source_space_id,
                "status": status,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        backup_id = d.pop("backupId")

        backup_name = d.pop("backupName")

        def _parse_copy_backup_id(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        copy_backup_id = _parse_copy_backup_id(d.pop("copyBackupId"))

        counterparty_space_name = d.pop("counterpartySpaceName")

        created_at = isoparse(d.pop("createdAt"))

        destination_space_id = d.pop("destinationSpaceId")

        expires_at = isoparse(d.pop("expiresAt"))

        id = d.pop("id")

        source_space_id = d.pop("sourceSpaceId")

        status = BackupShareStatus(d.pop("status"))

        backup_share = cls(
            backup_id=backup_id,
            backup_name=backup_name,
            copy_backup_id=copy_backup_id,
            counterparty_space_name=counterparty_space_name,
            created_at=created_at,
            destination_space_id=destination_space_id,
            expires_at=expires_at,
            id=id,
            source_space_id=source_space_id,
            status=status,
        )

        backup_share.additional_properties = d
        return backup_share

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
