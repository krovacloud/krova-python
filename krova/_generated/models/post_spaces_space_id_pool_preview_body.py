from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="PostSpacesSpaceIdPoolPreviewBody")


@_attrs_define
class PostSpacesSpaceIdPoolPreviewBody:
    """The pool size to price.

    Example:
        {'vcpu': 2, 'diskGb': 40}

    Attributes:
        vcpu (int):  Example: 2.
        disk_gb (int):  Example: 40.
    """

    vcpu: int
    disk_gb: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        vcpu = self.vcpu

        disk_gb = self.disk_gb

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "vcpu": vcpu,
                "diskGb": disk_gb,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        vcpu = d.pop("vcpu")

        disk_gb = d.pop("diskGb")

        post_spaces_space_id_pool_preview_body = cls(
            vcpu=vcpu,
            disk_gb=disk_gb,
        )

        post_spaces_space_id_pool_preview_body.additional_properties = d
        return post_spaces_space_id_pool_preview_body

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
