from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="GetSpacesSpaceIdPoolMenuResponse200BoundsDiskGb")


@_attrs_define
class GetSpacesSpaceIdPoolMenuResponse200BoundsDiskGb:
    """
    Attributes:
        min_ (int):
        max_ (int):
    """

    min_: int
    max_: int

    def to_dict(self) -> dict[str, Any]:
        min_ = self.min_

        max_ = self.max_

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "min": min_,
                "max": max_,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        min_ = d.pop("min")

        max_ = d.pop("max")

        get_spaces_space_id_pool_menu_response_200_bounds_disk_gb = cls(
            min_=min_,
            max_=max_,
        )

        return get_spaces_space_id_pool_menu_response_200_bounds_disk_gb
