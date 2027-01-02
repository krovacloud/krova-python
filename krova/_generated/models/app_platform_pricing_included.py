from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="AppPlatformPricingIncluded")


@_attrs_define
class AppPlatformPricingIncluded:
    """
    Attributes:
        build_minutes (int):
        builds_per_app (int):
        builds_per_workspace (int):
    """

    build_minutes: int
    builds_per_app: int
    builds_per_workspace: int
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        build_minutes = self.build_minutes

        builds_per_app = self.builds_per_app

        builds_per_workspace = self.builds_per_workspace

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "buildMinutes": build_minutes,
                "buildsPerApp": builds_per_app,
                "buildsPerWorkspace": builds_per_workspace,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        build_minutes = d.pop("buildMinutes")

        builds_per_app = d.pop("buildsPerApp")

        builds_per_workspace = d.pop("buildsPerWorkspace")

        app_platform_pricing_included = cls(
            build_minutes=build_minutes,
            builds_per_app=builds_per_app,
            builds_per_workspace=builds_per_workspace,
        )

        app_platform_pricing_included.additional_properties = d
        return app_platform_pricing_included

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
