from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.put_spaces_space_id_apps_app_env_response_200_applied import (
        PutSpacesSpaceIdAppsAppEnvResponse200Applied,
    )
    from ..models.put_spaces_space_id_apps_app_env_response_200_keys_item import (
        PutSpacesSpaceIdAppsAppEnvResponse200KeysItem,
    )


T = TypeVar("T", bound="PutSpacesSpaceIdAppsAppEnvResponse200")


@_attrs_define
class PutSpacesSpaceIdAppsAppEnvResponse200:
    """
    Attributes:
        app_id (str):
        applied (PutSpacesSpaceIdAppsAppEnvResponse200Applied):
        keys (list[PutSpacesSpaceIdAppsAppEnvResponse200KeysItem]):
        redeploy_required (bool):  Example: True.
    """

    app_id: str
    applied: PutSpacesSpaceIdAppsAppEnvResponse200Applied
    keys: list[PutSpacesSpaceIdAppsAppEnvResponse200KeysItem]
    redeploy_required: bool
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        app_id = self.app_id

        applied = self.applied.to_dict()

        keys = []
        for keys_item_data in self.keys:
            keys_item = keys_item_data.to_dict()
            keys.append(keys_item)

        redeploy_required = self.redeploy_required

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "appId": app_id,
                "applied": applied,
                "keys": keys,
                "redeployRequired": redeploy_required,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.put_spaces_space_id_apps_app_env_response_200_applied import (
            PutSpacesSpaceIdAppsAppEnvResponse200Applied,
        )
        from ..models.put_spaces_space_id_apps_app_env_response_200_keys_item import (
            PutSpacesSpaceIdAppsAppEnvResponse200KeysItem,
        )

        d = dict(src_dict)
        app_id = d.pop("appId")

        applied = PutSpacesSpaceIdAppsAppEnvResponse200Applied.from_dict(
            d.pop("applied")
        )

        keys = []
        _keys = d.pop("keys")
        for keys_item_data in _keys:
            keys_item = PutSpacesSpaceIdAppsAppEnvResponse200KeysItem.from_dict(
                keys_item_data
            )

            keys.append(keys_item)

        redeploy_required = d.pop("redeployRequired")

        put_spaces_space_id_apps_app_env_response_200 = cls(
            app_id=app_id,
            applied=applied,
            keys=keys,
            redeploy_required=redeploy_required,
        )

        put_spaces_space_id_apps_app_env_response_200.additional_properties = d
        return put_spaces_space_id_apps_app_env_response_200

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
