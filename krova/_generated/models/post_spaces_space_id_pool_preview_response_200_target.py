from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="PostSpacesSpaceIdPoolPreviewResponse200Target")


@_attrs_define
class PostSpacesSpaceIdPoolPreviewResponse200Target:
    """
    Attributes:
        vcpu (int):  Example: 2.
        ram_gb (int):  Example: 4.
        disk_gb (int):  Example: 40.
        monthly_price_usd (float):  Example: 13.
    """

    vcpu: int
    ram_gb: int
    disk_gb: int
    monthly_price_usd: float

    def to_dict(self) -> dict[str, Any]:
        vcpu = self.vcpu

        ram_gb = self.ram_gb

        disk_gb = self.disk_gb

        monthly_price_usd = self.monthly_price_usd

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "vcpu": vcpu,
                "ramGb": ram_gb,
                "diskGb": disk_gb,
                "monthlyPriceUsd": monthly_price_usd,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        vcpu = d.pop("vcpu")

        ram_gb = d.pop("ramGb")

        disk_gb = d.pop("diskGb")

        monthly_price_usd = d.pop("monthlyPriceUsd")

        post_spaces_space_id_pool_preview_response_200_target = cls(
            vcpu=vcpu,
            ram_gb=ram_gb,
            disk_gb=disk_gb,
            monthly_price_usd=monthly_price_usd,
        )

        return post_spaces_space_id_pool_preview_response_200_target
