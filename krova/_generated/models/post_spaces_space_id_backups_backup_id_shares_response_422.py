from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.post_spaces_space_id_backups_backup_id_shares_response_422_code import (
    PostSpacesSpaceIdBackupsBackupIdSharesResponse422Code,
)

T = TypeVar("T", bound="PostSpacesSpaceIdBackupsBackupIdSharesResponse422")


@_attrs_define
class PostSpacesSpaceIdBackupsBackupIdSharesResponse422:
    """
    Attributes:
        error (str):  Example: Idempotency-Key was already used for a different request.
        code (PostSpacesSpaceIdBackupsBackupIdSharesResponse422Code):
    """

    error: str
    code: PostSpacesSpaceIdBackupsBackupIdSharesResponse422Code
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        error = self.error

        code = self.code.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "error": error,
                "code": code,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        error = d.pop("error")

        code = PostSpacesSpaceIdBackupsBackupIdSharesResponse422Code(d.pop("code"))

        post_spaces_space_id_backups_backup_id_shares_response_422 = cls(
            error=error,
            code=code,
        )

        post_spaces_space_id_backups_backup_id_shares_response_422.additional_properties = d
        return post_spaces_space_id_backups_backup_id_shares_response_422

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
