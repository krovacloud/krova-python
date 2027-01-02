from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.get_spaces_space_id_apps_app_env_export_response_200_format import (
    GetSpacesSpaceIdAppsAppEnvExportResponse200Format,
)

if TYPE_CHECKING:
    from ..models.get_spaces_space_id_apps_app_env_export_response_200_keys_item import (
        GetSpacesSpaceIdAppsAppEnvExportResponse200KeysItem,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdAppsAppEnvExportResponse200")


@_attrs_define
class GetSpacesSpaceIdAppsAppEnvExportResponse200:
    r"""
    Example:
        {'appId': 'app_1', 'content': '# Krova Cloud environment variable template\n# scope=runtime secret=true
            updated=2026-12-29T10:00:00.000Z\nDATABASE_URL=\n', 'format': 'dotenv', 'keys': [{'key': 'DATABASE_URL',
            'scope': 'runtime', 'secret': True, 'updatedAt': '2026-12-29T10:00:00.000Z'}]}

    Attributes:
        app_id (str):
        content (str): Names-only template: empty values plus scope/secret/updated comments in dotenv format. Values are
            never included.
        format_ (GetSpacesSpaceIdAppsAppEnvExportResponse200Format):
        keys (list[GetSpacesSpaceIdAppsAppEnvExportResponse200KeysItem]):
    """

    app_id: str
    content: str
    format_: GetSpacesSpaceIdAppsAppEnvExportResponse200Format
    keys: list[GetSpacesSpaceIdAppsAppEnvExportResponse200KeysItem]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        app_id = self.app_id

        content = self.content

        format_ = self.format_.value

        keys = []
        for keys_item_data in self.keys:
            keys_item = keys_item_data.to_dict()
            keys.append(keys_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "appId": app_id,
                "content": content,
                "format": format_,
                "keys": keys,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_apps_app_env_export_response_200_keys_item import (
            GetSpacesSpaceIdAppsAppEnvExportResponse200KeysItem,
        )

        d = dict(src_dict)
        app_id = d.pop("appId")

        content = d.pop("content")

        format_ = GetSpacesSpaceIdAppsAppEnvExportResponse200Format(d.pop("format"))

        keys = []
        _keys = d.pop("keys")
        for keys_item_data in _keys:
            keys_item = GetSpacesSpaceIdAppsAppEnvExportResponse200KeysItem.from_dict(
                keys_item_data
            )

            keys.append(keys_item)

        get_spaces_space_id_apps_app_env_export_response_200 = cls(
            app_id=app_id,
            content=content,
            format_=format_,
            keys=keys,
        )

        get_spaces_space_id_apps_app_env_export_response_200.additional_properties = d
        return get_spaces_space_id_apps_app_env_export_response_200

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
