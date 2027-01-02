from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.patch_spaces_space_id_cubes_cube_id_domains_mapping_id_body_response_header_overrides_type_0_set import (
        PatchSpacesSpaceIdCubesCubeIdDomainsMappingIdBodyResponseHeaderOverridesType0Set,
    )


T = TypeVar(
    "T",
    bound="PatchSpacesSpaceIdCubesCubeIdDomainsMappingIdBodyResponseHeaderOverridesType0",
)


@_attrs_define
class PatchSpacesSpaceIdCubesCubeIdDomainsMappingIdBodyResponseHeaderOverridesType0:
    """Header rewrites: `set` adds/overwrites, `remove` deletes. Null clears all.

    Attributes:
        remove (list[str] | Unset):
        set_ (PatchSpacesSpaceIdCubesCubeIdDomainsMappingIdBodyResponseHeaderOverridesType0Set | Unset):
    """

    remove: list[str] | Unset = UNSET
    set_: (
        PatchSpacesSpaceIdCubesCubeIdDomainsMappingIdBodyResponseHeaderOverridesType0Set
        | Unset
    ) = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        remove: list[str] | Unset = UNSET
        if not isinstance(self.remove, Unset):
            remove = self.remove

        set_: dict[str, Any] | Unset = UNSET
        if not isinstance(self.set_, Unset):
            set_ = self.set_.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if remove is not UNSET:
            field_dict["remove"] = remove
        if set_ is not UNSET:
            field_dict["set"] = set_

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.patch_spaces_space_id_cubes_cube_id_domains_mapping_id_body_response_header_overrides_type_0_set import (
            PatchSpacesSpaceIdCubesCubeIdDomainsMappingIdBodyResponseHeaderOverridesType0Set,
        )

        d = dict(src_dict)
        remove = cast(list[str], d.pop("remove", UNSET))

        _set_ = d.pop("set", UNSET)
        set_: (
            PatchSpacesSpaceIdCubesCubeIdDomainsMappingIdBodyResponseHeaderOverridesType0Set
            | Unset
        )
        if isinstance(_set_, Unset):
            set_ = UNSET
        else:
            set_ = PatchSpacesSpaceIdCubesCubeIdDomainsMappingIdBodyResponseHeaderOverridesType0Set.from_dict(
                _set_
            )

        patch_spaces_space_id_cubes_cube_id_domains_mapping_id_body_response_header_overrides_type_0 = cls(
            remove=remove,
            set_=set_,
        )

        patch_spaces_space_id_cubes_cube_id_domains_mapping_id_body_response_header_overrides_type_0.additional_properties = d
        return patch_spaces_space_id_cubes_cube_id_domains_mapping_id_body_response_header_overrides_type_0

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
