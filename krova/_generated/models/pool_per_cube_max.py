from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="PoolPerCubeMax")


@_attrs_define
class PoolPerCubeMax:
    """The largest single Sandbox this pool allows: the pool size capped at 16 vCPU, 32 GB of RAM and 60 GB of disk, per
    dimension.

        Attributes:
            disk_gb (int):
            ram_gb (int):
            vcpu (int):
    """

    disk_gb: int
    ram_gb: int
    vcpu: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        disk_gb = self.disk_gb

        ram_gb = self.ram_gb

        vcpu = self.vcpu

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "diskGb": disk_gb,
                "ramGb": ram_gb,
                "vcpu": vcpu,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        disk_gb = d.pop("diskGb")

        ram_gb = d.pop("ramGb")

        vcpu = d.pop("vcpu")

        pool_per_cube_max = cls(
            disk_gb=disk_gb,
            ram_gb=ram_gb,
            vcpu=vcpu,
        )

        pool_per_cube_max.additional_properties = d
        return pool_per_cube_max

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
