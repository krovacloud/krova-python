from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="DeleteSpacesSpaceIdCubesCubeIdDemoteResponse200")


@_attrs_define
class DeleteSpacesSpaceIdCubesCubeIdDemoteResponse200:
    """
    Example:
        {'cubeId': 'p3k8w1x7ma9s2dhq4vnz6tbe', 'cleared': True}

    Attributes:
        cube_id (str):
        cleared (bool): False when no demote was pending.
    """

    cube_id: str
    cleared: bool
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        cube_id = self.cube_id

        cleared = self.cleared

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "cubeId": cube_id,
                "cleared": cleared,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        cube_id = d.pop("cubeId")

        cleared = d.pop("cleared")

        delete_spaces_space_id_cubes_cube_id_demote_response_200 = cls(
            cube_id=cube_id,
            cleared=cleared,
        )

        delete_spaces_space_id_cubes_cube_id_demote_response_200.additional_properties = d
        return delete_spaces_space_id_cubes_cube_id_demote_response_200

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
