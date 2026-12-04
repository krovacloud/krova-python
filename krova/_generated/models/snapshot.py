from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

T = TypeVar("T", bound="Snapshot")


@_attrs_define
class Snapshot:
    """
    Example:
        {'id': 'zq1l7vb3ndm5k0cx8ahs2ypr', 'cubeId': 'tz4a98xxat96iws9zmbrgj3a', 'name': 'nightly', 'sizeBytes':
            1073741824, 'status': 'complete', 'kind': 'manual', 'createdAt': '2026-01-01T00:00:00Z'}

    Attributes:
        id (str):
        cube_id (str):
        name (str):
        size_bytes (int | None):
        status (str):
        kind (str):
        created_at (datetime.datetime):
        is_template (bool | Unset): True when the snapshot is a template: a snapshot kept for creating new Cubes from.
            Retention and automatic pruning never remove a template.
        source_cube_id (None | str | Unset): The Cube the snapshot was taken from, or null once that Cube is deleted
            (only a template outlives its Cube).
    """

    id: str
    cube_id: str
    name: str
    size_bytes: int | None
    status: str
    kind: str
    created_at: datetime.datetime
    is_template: bool | Unset = UNSET
    source_cube_id: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        cube_id = self.cube_id

        name = self.name

        size_bytes: int | None
        size_bytes = self.size_bytes

        status = self.status

        kind = self.kind

        created_at = self.created_at.isoformat()

        is_template = self.is_template

        source_cube_id: None | str | Unset
        if isinstance(self.source_cube_id, Unset):
            source_cube_id = UNSET
        else:
            source_cube_id = self.source_cube_id

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "cubeId": cube_id,
                "name": name,
                "sizeBytes": size_bytes,
                "status": status,
                "kind": kind,
                "createdAt": created_at,
            }
        )
        if is_template is not UNSET:
            field_dict["isTemplate"] = is_template
        if source_cube_id is not UNSET:
            field_dict["sourceCubeId"] = source_cube_id

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        id = d.pop("id")

        cube_id = d.pop("cubeId")

        name = d.pop("name")

        def _parse_size_bytes(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        size_bytes = _parse_size_bytes(d.pop("sizeBytes"))

        status = d.pop("status")

        kind = d.pop("kind")

        created_at = isoparse(d.pop("createdAt"))

        is_template = d.pop("isTemplate", UNSET)

        def _parse_source_cube_id(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        source_cube_id = _parse_source_cube_id(d.pop("sourceCubeId", UNSET))

        snapshot = cls(
            id=id,
            cube_id=cube_id,
            name=name,
            size_bytes=size_bytes,
            status=status,
            kind=kind,
            created_at=created_at,
            is_template=is_template,
            source_cube_id=source_cube_id,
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
