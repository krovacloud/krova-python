from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.snapshot import Snapshot


T = TypeVar("T", bound="PostSpacesSpaceIdCubesCubeIdSnapshotsResponse201")


@_attrs_define
class PostSpacesSpaceIdCubesCubeIdSnapshotsResponse201:
    """
    Attributes:
        snapshot (Snapshot):  Example: {'id': 'zq1l7vb3ndm5k0cx8ahs2ypr', 'cubeId': 'tz4a98xxat96iws9zmbrgj3a',
            'sourceCubeId': 'tz4a98xxat96iws9zmbrgj3a', 'spaceId': 'ck9w3p0n5h2rj8t4yq6dbxe7', 'name': 'nightly',
            'sizeBytes': 1073741824, 'status': 'complete', 'kind': 'manual', 'isTemplate': False, 'labels': {},
            'completedAt': '2026-01-01T00:00:00Z', 'createdAt': '2026-01-01T00:00:00Z'}.
    """

    snapshot: Snapshot
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        snapshot = self.snapshot.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "snapshot": snapshot,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.snapshot import Snapshot

        d = dict(src_dict)
        snapshot = Snapshot.from_dict(d.pop("snapshot"))

        post_spaces_space_id_cubes_cube_id_snapshots_response_201 = cls(
            snapshot=snapshot,
        )

        post_spaces_space_id_cubes_cube_id_snapshots_response_201.additional_properties = d
        return post_spaces_space_id_cubes_cube_id_snapshots_response_201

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
