from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="GetSpacesSpaceIdAppsAppPreviewsResponse200Limits")


@_attrs_define
class GetSpacesSpaceIdAppsAppPreviewsResponse200Limits:
    """
    Attributes:
        per_app (int):
        per_space (int):
    """

    per_app: int
    per_space: int

    def to_dict(self) -> dict[str, Any]:
        per_app = self.per_app

        per_space = self.per_space

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "perApp": per_app,
                "perSpace": per_space,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        per_app = d.pop("perApp")

        per_space = d.pop("perSpace")

        get_spaces_space_id_apps_app_previews_response_200_limits = cls(
            per_app=per_app,
            per_space=per_space,
        )

        return get_spaces_space_id_apps_app_previews_response_200_limits
