from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.app_platform_pricing_auto_scaling_steps import (
        AppPlatformPricingAutoScalingSteps,
    )


T = TypeVar("T", bound="AppPlatformPricingAutoScaling")


@_attrs_define
class AppPlatformPricingAutoScaling:
    """
    Attributes:
        boot_ceiling_vcpus (int):
        customer_control (str):
        enabled_by_default (bool):
        no_manual_resize (bool):
        restart_copy (str):
        steps (AppPlatformPricingAutoScalingSteps):
    """

    boot_ceiling_vcpus: int
    customer_control: str
    enabled_by_default: bool
    no_manual_resize: bool
    restart_copy: str
    steps: AppPlatformPricingAutoScalingSteps
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        boot_ceiling_vcpus = self.boot_ceiling_vcpus

        customer_control = self.customer_control

        enabled_by_default = self.enabled_by_default

        no_manual_resize = self.no_manual_resize

        restart_copy = self.restart_copy

        steps = self.steps.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "bootCeilingVcpus": boot_ceiling_vcpus,
                "customerControl": customer_control,
                "enabledByDefault": enabled_by_default,
                "noManualResize": no_manual_resize,
                "restartCopy": restart_copy,
                "steps": steps,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.app_platform_pricing_auto_scaling_steps import (
            AppPlatformPricingAutoScalingSteps,
        )

        d = dict(src_dict)
        boot_ceiling_vcpus = d.pop("bootCeilingVcpus")

        customer_control = d.pop("customerControl")

        enabled_by_default = d.pop("enabledByDefault")

        no_manual_resize = d.pop("noManualResize")

        restart_copy = d.pop("restartCopy")

        steps = AppPlatformPricingAutoScalingSteps.from_dict(d.pop("steps"))

        app_platform_pricing_auto_scaling = cls(
            boot_ceiling_vcpus=boot_ceiling_vcpus,
            customer_control=customer_control,
            enabled_by_default=enabled_by_default,
            no_manual_resize=no_manual_resize,
            restart_copy=restart_copy,
            steps=steps,
        )

        app_platform_pricing_auto_scaling.additional_properties = d
        return app_platform_pricing_auto_scaling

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
