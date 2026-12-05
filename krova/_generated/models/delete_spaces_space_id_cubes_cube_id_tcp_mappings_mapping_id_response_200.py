from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="DeleteSpacesSpaceIdCubesCubeIdTcpMappingsMappingIdResponse200")


@_attrs_define
class DeleteSpacesSpaceIdCubesCubeIdTcpMappingsMappingIdResponse200:
    """
    Example:
        {'success': True}

    Attributes:
        success (bool):
    """

    success: bool
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        success = self.success

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "success": success,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        success = d.pop("success")

        delete_spaces_space_id_cubes_cube_id_tcp_mappings_mapping_id_response_200 = cls(
            success=success,
        )

        delete_spaces_space_id_cubes_cube_id_tcp_mappings_mapping_id_response_200.additional_properties = d
        return delete_spaces_space_id_cubes_cube_id_tcp_mappings_mapping_id_response_200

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
