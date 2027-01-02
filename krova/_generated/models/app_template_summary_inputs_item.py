from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="AppTemplateSummaryInputsItem")


@_attrs_define
class AppTemplateSummaryInputsItem:
    """
    Attributes:
        generated (bool):
        key (str):
        label (str):
        required (bool):
        secret (bool):
        default (str | Unset):
    """

    generated: bool
    key: str
    label: str
    required: bool
    secret: bool
    default: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        generated = self.generated

        key = self.key

        label = self.label

        required = self.required

        secret = self.secret

        default = self.default

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "generated": generated,
                "key": key,
                "label": label,
                "required": required,
                "secret": secret,
            }
        )
        if default is not UNSET:
            field_dict["default"] = default

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        generated = d.pop("generated")

        key = d.pop("key")

        label = d.pop("label")

        required = d.pop("required")

        secret = d.pop("secret")

        default = d.pop("default", UNSET)

        app_template_summary_inputs_item = cls(
            generated=generated,
            key=key,
            label=label,
            required=required,
            secret=secret,
            default=default,
        )

        app_template_summary_inputs_item.additional_properties = d
        return app_template_summary_inputs_item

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
