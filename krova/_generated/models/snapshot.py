from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

if TYPE_CHECKING:
    from ..models.snapshot_labels import SnapshotLabels


T = TypeVar("T", bound="Snapshot")


@_attrs_define
class Snapshot:
    """
    Example:
        {'id': 'zq1l7vb3ndm5k0cx8ahs2ypr', 'cubeId': 'tz4a98xxat96iws9zmbrgj3a', 'sourceCubeId':
            'tz4a98xxat96iws9zmbrgj3a', 'spaceId': 'ck9w3p0n5h2rj8t4yq6dbxe7', 'name': 'nightly', 'sizeBytes': 1073741824,
            'status': 'complete', 'kind': 'manual', 'isTemplate': False, 'labels': {}, 'completedAt':
            '2026-01-01T00:00:00Z', 'createdAt': '2026-01-01T00:00:00Z'}

    Attributes:
        id (str):
        cube_id (str):
        space_id (str):
        source_cube_id (str): The Cube the snapshot was taken from. Always set, and the same as `cubeId`: a snapshot, a
            template included, is deleted with its Cube.
        name (str):
        size_bytes (int | None):
        status (str):
        kind (str):
        is_template (bool): True when the snapshot is a template: a starting point for new Cubes (send its id as
            `snapshotId` on POST /spaces/{spaceId}/cubes). Retention never removes a template. Change it with PATCH
            .../snapshots/{snapshotId}.
        labels (SnapshotLabels): Labels on the snapshot: key and value pairs you choose, `{}` when it has none. They
            follow the same rules as Cube labels (at most 32, keys lowercase, values up to 63 characters, keys starting with
            `krova.` reserved). Find templates by label with GET /spaces/{spaceId}/templates?label=key=value. Replace the
            set with PATCH .../snapshots/{snapshotId}.
        completed_at (datetime.datetime | None): When the snapshot finished, or null while it is still pending.
        created_at (datetime.datetime):
    """

    id: str
    cube_id: str
    space_id: str
    source_cube_id: str
    name: str
    size_bytes: int | None
    status: str
    kind: str
    is_template: bool
    labels: SnapshotLabels
    completed_at: datetime.datetime | None
    created_at: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        cube_id = self.cube_id

        space_id = self.space_id

        source_cube_id = self.source_cube_id

        name = self.name

        size_bytes: int | None
        size_bytes = self.size_bytes

        status = self.status

        kind = self.kind

        is_template = self.is_template

        labels = self.labels.to_dict()

        completed_at: None | str
        if isinstance(self.completed_at, datetime.datetime):
            completed_at = self.completed_at.isoformat()
        else:
            completed_at = self.completed_at

        created_at = self.created_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "cubeId": cube_id,
                "spaceId": space_id,
                "sourceCubeId": source_cube_id,
                "name": name,
                "sizeBytes": size_bytes,
                "status": status,
                "kind": kind,
                "isTemplate": is_template,
                "labels": labels,
                "completedAt": completed_at,
                "createdAt": created_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.snapshot_labels import SnapshotLabels

        d = dict(src_dict)
        id = d.pop("id")

        cube_id = d.pop("cubeId")

        space_id = d.pop("spaceId")

        source_cube_id = d.pop("sourceCubeId")

        name = d.pop("name")

        def _parse_size_bytes(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        size_bytes = _parse_size_bytes(d.pop("sizeBytes"))

        status = d.pop("status")

        kind = d.pop("kind")

        is_template = d.pop("isTemplate")

        labels = SnapshotLabels.from_dict(d.pop("labels"))

        def _parse_completed_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                completed_at_type_0 = isoparse(data)

                return completed_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        completed_at = _parse_completed_at(d.pop("completedAt"))

        created_at = isoparse(d.pop("createdAt"))

        snapshot = cls(
            id=id,
            cube_id=cube_id,
            space_id=space_id,
            source_cube_id=source_cube_id,
            name=name,
            size_bytes=size_bytes,
            status=status,
            kind=kind,
            is_template=is_template,
            labels=labels,
            completed_at=completed_at,
            created_at=created_at,
        )

        snapshot.additional_properties = d
        return snapshot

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
