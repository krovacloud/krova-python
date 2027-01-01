from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.post_spaces_space_id_cubes_cube_id_convert_response_200_billing import (
    PostSpacesSpaceIdCubesCubeIdConvertResponse200Billing,
)

T = TypeVar("T", bound="PostSpacesSpaceIdCubesCubeIdConvertResponse200")


@_attrs_define
class PostSpacesSpaceIdCubesCubeIdConvertResponse200:
    """
    Example:
        {'billing': 'pool', 'cubeId': 'p3k8w1x7ma9s2dhq4vnz6tbe'}

    Attributes:
        billing (PostSpacesSpaceIdCubesCubeIdConvertResponse200Billing):
        cube_id (str):
    """

    billing: PostSpacesSpaceIdCubesCubeIdConvertResponse200Billing
    cube_id: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        billing = self.billing.value

        cube_id = self.cube_id

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "billing": billing,
                "cubeId": cube_id,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        billing = PostSpacesSpaceIdCubesCubeIdConvertResponse200Billing(
            d.pop("billing")
        )

        cube_id = d.pop("cubeId")

        post_spaces_space_id_cubes_cube_id_convert_response_200 = cls(
            billing=billing,
            cube_id=cube_id,
        )

        post_spaces_space_id_cubes_cube_id_convert_response_200.additional_properties = d
        return post_spaces_space_id_cubes_cube_id_convert_response_200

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
