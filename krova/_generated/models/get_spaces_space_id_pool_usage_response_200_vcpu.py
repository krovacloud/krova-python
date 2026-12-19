from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="GetSpacesSpaceIdPoolUsageResponse200Vcpu")


@_attrs_define
class GetSpacesSpaceIdPoolUsageResponse200Vcpu:
    """
    Attributes:
        used (int):  Example: 1.
        total (int):  Example: 2.
    """

    used: int
    total: int

    def to_dict(self) -> dict[str, Any]:
        used = self.used

        total = self.total

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "used": used,
                "total": total,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        used = d.pop("used")

        total = d.pop("total")

        get_spaces_space_id_pool_usage_response_200_vcpu = cls(
            used=used,
            total=total,
        )

        return get_spaces_space_id_pool_usage_response_200_vcpu
