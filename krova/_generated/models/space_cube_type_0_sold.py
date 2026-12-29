from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="SpaceCubeType0Sold")


@_attrs_define
class SpaceCubeType0Sold:
    """
    Attributes:
        vcpus (int):
        ram_mb (int):
        disk_gb (int):
    """

    vcpus: int
    ram_mb: int
    disk_gb: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        vcpus = self.vcpus

        ram_mb = self.ram_mb

        disk_gb = self.disk_gb

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "vcpus": vcpus,
                "ramMb": ram_mb,
                "diskGb": disk_gb,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        vcpus = d.pop("vcpus")

        ram_mb = d.pop("ramMb")

        disk_gb = d.pop("diskGb")

        space_cube_type_0_sold = cls(
            vcpus=vcpus,
            ram_mb=ram_mb,
            disk_gb=disk_gb,
        )

        space_cube_type_0_sold.additional_properties = d
        return space_cube_type_0_sold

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
