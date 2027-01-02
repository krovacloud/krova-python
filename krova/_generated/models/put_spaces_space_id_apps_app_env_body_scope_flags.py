from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.put_spaces_space_id_apps_app_env_body_scope_flags_additional_property import (
    PutSpacesSpaceIdAppsAppEnvBodyScopeFlagsAdditionalProperty,
)

T = TypeVar("T", bound="PutSpacesSpaceIdAppsAppEnvBodyScopeFlags")


@_attrs_define
class PutSpacesSpaceIdAppsAppEnvBodyScopeFlags:
    """Per-key scope edits without a value."""

    additional_properties: dict[
        str, PutSpacesSpaceIdAppsAppEnvBodyScopeFlagsAdditionalProperty
    ] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        field_dict: dict[str, Any] = {}
        for prop_name, prop in self.additional_properties.items():
            field_dict[prop_name] = prop.value

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        put_spaces_space_id_apps_app_env_body_scope_flags = cls()

        additional_properties = {}
        for prop_name, prop_dict in d.items():
            additional_property = (
                PutSpacesSpaceIdAppsAppEnvBodyScopeFlagsAdditionalProperty(prop_dict)
            )

            additional_properties[prop_name] = additional_property

        put_spaces_space_id_apps_app_env_body_scope_flags.additional_properties = (
            additional_properties
        )
        return put_spaces_space_id_apps_app_env_body_scope_flags

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(
        self, key: str
    ) -> PutSpacesSpaceIdAppsAppEnvBodyScopeFlagsAdditionalProperty:
        return self.additional_properties[key]

    def __setitem__(
        self,
        key: str,
        value: PutSpacesSpaceIdAppsAppEnvBodyScopeFlagsAdditionalProperty,
    ) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
