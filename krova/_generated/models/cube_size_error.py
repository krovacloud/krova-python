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
        {'classes': [{'diskGb': 20, 'monthlyPriceUsd': 3, 'ramGb': 1, 'vcpu': 1}, {'diskGb': 40, 'monthlyPriceUsd': 6,
            'ramGb': 2, 'vcpu': 1}, {'diskGb': 80, 'monthlyPriceUsd': 12, 'ramGb': 4, 'vcpu': 2}, {'diskGb': 100,
            'monthlyPriceUsd': 21, 'ramGb': 8, 'vcpu': 4}, {'diskGb': 100, 'monthlyPriceUsd': 35, 'ramGb': 16, 'vcpu': 8}],
            'code': 'invalid_cube_size', 'error': 'A monthly Cube comes in five sizes: 1 vCPU, 1 GB RAM, 20 GB disk ($3 a
            month); 1 vCPU, 2 GB RAM, 40 GB disk ($6 a month); 2 vCPU, 4 GB RAM, 80 GB disk ($12 a month); 4 vCPU, 8 GB RAM,
            100 GB disk ($21 a month); 8 vCPU, 16 GB RAM, 100 GB disk ($35 a month).'}

    Attributes:
        classes (list[CubeSizeClass]):
        code (CubeSizeErrorCode):
        error (str):
    """

    classes: list[CubeSizeClass]
    code: CubeSizeErrorCode
    error: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        classes = []
        for classes_item_data in self.classes:
            classes_item = classes_item_data.to_dict()
            classes.append(classes_item)

        code = self.code.value

        error = self.error

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "classes": classes,
                "code": code,
                "error": error,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.cube_size_class import CubeSizeClass

        d = dict(src_dict)
        classes = []
        _classes = d.pop("classes")
        for classes_item_data in _classes:
            classes_item = CubeSizeClass.from_dict(classes_item_data)

            classes.append(classes_item)

        code = CubeSizeErrorCode(d.pop("code"))

        error = d.pop("error")

        cube_size_error = cls(
            classes=classes,
            code=code,
            error=error,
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
