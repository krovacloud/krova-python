from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.pool_menu_entry_per_cube_max import PoolMenuEntryPerCubeMax


T = TypeVar("T", bound="PoolMenuEntry")


@_attrs_define
class PoolMenuEntry:
    """A fixed pool size offered as a shortcut. Billing is still per resource: a menu size is only a vCPU and disk amount,
    and a custom size within the bounds costs the same per resource.

        Example:
            {'vcpu': 2, 'ramGb': 4, 'diskGb': 40, 'monthlyPriceUsd': 13, 'perCubeMax': {'vcpu': 2, 'ramGb': 4, 'diskGb':
                40}}

        Attributes:
            vcpu (int):
            ram_gb (int): Always 2 GB per vCPU.
            disk_gb (int):
            monthly_price_usd (float):
            per_cube_max (PoolMenuEntryPerCubeMax): The largest single Sandbox Cube this pool allows.
    """

    vcpu: int
    ram_gb: int
    disk_gb: int
    monthly_price_usd: float
    per_cube_max: PoolMenuEntryPerCubeMax
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        vcpu = self.vcpu

        ram_gb = self.ram_gb

        disk_gb = self.disk_gb

        monthly_price_usd = self.monthly_price_usd

        per_cube_max = self.per_cube_max.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "vcpu": vcpu,
                "ramGb": ram_gb,
                "diskGb": disk_gb,
                "monthlyPriceUsd": monthly_price_usd,
                "perCubeMax": per_cube_max,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.pool_menu_entry_per_cube_max import PoolMenuEntryPerCubeMax

        d = dict(src_dict)
        vcpu = d.pop("vcpu")

        ram_gb = d.pop("ramGb")

        disk_gb = d.pop("diskGb")

        monthly_price_usd = d.pop("monthlyPriceUsd")

        per_cube_max = PoolMenuEntryPerCubeMax.from_dict(d.pop("perCubeMax"))

        pool_menu_entry = cls(
            vcpu=vcpu,
            ram_gb=ram_gb,
            disk_gb=disk_gb,
            monthly_price_usd=monthly_price_usd,
            per_cube_max=per_cube_max,
        )

        pool_menu_entry.additional_properties = d
        return pool_menu_entry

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
