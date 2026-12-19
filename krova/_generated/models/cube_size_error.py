from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.cube_size_error_code import CubeSizeErrorCode

if TYPE_CHECKING:
    from ..models.cube_size_class import CubeSizeClass


T = TypeVar("T", bound="CubeSizeError")


@_attrs_define
class CubeSizeError:
    """A create with billing monthly at a size that is not one of the five sizes. `classes` lists them with their price.

    Example:
        {'error': 'A monthly Cube comes in five sizes: 1 vCPU, 1 GB RAM, 20 GB disk ($3 a month); 1 vCPU, 2 GB RAM, 40
            GB disk ($6 a month); 2 vCPU, 4 GB RAM, 80 GB disk ($12 a month); 4 vCPU, 8 GB RAM, 100 GB disk ($21 a month); 8
            vCPU, 16 GB RAM, 100 GB disk ($35 a month).', 'code': 'invalid_cube_size', 'classes': [{'vcpu': 1, 'ramGb': 1,
            'diskGb': 20, 'monthlyPriceUsd': 3}, {'vcpu': 1, 'ramGb': 2, 'diskGb': 40, 'monthlyPriceUsd': 6}, {'vcpu': 2,
            'ramGb': 4, 'diskGb': 80, 'monthlyPriceUsd': 12}, {'vcpu': 4, 'ramGb': 8, 'diskGb': 100, 'monthlyPriceUsd': 21},
            {'vcpu': 8, 'ramGb': 16, 'diskGb': 100, 'monthlyPriceUsd': 35}]}

    Attributes:
        error (str):
        code (CubeSizeErrorCode):
        classes (list[CubeSizeClass]):
    """

    error: str
    code: CubeSizeErrorCode
    classes: list[CubeSizeClass]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        error = self.error

        code = self.code.value

        classes = []
        for classes_item_data in self.classes:
            classes_item = classes_item_data.to_dict()
            classes.append(classes_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "error": error,
                "code": code,
                "classes": classes,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.cube_size_class import CubeSizeClass

        d = dict(src_dict)
        error = d.pop("error")

        code = CubeSizeErrorCode(d.pop("code"))

        classes = []
        _classes = d.pop("classes")
        for classes_item_data in _classes:
            classes_item = CubeSizeClass.from_dict(classes_item_data)

            classes.append(classes_item)

        cube_size_error = cls(
            error=error,
            code=code,
            classes=classes,
        )

        cube_size_error.additional_properties = d
        return cube_size_error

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
