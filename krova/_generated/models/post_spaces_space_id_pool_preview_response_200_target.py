from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="PostSpacesSpaceIdPoolPreviewResponse200Target")


@_attrs_define
class PostSpacesSpaceIdPoolPreviewResponse200Target:
    """
    Attributes:
        disk_gb (int):  Example: 40.
        monthly_price_usd (float):  Example: 13.
        ram_gb (int):  Example: 4.
        vcpu (int):  Example: 2.
    """

    disk_gb: int
    monthly_price_usd: float
    ram_gb: int
    vcpu: int

    def to_dict(self) -> dict[str, Any]:
        disk_gb = self.disk_gb

        monthly_price_usd = self.monthly_price_usd

        ram_gb = self.ram_gb

        vcpu = self.vcpu

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "diskGb": disk_gb,
                "monthlyPriceUsd": monthly_price_usd,
                "ramGb": ram_gb,
                "vcpu": vcpu,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        disk_gb = d.pop("diskGb")

        monthly_price_usd = d.pop("monthlyPriceUsd")

        ram_gb = d.pop("ramGb")

        vcpu = d.pop("vcpu")

        post_spaces_space_id_pool_preview_response_200_target = cls(
            disk_gb=disk_gb,
            monthly_price_usd=monthly_price_usd,
            ram_gb=ram_gb,
            vcpu=vcpu,
        )

        return post_spaces_space_id_pool_preview_response_200_target
