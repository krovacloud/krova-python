from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.preview import Preview


T = TypeVar("T", bound="DeleteSpacesSpaceIdCubesCubeIdPreviewsPreviewIdResponse202")


@_attrs_define
class DeleteSpacesSpaceIdCubesCubeIdPreviewsPreviewIdResponse202:
    """
    Attributes:
        preview (Preview): A private preview link of a Cube port. The link itself (hostname plus a secret token) is
            returned once, by the create call, and never again: a preview read shows the hostname and the state but cannot
            show the token. Anyone who holds the link can open the port until the preview expires or is revoked. Example:
            {'id': 'k2m8x5ytq1wz7vbe0pcj4nra', 'cubeId': 'tz4a98xxat96iws9zmbrgj3a', 'port': 3000, 'mode': 'view', 'status':
            'ready', 'hostname': '3000-abcdefghijklmnopqrst.s03.2sc.dev', 'expiresAt': '2026-01-01T01:00:00Z', 'createdAt':
            '2026-01-01T00:00:00Z', 'readyAt': '2026-01-01T00:00:20Z', 'endedAt': None, 'endReason': None}.
    """

    preview: Preview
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
        from ..models.preview import Preview

        d = dict(src_dict)
        preview = Preview.from_dict(d.pop("preview"))

        delete_spaces_space_id_cubes_cube_id_previews_preview_id_response_202 = cls(
            preview=preview,
        )

        delete_spaces_space_id_cubes_cube_id_previews_preview_id_response_202.additional_properties = d
        return delete_spaces_space_id_cubes_cube_id_previews_preview_id_response_202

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
