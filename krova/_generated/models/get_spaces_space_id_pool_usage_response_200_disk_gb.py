from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="GetSpacesSpaceIdPoolUsageResponse200DiskGb")


@_attrs_define
class GetSpacesSpaceIdPoolUsageResponse200DiskGb:
    """
    Attributes:
        total (int):  Example: 2.
        used (int):  Example: 1.
    """

    total: int
    used: int

    def to_dict(self) -> dict[str, Any]:
        total = self.total

        used = self.used

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "total": total,
                "used": used,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        total = d.pop("total")

        used = d.pop("used")

        get_spaces_space_id_pool_usage_response_200_disk_gb = cls(
            total=total,
            used=used,
        )

        return get_spaces_space_id_pool_usage_response_200_disk_gb
