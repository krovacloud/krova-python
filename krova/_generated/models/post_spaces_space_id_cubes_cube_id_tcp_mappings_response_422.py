from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.post_spaces_space_id_cubes_cube_id_tcp_mappings_response_422_code import (
    PostSpacesSpaceIdCubesCubeIdTcpMappingsResponse422Code,
)

T = TypeVar("T", bound="PostSpacesSpaceIdCubesCubeIdTcpMappingsResponse422")


@_attrs_define
class PostSpacesSpaceIdCubesCubeIdTcpMappingsResponse422:
    """
    Attributes:
        code (PostSpacesSpaceIdCubesCubeIdTcpMappingsResponse422Code):
        error (str):  Example: Idempotency-Key was already used for a different request.
    """

    code: PostSpacesSpaceIdCubesCubeIdTcpMappingsResponse422Code
    error: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        code = self.code.value

        error = self.error

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "code": code,
                "error": error,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        code = PostSpacesSpaceIdCubesCubeIdTcpMappingsResponse422Code(d.pop("code"))

        error = d.pop("error")

        post_spaces_space_id_cubes_cube_id_tcp_mappings_response_422 = cls(
            code=code,
            error=error,
        )

        post_spaces_space_id_cubes_cube_id_tcp_mappings_response_422.additional_properties = d
        return post_spaces_space_id_cubes_cube_id_tcp_mappings_response_422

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
