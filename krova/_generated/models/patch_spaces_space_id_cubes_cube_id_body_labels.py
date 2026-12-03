from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="PatchSpacesSpaceIdCubesCubeIdBodyLabels")


@_attrs_define
class PatchSpacesSpaceIdCubesCubeIdBodyLabels:
    """Key/value labels, up to 32 per Cube. Keys use lowercase letters, digits, dots, underscores and hyphens, 1 to 63
    characters, start and end with a letter or digit, and can't start with "krova.". Values use letters, digits, dots,
    underscores and hyphens, up to 63 characters, and can be empty. Sending labels replaces all existing labels, and {}
    clears them.

    """

    additional_properties: dict[str, str] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        patch_spaces_space_id_cubes_cube_id_body_labels = cls()

        patch_spaces_space_id_cubes_cube_id_body_labels.additional_properties = d
        return patch_spaces_space_id_cubes_cube_id_body_labels

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> str:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: str) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
