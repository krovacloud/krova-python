from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="PostSpacesSpaceIdAppsBodyEnvKeysItem")


@_attrs_define
class PostSpacesSpaceIdAppsBodyEnvKeysItem:
    """
    Attributes:
        key (str):
        secret (bool | Unset):
    """

    key: str
    secret: bool | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        key = self.key

        secret = self.secret

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "key": key,
            }
        )
        if secret is not UNSET:
            field_dict["secret"] = secret

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        key = d.pop("key")

        secret = d.pop("secret", UNSET)

        post_spaces_space_id_apps_body_env_keys_item = cls(
            key=key,
            secret=secret,
        )

        return post_spaces_space_id_apps_body_env_keys_item
