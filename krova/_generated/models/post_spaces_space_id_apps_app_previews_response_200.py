from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.post_spaces_space_id_apps_app_previews_response_200_env_keys_item import (
        PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItem,
    )
    from ..models.post_spaces_space_id_apps_app_previews_response_200_preview import (
        PostSpacesSpaceIdAppsAppPreviewsResponse200Preview,
    )


T = TypeVar("T", bound="PostSpacesSpaceIdAppsAppPreviewsResponse200")


@_attrs_define
class PostSpacesSpaceIdAppsAppPreviewsResponse200:
    """
    Example:
        {'deploymentId': 'dep_1', 'envKeys': [{'key': 'FEATURE_FLAG', 'scope': 'runtime', 'secret': False, 'updatedAt':
            '2027-01-01T10:00:00.000Z'}], 'link': 'https://atlas-web-pr-42.k3f9.a04.2sc.dev/?token=preview_token',
            'linkShownOnce': True, 'preview': {'baseAppId': 'app_1', 'commitSha':
            'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb', 'createdAt': '2027-01-01T10:00:00.000Z', 'deployment': {'commitSha':
            'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb', 'id': 'dep_1', 'status': 'succeeded'}, 'expiresAt':
            '2027-01-02T10:00:00.000Z', 'hostname': 'atlas-web-pr-42.k3f9.a04.2sc.dev', 'id': 'app_preview_1', 'link':
            {'expiresAt': '2027-01-02T10:00:00.000Z', 'id': 'link_1', 'state': 'active', 'updatedAt':
            '2027-01-01T10:00:00.000Z'}, 'pullRequestNumber': 42, 'pullRequestUrl': 'https://github.com/acme/atlas-
            web/pull/42', 'readyAt': '2027-01-01T10:00:20.000Z', 'ref': '42', 'refType': 'pr', 'status': 'ready', 'title':
            'Add checkout'}, 'updated': False}

    Attributes:
        link (None | str): Private preview link shown once at creation; null on an idempotent replay.
        preview (PostSpacesSpaceIdAppsAppPreviewsResponse200Preview): A preview app of a base app with its source
            identity, link metadata and PR fields. Env values are never included.
        deployment_id (str | Unset):
        env_keys (list[PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItem] | Unset):
        link_shown_once (bool | Unset):
        updated (bool | Unset): True when a pull request update reused and redeployed the live preview for a new head
            SHA.
    """

    link: None | str
    preview: PostSpacesSpaceIdAppsAppPreviewsResponse200Preview
    deployment_id: str | Unset = UNSET
    env_keys: list[PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItem] | Unset = (
        UNSET
    )
    link_shown_once: bool | Unset = UNSET
    updated: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        link: None | str
        link = self.link

        preview = self.preview.to_dict()

        deployment_id = self.deployment_id

        env_keys: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.env_keys, Unset):
            env_keys = []
            for env_keys_item_data in self.env_keys:
                env_keys_item = env_keys_item_data.to_dict()
                env_keys.append(env_keys_item)

        link_shown_once = self.link_shown_once

        updated = self.updated

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "link": link,
                "preview": preview,
            }
        )
        if deployment_id is not UNSET:
            field_dict["deploymentId"] = deployment_id
        if env_keys is not UNSET:
            field_dict["envKeys"] = env_keys
        if link_shown_once is not UNSET:
            field_dict["linkShownOnce"] = link_shown_once
        if updated is not UNSET:
            field_dict["updated"] = updated

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.post_spaces_space_id_apps_app_previews_response_200_env_keys_item import (
            PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItem,
        )
        from ..models.post_spaces_space_id_apps_app_previews_response_200_preview import (
            PostSpacesSpaceIdAppsAppPreviewsResponse200Preview,
        )

        d = dict(src_dict)

        def _parse_link(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        link = _parse_link(d.pop("link"))

        preview = PostSpacesSpaceIdAppsAppPreviewsResponse200Preview.from_dict(
            d.pop("preview")
        )

        deployment_id = d.pop("deploymentId", UNSET)

        _env_keys = d.pop("envKeys", UNSET)
        env_keys: (
            list[PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItem] | Unset
        ) = UNSET
        if _env_keys is not UNSET:
            env_keys = []
            for env_keys_item_data in _env_keys:
                env_keys_item = (
                    PostSpacesSpaceIdAppsAppPreviewsResponse200EnvKeysItem.from_dict(
                        env_keys_item_data
                    )
                )

                env_keys.append(env_keys_item)

        link_shown_once = d.pop("linkShownOnce", UNSET)

        updated = d.pop("updated", UNSET)

        post_spaces_space_id_apps_app_previews_response_200 = cls(
            link=link,
            preview=preview,
            deployment_id=deployment_id,
            env_keys=env_keys,
            link_shown_once=link_shown_once,
            updated=updated,
        )

        post_spaces_space_id_apps_app_previews_response_200.additional_properties = d
        return post_spaces_space_id_apps_app_previews_response_200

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
