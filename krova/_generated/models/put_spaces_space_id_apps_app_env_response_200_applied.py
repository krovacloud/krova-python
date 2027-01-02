from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="PutSpacesSpaceIdAppsAppEnvResponse200Applied")


@_attrs_define
class PutSpacesSpaceIdAppsAppEnvResponse200Applied:
    """
    Attributes:
        set_ (list[str] | Unset):
        unset (list[str] | Unset):
    """

    set_: list[str] | Unset = UNSET
    unset: list[str] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        set_: list[str] | Unset = UNSET
        if not isinstance(self.set_, Unset):
            set_ = self.set_

        unset: list[str] | Unset = UNSET
        if not isinstance(self.unset, Unset):
            unset = self.unset

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if set_ is not UNSET:
            field_dict["set"] = set_
        if unset is not UNSET:
            field_dict["unset"] = unset

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        set_ = cast(list[str], d.pop("set", UNSET))

        unset = cast(list[str], d.pop("unset", UNSET))

        put_spaces_space_id_apps_app_env_response_200_applied = cls(
            set_=set_,
            unset=unset,
        )

        put_spaces_space_id_apps_app_env_response_200_applied.additional_properties = d
        return put_spaces_space_id_apps_app_env_response_200_applied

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
