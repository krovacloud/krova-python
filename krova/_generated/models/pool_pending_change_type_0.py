from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="PoolPendingChangeType0")


@_attrs_define
class PoolPendingChangeType0:
    """A decrease that takes effect at the end of the period. vcpu 0 and diskGb 0 is a cancel of the pool. Null when none
    is scheduled.

        Attributes:
            vcpu (int):
            ram_gb (int):
            disk_gb (int):
    """

    vcpu: int
    ram_gb: int
    disk_gb: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        vcpu = self.vcpu

        ram_gb = self.ram_gb

        disk_gb = self.disk_gb

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "vcpu": vcpu,
                "ramGb": ram_gb,
                "diskGb": disk_gb,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        vcpu = d.pop("vcpu")

        ram_gb = d.pop("ramGb")

        disk_gb = d.pop("diskGb")

        pool_pending_change_type_0 = cls(
            vcpu=vcpu,
            ram_gb=ram_gb,
            disk_gb=disk_gb,
        )

        pool_pending_change_type_0.additional_properties = d
        return pool_pending_change_type_0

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
