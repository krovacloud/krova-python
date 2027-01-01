from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.put_spaces_space_id_env_response_200_applied import (
        PutSpacesSpaceIdEnvResponse200Applied,
    )
    from ..models.put_spaces_space_id_env_response_200_keys_item import (
        PutSpacesSpaceIdEnvResponse200KeysItem,
    )


T = TypeVar("T", bound="PutSpacesSpaceIdEnvResponse200")


@_attrs_define
class PutSpacesSpaceIdEnvResponse200:
    """
    Attributes:
        keys (list[PutSpacesSpaceIdEnvResponse200KeysItem]):
        redeploy_required (bool):  Example: True.
        space_id (str):
        applied (PutSpacesSpaceIdEnvResponse200Applied | Unset):
    """

    keys: list[PutSpacesSpaceIdEnvResponse200KeysItem]
    redeploy_required: bool
    space_id: str
    applied: PutSpacesSpaceIdEnvResponse200Applied | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        keys = []
        for keys_item_data in self.keys:
            keys_item = keys_item_data.to_dict()
            keys.append(keys_item)

        redeploy_required = self.redeploy_required

        space_id = self.space_id

        applied: dict[str, Any] | Unset = UNSET
        if not isinstance(self.applied, Unset):
            applied = self.applied.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "keys": keys,
                "redeployRequired": redeploy_required,
                "spaceId": space_id,
            }
        )
        if applied is not UNSET:
            field_dict["applied"] = applied

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.put_spaces_space_id_env_response_200_applied import (
            PutSpacesSpaceIdEnvResponse200Applied,
        )
        from ..models.put_spaces_space_id_env_response_200_keys_item import (
            PutSpacesSpaceIdEnvResponse200KeysItem,
        )

        d = dict(src_dict)
        keys = []
        _keys = d.pop("keys")
        for keys_item_data in _keys:
            keys_item = PutSpacesSpaceIdEnvResponse200KeysItem.from_dict(keys_item_data)

            keys.append(keys_item)

        redeploy_required = d.pop("redeployRequired")

        space_id = d.pop("spaceId")

        _applied = d.pop("applied", UNSET)
        applied: PutSpacesSpaceIdEnvResponse200Applied | Unset
        if isinstance(_applied, Unset):
            applied = UNSET
        else:
            applied = PutSpacesSpaceIdEnvResponse200Applied.from_dict(_applied)

        put_spaces_space_id_env_response_200 = cls(
            keys=keys,
            redeploy_required=redeploy_required,
            space_id=space_id,
            applied=applied,
        )

        put_spaces_space_id_env_response_200.additional_properties = d
        return put_spaces_space_id_env_response_200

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
