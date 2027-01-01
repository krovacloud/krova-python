from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.get_spaces_space_id_apps_previews_preview_id_response_200_preview import (
        GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200Preview,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200")


@_attrs_define
class GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200:
    """
    Example:
        {'preview': {'baseAppId': 'app_1', 'commitSha': 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb', 'createdAt':
            '2027-01-01T10:00:00.000Z', 'deployment': {'commitSha': 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb', 'id':
            'dep_1', 'status': 'succeeded'}, 'expiresAt': '2027-01-02T10:00:00.000Z', 'hostname': 'atlas-web-
            pr-42.k3f9.a04.2sc.dev', 'id': 'app_preview_1', 'link': {'expiresAt': '2027-01-02T10:00:00.000Z', 'id':
            'link_1', 'state': 'active', 'updatedAt': '2027-01-01T10:00:00.000Z'}, 'pullRequestNumber': 42,
            'pullRequestUrl': 'https://github.com/acme/atlas-web/pull/42', 'readyAt': '2027-01-01T10:00:20.000Z', 'ref':
            '42', 'refType': 'pr', 'status': 'ready', 'title': 'Add checkout'}}

    Attributes:
        preview (GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200Preview): A preview app of a base app with its source
            identity, link metadata and PR fields. Env values are never included.
    """

    preview: GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200Preview
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        preview = self.preview.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "preview": preview,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_apps_previews_preview_id_response_200_preview import (
            GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200Preview,
        )

        d = dict(src_dict)
        preview = GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200Preview.from_dict(
            d.pop("preview")
        )

        get_spaces_space_id_apps_previews_preview_id_response_200 = cls(
            preview=preview,
        )

        get_spaces_space_id_apps_previews_preview_id_response_200.additional_properties = d
        return get_spaces_space_id_apps_previews_preview_id_response_200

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
