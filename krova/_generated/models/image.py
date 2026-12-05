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
        {'id': 'ubuntu-24.04', 'name': 'Ubuntu', 'version': '24.04', 'description': 'Ubuntu 24.04 LTS', 'defaultUser':
            'ubuntu'}

    Attributes:
        id (str):
        name (str):
        version (str):
        description (str):
        default_user (str):
    """

    id: str
    name: str
    version: str
    description: str
    default_user: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        name = self.name

        version = self.version

        description = self.description

        default_user = self.default_user

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "name": name,
                "version": version,
                "description": description,
                "defaultUser": default_user,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        id = d.pop("id")

        name = d.pop("name")

        version = d.pop("version")

        description = d.pop("description")

        default_user = d.pop("defaultUser")

        image = cls(
            id=id,
            name=name,
            version=version,
            description=description,
            default_user=default_user,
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
