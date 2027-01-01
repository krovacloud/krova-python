from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="PutSpacesSpaceIdCubesCubeIdSshPortResponse200")


@_attrs_define
class PutSpacesSpaceIdCubesCubeIdSshPortResponse200:
    """
    Example:
        {'cubePort': 2222, 'success': True}

    Attributes:
        cube_port (int): The port inside the Cube that sshd now maps to.
        success (bool):
    """

    cube_port: int
    success: bool
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        cube_port = self.cube_port

        success = self.success

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "cubePort": cube_port,
                "success": success,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        cube_port = d.pop("cubePort")

        success = d.pop("success")

        put_spaces_space_id_cubes_cube_id_ssh_port_response_200 = cls(
            cube_port=cube_port,
            success=success,
        )

        put_spaces_space_id_cubes_cube_id_ssh_port_response_200.additional_properties = d
        return put_spaces_space_id_cubes_cube_id_ssh_port_response_200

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
