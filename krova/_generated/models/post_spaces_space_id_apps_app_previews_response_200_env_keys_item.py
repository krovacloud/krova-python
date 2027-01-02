from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.post_spaces_space_id_apps_app_previews_response_200_env_keys_item_scope import (
    PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItemScope,
)

T = TypeVar("T", bound="PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItem")


@_attrs_define
class PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItem:
    """
    Attributes:
        key (str):  Example: DATABASE_URL.
        scope (PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItemScope): runtime (serving container), build (build
            inputs only) or both.
        secret (bool):  Example: True.
        updated_at (datetime.datetime):
    """

    key: str
    scope: PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItemScope
    secret: bool
    updated_at: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        key = self.key

        scope = self.scope.value

        secret = self.secret

        updated_at = self.updated_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "key": key,
                "scope": scope,
                "secret": secret,
                "updatedAt": updated_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        key = d.pop("key")

        scope = PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItemScope(
            d.pop("scope")
        )

        secret = d.pop("secret")

        updated_at = isoparse(d.pop("updatedAt"))

        post_spaces_space_id_apps_app_previews_response_200_env_keys_item = cls(
            key=key,
            scope=scope,
            secret=secret,
            updated_at=updated_at,
        )

        post_spaces_space_id_apps_app_previews_response_200_env_keys_item.additional_properties = d
        return post_spaces_space_id_apps_app_previews_response_200_env_keys_item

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
