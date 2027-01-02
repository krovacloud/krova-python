from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="PostSpacesSpaceIdCubesImportsImportIdCompleteBodyPartsItem")


@_attrs_define
class PostSpacesSpaceIdCubesImportsImportIdCompleteBodyPartsItem:
    """
    Attributes:
        etag (str):
        part_number (int):
    """

    etag: str
    part_number: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        etag = self.etag

        part_number = self.part_number

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "etag": etag,
                "partNumber": part_number,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        etag = d.pop("etag")

        part_number = d.pop("partNumber")

        post_spaces_space_id_cubes_imports_import_id_complete_body_parts_item = cls(
            etag=etag,
            part_number=part_number,
        )

        post_spaces_space_id_cubes_imports_import_id_complete_body_parts_item.additional_properties = d
        return post_spaces_space_id_cubes_imports_import_id_complete_body_parts_item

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
