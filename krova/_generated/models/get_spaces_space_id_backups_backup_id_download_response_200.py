from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

T = TypeVar("T", bound="GetSpacesSpaceIdBackupsBackupIdDownloadResponse200")


@_attrs_define
class GetSpacesSpaceIdBackupsBackupIdDownloadResponse200:
    """
    Example:
        {'url': 'https://storage.example.net/production/backups/bk5n8d2xw0q7ja1ctm3yrhze.cube?X-Amz-Expires=900',
            'filename': 'my-cube-20260101-000000.cube', 'sizeBytes': 1073741824, 'expiresAt': '2026-01-01T00:15:00Z'}

    Attributes:
        url (str | Unset):
        filename (str | Unset):
        size_bytes (int | None | Unset):
        expires_at (datetime.datetime | Unset):
    """

    url: str | Unset = UNSET
    filename: str | Unset = UNSET
    size_bytes: int | None | Unset = UNSET
    expires_at: datetime.datetime | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        url = self.url

        filename = self.filename

        size_bytes: int | None | Unset
        if isinstance(self.size_bytes, Unset):
            size_bytes = UNSET
        else:
            size_bytes = self.size_bytes

        expires_at: str | Unset = UNSET
        if not isinstance(self.expires_at, Unset):
            expires_at = self.expires_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if url is not UNSET:
            field_dict["url"] = url
        if filename is not UNSET:
            field_dict["filename"] = filename
        if size_bytes is not UNSET:
            field_dict["sizeBytes"] = size_bytes
        if expires_at is not UNSET:
            field_dict["expiresAt"] = expires_at

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        url = d.pop("url", UNSET)

        filename = d.pop("filename", UNSET)

        def _parse_size_bytes(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        size_bytes = _parse_size_bytes(d.pop("sizeBytes", UNSET))

        _expires_at = d.pop("expiresAt", UNSET)
        expires_at: datetime.datetime | Unset
        if isinstance(_expires_at, Unset):
            expires_at = UNSET
        else:
            expires_at = isoparse(_expires_at)

        get_spaces_space_id_backups_backup_id_download_response_200 = cls(
            url=url,
            filename=filename,
            size_bytes=size_bytes,
            expires_at=expires_at,
        )

        get_spaces_space_id_backups_backup_id_download_response_200.additional_properties = d
        return get_spaces_space_id_backups_backup_id_download_response_200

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
