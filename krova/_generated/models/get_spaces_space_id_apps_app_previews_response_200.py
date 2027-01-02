from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.get_spaces_space_id_apps_app_previews_response_200_items_item import (
        GetSpacesSpaceIdAppsAppPreviewsResponse200ItemsItem,
    )
    from ..models.get_spaces_space_id_apps_app_previews_response_200_limits import (
        GetSpacesSpaceIdAppsAppPreviewsResponse200Limits,
    )


T = TypeVar("T", bound="GetSpacesSpaceIdAppsAppPreviewsResponse200")


@_attrs_define
class GetSpacesSpaceIdAppsAppPreviewsResponse200:
    """
    Example:
        {'items': [{'baseAppId': 'app_1', 'commitSha': 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb', 'createdAt':
            '2027-01-01T10:00:00.000Z', 'deployment': {'commitSha': 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb', 'id':
            'dep_1', 'status': 'succeeded'}, 'expiresAt': '2027-01-02T10:00:00.000Z', 'hostname': 'atlas-web-
            pr-42.k3f9.a04.2sc.dev', 'id': 'app_preview_1', 'link': {'expiresAt': '2027-01-02T10:00:00.000Z', 'id':
            'link_1', 'state': 'active', 'updatedAt': '2027-01-01T10:00:00.000Z'}, 'pullRequestNumber': 42,
            'pullRequestUrl': 'https://github.com/acme/atlas-web/pull/42', 'readyAt': '2027-01-01T10:00:20.000Z', 'ref':
            '42', 'refType': 'pr', 'status': 'ready', 'title': 'Add checkout'}], 'limits': {'perApp': 3, 'perSpace': 5},
            'nextCursor': None}

    Attributes:
        items (list[GetSpacesSpaceIdAppsAppPreviewsResponse200ItemsItem]):
        limits (GetSpacesSpaceIdAppsAppPreviewsResponse200Limits):
        next_cursor (None | str):
    """

    items: list[GetSpacesSpaceIdAppsAppPreviewsResponse200ItemsItem]
    limits: GetSpacesSpaceIdAppsAppPreviewsResponse200Limits
    next_cursor: None | str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        items = []
        for items_item_data in self.items:
            items_item = items_item_data.to_dict()
            items.append(items_item)

        limits = self.limits.to_dict()

        next_cursor: None | str
        next_cursor = self.next_cursor

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "items": items,
                "limits": limits,
                "nextCursor": next_cursor,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.get_spaces_space_id_apps_app_previews_response_200_items_item import (
            GetSpacesSpaceIdAppsAppPreviewsResponse200ItemsItem,
        )
        from ..models.get_spaces_space_id_apps_app_previews_response_200_limits import (
            GetSpacesSpaceIdAppsAppPreviewsResponse200Limits,
        )

        d = dict(src_dict)
        items = []
        _items = d.pop("items")
        for items_item_data in _items:
            items_item = GetSpacesSpaceIdAppsAppPreviewsResponse200ItemsItem.from_dict(
                items_item_data
            )

            items.append(items_item)

        limits = GetSpacesSpaceIdAppsAppPreviewsResponse200Limits.from_dict(
            d.pop("limits")
        )

        def _parse_next_cursor(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        next_cursor = _parse_next_cursor(d.pop("nextCursor"))

        get_spaces_space_id_apps_app_previews_response_200 = cls(
            items=items,
            limits=limits,
            next_cursor=next_cursor,
        )

        get_spaces_space_id_apps_app_previews_response_200.additional_properties = d
        return get_spaces_space_id_apps_app_previews_response_200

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
