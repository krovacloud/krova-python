from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from dateutil.parser import isoparse

T = TypeVar(
    "T", bound="GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewLinkType0"
)


@_attrs_define
class GetSpacesSpaceIdAppsPreviewsPreviewIdResponse200PreviewLinkType0:
    """
    Attributes:
        expires_at (datetime.datetime):
        id (str):
        state (str):
        updated_at (datetime.datetime):
    """

    expires_at: datetime.datetime
    id: str
    state: str
    updated_at: datetime.datetime

    def to_dict(self) -> dict[str, Any]:
        expires_at = self.expires_at.isoformat()

        id = self.id

        state = self.state

        updated_at = self.updated_at.isoformat()

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "expiresAt": expires_at,
                "id": id,
                "state": state,
                "updatedAt": updated_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        expires_at = isoparse(d.pop("expiresAt"))

        id = d.pop("id")

        state = d.pop("state")

        updated_at = isoparse(d.pop("updatedAt"))

        get_spaces_space_id_apps_previews_preview_id_response_200_preview_link_type_0 = cls(
            expires_at=expires_at,
            id=id,
            state=state,
            updated_at=updated_at,
        )

        return get_spaces_space_id_apps_previews_preview_id_response_200_preview_link_type_0
