from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.post_spaces_space_id_cubes_cube_id_previews_body_mode import (
    PostSpacesSpaceIdCubesCubeIdPreviewsBodyMode,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="PostSpacesSpaceIdCubesCubeIdPreviewsBody")


@_attrs_define
class PostSpacesSpaceIdCubesCubeIdPreviewsBody:
    """
    Attributes:
        port (int): The Cube port the link opens.
        mode (PostSpacesSpaceIdCubesCubeIdPreviewsBodyMode | Unset): Metadata shown with the preview. Defaults to
            `view`.
        ttl_seconds (int | Unset): How long the link lasts. Defaults to 3600 (one hour); the longest is 7 days.
    """

    port: int
    mode: PostSpacesSpaceIdCubesCubeIdPreviewsBodyMode | Unset = UNSET
    ttl_seconds: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        port = self.port

        mode: str | Unset = UNSET
        if not isinstance(self.mode, Unset):
            mode = self.mode.value

        ttl_seconds = self.ttl_seconds

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "port": port,
            }
        )
        if mode is not UNSET:
            field_dict["mode"] = mode
        if ttl_seconds is not UNSET:
            field_dict["ttlSeconds"] = ttl_seconds

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        port = d.pop("port")

        _mode = d.pop("mode", UNSET)
        mode: PostSpacesSpaceIdCubesCubeIdPreviewsBodyMode | Unset
        if isinstance(_mode, Unset):
            mode = UNSET
        else:
            mode = PostSpacesSpaceIdCubesCubeIdPreviewsBodyMode(_mode)

        ttl_seconds = d.pop("ttlSeconds", UNSET)

        post_spaces_space_id_cubes_cube_id_previews_body = cls(
            port=port,
            mode=mode,
            ttl_seconds=ttl_seconds,
        )

        post_spaces_space_id_cubes_cube_id_previews_body.additional_properties = d
        return post_spaces_space_id_cubes_cube_id_previews_body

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
