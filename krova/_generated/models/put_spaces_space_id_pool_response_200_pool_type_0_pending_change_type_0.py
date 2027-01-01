from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="PutSpacesSpaceIdPoolResponse200PoolType0PendingChangeType0")


@_attrs_define
class PutSpacesSpaceIdPoolResponse200PoolType0PendingChangeType0:
    """
    Attributes:
        disk_gb (int):  Example: 40.
        ram_gb (int):  Example: 4.
        vcpu (int):  Example: 2.
    """

    disk_gb: int
    ram_gb: int
    vcpu: int

    def to_dict(self) -> dict[str, Any]:
        disk_gb = self.disk_gb

        ram_gb = self.ram_gb

        vcpu = self.vcpu

        field_dict: dict[str, Any] = {}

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

        put_spaces_space_id_pool_response_200_pool_type_0_pending_change_type_0 = cls(
            disk_gb=disk_gb,
            ram_gb=ram_gb,
            vcpu=vcpu,
        )

        return put_spaces_space_id_pool_response_200_pool_type_0_pending_change_type_0
