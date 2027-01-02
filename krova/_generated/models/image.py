from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="Image")


@_attrs_define
class Image:
    """
    Example:
        {'defaultUser': 'ubuntu', 'description': 'Ubuntu 24.04 LTS', 'id': 'ubuntu-24.04', 'name': 'Ubuntu', 'version':
            '24.04'}

    Attributes:
        default_user (str):
        description (str):
        id (str):
        name (str):
        version (str):
    """

    default_user: str
    description: str
    id: str
    name: str
    version: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        default_user = self.default_user

        description = self.description

        id = self.id

        name = self.name

        version = self.version

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "defaultUser": default_user,
                "description": description,
                "id": id,
                "name": name,
                "version": version,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        default_user = d.pop("defaultUser")

        description = d.pop("description")

        id = d.pop("id")

        name = d.pop("name")

        version = d.pop("version")

        image = cls(
            default_user=default_user,
            description=description,
            id=id,
            name=name,
            version=version,
        )

        image.additional_properties = d
        return image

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
