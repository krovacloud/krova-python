from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.preview import Preview


T = TypeVar("T", bound="PostSpacesSpaceIdCubesCubeIdPreviewsResponse202")


@_attrs_define
class PostSpacesSpaceIdCubesCubeIdPreviewsResponse202:
    """
    Attributes:
        link (None | str): The private link, with its token. Shown once. Open it in a browser once `preview.status` is
            `ready`. On a replay of an idempotent request it is `null`: the link was in the first response and is never
            stored. Example:
            https://3000-abcdefghijklmnopqrst.s03.2sc.dev/?krova_token=Zm9vYmFyYmF6cXV4Zm9vYmFyYmF6cXV4Zm9vYmFyYmE.
        preview (Preview): A private preview link of a Cube port. The link itself (hostname plus a secret token) is
            returned once, by the create call, and never again: a preview read shows the hostname and the state but cannot
            show the token. Anyone who holds the link can open the port until the preview expires or is revoked. Example:
            {'createdAt': '2026-01-01T00:00:00Z', 'cubeId': 'tz4a98xxat96iws9zmbrgj3a', 'endReason': None, 'endedAt': None,
            'expiresAt': '2026-01-01T01:00:00Z', 'hostname': '3000-abcdefghijklmnopqrst.s03.2sc.dev', 'id':
            'k2m8x5ytq1wz7vbe0pcj4nra', 'mode': 'view', 'port': 3000, 'readyAt': '2026-01-01T00:00:20Z', 'status': 'ready'}.
        link_shown_once (bool | Unset): Present and `true` only on a replay of an idempotent request: the link was
            already shown, and is not shown again. Revoke the preview and create another if it was lost. Example: True.
    """

    link: None | str
    preview: Preview
    link_shown_once: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        link: None | str
        link = self.link

        preview = self.preview.to_dict()

        link_shown_once = self.link_shown_once

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "link": link,
                "preview": preview,
            }
        )
        if link_shown_once is not UNSET:
            field_dict["linkShownOnce"] = link_shown_once

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.preview import Preview

        d = dict(src_dict)

        def _parse_link(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        link = _parse_link(d.pop("link"))

        preview = Preview.from_dict(d.pop("preview"))

        link_shown_once = d.pop("linkShownOnce", UNSET)

        post_spaces_space_id_cubes_cube_id_previews_response_202 = cls(
            link=link,
            preview=preview,
            link_shown_once=link_shown_once,
        )

        post_spaces_space_id_cubes_cube_id_previews_response_202.additional_properties = d
        return post_spaces_space_id_cubes_cube_id_previews_response_202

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
