from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="GetSpacesSpaceIdPoolUsageResponse200StoppedOrPausedCubes")


@_attrs_define
class GetSpacesSpaceIdPoolUsageResponse200StoppedOrPausedCubes:
    """
    Attributes:
        current (int):  Example: 1.
        limit (int):  Example: 5.
    """

    current: int
    limit: int

    def to_dict(self) -> dict[str, Any]:
        current = self.current

        limit = self.limit

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "current": current,
                "limit": limit,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        current = d.pop("current")

        limit = d.pop("limit")

        get_spaces_space_id_pool_usage_response_200_stopped_or_paused_cubes = cls(
            current=current,
            limit=limit,
        )

        return get_spaces_space_id_pool_usage_response_200_stopped_or_paused_cubes
