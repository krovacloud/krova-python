from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.post_spaces_space_id_apps_app_backup_policies_policy_id_run_response_403_details import (
        PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403Details,
    )


T = TypeVar("T", bound="PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403")


@_attrs_define
class PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403:
    """
    Attributes:
        error (str):  Example: That app was not found..
        code (str):  Example: app_not_found.
        details (PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403Details | Unset):  Example: {'field':
            'name'}.
    """

    error: str
    code: str
    details: (
        PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403Details | Unset
    ) = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        error = self.error

        code = self.code

        details: dict[str, Any] | Unset = UNSET
        if not isinstance(self.details, Unset):
            details = self.details.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "error": error,
                "code": code,
            }
        )
        if details is not UNSET:
            field_dict["details"] = details

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.post_spaces_space_id_apps_app_backup_policies_policy_id_run_response_403_details import (
            PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403Details,
        )

        d = dict(src_dict)
        error = d.pop("error")

        code = d.pop("code")

        _details = d.pop("details", UNSET)
        details: (
            PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403Details | Unset
        )
        if isinstance(_details, Unset):
            details = UNSET
        else:
            details = PostSpacesSpaceIdAppsAppBackupPoliciesPolicyIdRunResponse403Details.from_dict(
                _details
            )

        post_spaces_space_id_apps_app_backup_policies_policy_id_run_response_403 = cls(
            error=error,
            code=code,
            details=details,
        )

        post_spaces_space_id_apps_app_backup_policies_policy_id_run_response_403.additional_properties = d
        return post_spaces_space_id_apps_app_backup_policies_policy_id_run_response_403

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
