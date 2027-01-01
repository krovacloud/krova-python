from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="PostSpacesSpaceIdCubesBodyResources")


@_attrs_define
class PostSpacesSpaceIdCubesBodyResources:
    """
    Attributes:
        ram_gb (float):
        vcpu (float):
        disk_gb (float | Unset): Disk size in GB. Required unless you send `snapshotId`. With `snapshotId` it defaults
            to the source Cube's disk and can't be smaller than that (a disk can grow, never shrink); a smaller value is a
            400.
    """

    ram_gb: float
    vcpu: float
    disk_gb: float | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        ram_gb = self.ram_gb

        vcpu = self.vcpu

        disk_gb = self.disk_gb

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "ramGb": ram_gb,
                "vcpu": vcpu,
            }
        )
        if disk_gb is not UNSET:
            field_dict["diskGb"] = disk_gb

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        ram_gb = d.pop("ramGb")

        vcpu = d.pop("vcpu")

        disk_gb = d.pop("diskGb", UNSET)

        post_spaces_space_id_cubes_body_resources = cls(
            ram_gb=ram_gb,
            vcpu=vcpu,
            disk_gb=disk_gb,
        )

        post_spaces_space_id_cubes_body_resources.additional_properties = d
        return post_spaces_space_id_cubes_body_resources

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
