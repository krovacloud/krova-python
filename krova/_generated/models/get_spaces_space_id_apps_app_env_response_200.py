from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.get_spaces_space_id_apps_app_env_response_200_keys_item import (
        GetSpacesSpaceIdAppsAppEnvResponse200KeysItem,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdAppsAppEnvResponse200")


@_attrs_define
class GetSpacesSpaceIdAppsAppEnvResponse200:
    """
    Attributes:
        app_id (str):
        keys (list[GetSpacesSpaceIdAppsAppEnvResponse200KeysItem]):
        redeploy_required (bool):  Example: True.
        revision (int):  Example: 3.
    """

    app_id: str
    keys: list[GetSpacesSpaceIdAppsAppEnvResponse200KeysItem]
    redeploy_required: bool
    revision: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        app_id = self.app_id

        keys = []
        for keys_item_data in self.keys:
            keys_item = keys_item_data.to_dict()
            keys.append(keys_item)

        redeploy_required = self.redeploy_required

        revision = self.revision

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "appId": app_id,
                "keys": keys,
                "redeployRequired": redeploy_required,
                "revision": revision,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_apps_app_env_response_200_keys_item import (
            GetSpacesSpaceIdAppsAppEnvResponse200KeysItem,
        )

        d = dict(src_dict)
        app_id = d.pop("appId")

        keys = []
        _keys = d.pop("keys")
        for keys_item_data in _keys:
            keys_item = GetSpacesSpaceIdAppsAppEnvResponse200KeysItem.from_dict(
                keys_item_data
            )

            keys.append(keys_item)

        redeploy_required = d.pop("redeployRequired")

        revision = d.pop("revision")

        get_spaces_space_id_apps_app_env_response_200 = cls(
            app_id=app_id,
            keys=keys,
            redeploy_required=redeploy_required,
            revision=revision,
        )

        get_spaces_space_id_apps_app_env_response_200.additional_properties = d
        return get_spaces_space_id_apps_app_env_response_200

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
