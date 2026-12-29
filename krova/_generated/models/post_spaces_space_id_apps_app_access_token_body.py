from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.post_spaces_space_id_apps_app_access_token_body_ops_item import (
    PostSpacesSpaceIdAppsAppAccessTokenBodyOpsItem,
)
from ..models.post_spaces_space_id_apps_app_access_token_body_shell import (
    PostSpacesSpaceIdAppsAppAccessTokenBodyShell,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="PostSpacesSpaceIdAppsAppAccessTokenBody")


@_attrs_define
class PostSpacesSpaceIdAppsAppAccessTokenBody:
    """
    Attributes:
        ops (list[PostSpacesSpaceIdAppsAppAccessTokenBodyOpsItem]):  Example: ['files.read'].
        service (str | Unset):  Example: web.
        shell (PostSpacesSpaceIdAppsAppAccessTokenBodyShell | Unset):
        purpose (str | Unset):  Example: open a terminal.
    """

    ops: list[PostSpacesSpaceIdAppsAppAccessTokenBodyOpsItem]
    service: str | Unset = UNSET
    shell: PostSpacesSpaceIdAppsAppAccessTokenBodyShell | Unset = UNSET
    purpose: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        ops = []
        for ops_item_data in self.ops:
            ops_item = ops_item_data.value
            ops.append(ops_item)

        service = self.service

        shell: str | Unset = UNSET
        if not isinstance(self.shell, Unset):
            shell = self.shell.value

        purpose = self.purpose

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "ops": ops,
            }
        )
        if service is not UNSET:
            field_dict["service"] = service
        if shell is not UNSET:
            field_dict["shell"] = shell
        if purpose is not UNSET:
            field_dict["purpose"] = purpose

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        ops = []
        _ops = d.pop("ops")
        for ops_item_data in _ops:
            ops_item = PostSpacesSpaceIdAppsAppAccessTokenBodyOpsItem(ops_item_data)

            ops.append(ops_item)

        service = d.pop("service", UNSET)

        _shell = d.pop("shell", UNSET)
        shell: PostSpacesSpaceIdAppsAppAccessTokenBodyShell | Unset
        if isinstance(_shell, Unset):
            shell = UNSET
        else:
            shell = PostSpacesSpaceIdAppsAppAccessTokenBodyShell(_shell)

        purpose = d.pop("purpose", UNSET)

        post_spaces_space_id_apps_app_access_token_body = cls(
            ops=ops,
            service=service,
            shell=shell,
            purpose=purpose,
        )

        post_spaces_space_id_apps_app_access_token_body.additional_properties = d
        return post_spaces_space_id_apps_app_access_token_body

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
