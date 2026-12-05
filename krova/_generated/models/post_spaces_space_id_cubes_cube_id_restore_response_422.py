from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.post_spaces_space_id_cubes_cube_id_restore_response_422_code import (
    PostSpacesSpaceIdCubesCubeIdRestoreResponse422Code,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="PostSpacesSpaceIdCubesCubeIdRestoreResponse422")


@_attrs_define
class PostSpacesSpaceIdCubesCubeIdRestoreResponse422:
    """
    Attributes:
        error (str):  Example: Snapshot must be complete to restore. Current status: creating.
        code (PostSpacesSpaceIdCubesCubeIdRestoreResponse422Code | Unset):
    """

    error: str
    code: PostSpacesSpaceIdCubesCubeIdRestoreResponse422Code | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        error = self.error

        code: str | Unset = UNSET
        if not isinstance(self.code, Unset):
            code = self.code.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "error": error,
            }
        )
        if code is not UNSET:
            field_dict["code"] = code

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        error = d.pop("error")

        _code = d.pop("code", UNSET)
        code: PostSpacesSpaceIdCubesCubeIdRestoreResponse422Code | Unset
        if isinstance(_code, Unset):
            code = UNSET
        else:
            code = PostSpacesSpaceIdCubesCubeIdRestoreResponse422Code(_code)

        post_spaces_space_id_cubes_cube_id_restore_response_422 = cls(
            error=error,
            code=code,
        )

        post_spaces_space_id_cubes_cube_id_restore_response_422.additional_properties = d
        return post_spaces_space_id_cubes_cube_id_restore_response_422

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
