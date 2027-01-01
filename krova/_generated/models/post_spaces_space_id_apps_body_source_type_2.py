from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

from ..models.post_spaces_space_id_apps_body_source_type_2_type import (
    PostSpacesSpaceIdAppsBodySourceType2Type,
)

T = TypeVar("T", bound="PostSpacesSpaceIdAppsBodySourceType2")


@_attrs_define
class PostSpacesSpaceIdAppsBodySourceType2:
    """
    Attributes:
        image (str):
        type_ (PostSpacesSpaceIdAppsBodySourceType2Type):
    """

    image: str
    type_: PostSpacesSpaceIdAppsBodySourceType2Type

    def to_dict(self) -> dict[str, Any]:
        image = self.image

        type_ = self.type_.value

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "image": image,
                "type": type_,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        image = d.pop("image")

        type_ = PostSpacesSpaceIdAppsBodySourceType2Type(d.pop("type"))

        post_spaces_space_id_apps_body_source_type_2 = cls(
            image=image,
            type_=type_,
        )

        return post_spaces_space_id_apps_body_source_type_2
