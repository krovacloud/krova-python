from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="SnapshotLabels")


@_attrs_define
class SnapshotLabels:
    """Labels on the snapshot: key and value pairs you choose, `{}` when it has none. They follow the same rules as Cube
    labels (at most 32, keys lowercase, values up to 63 characters, keys starting with `krova.` reserved). Find
    templates by label with GET /spaces/{spaceId}/templates?label=key=value. Replace the set with PATCH
    .../snapshots/{snapshotId}.

    """

    additional_properties: dict[str, str] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        snapshot_labels = cls()

        snapshot_labels.additional_properties = d
        return snapshot_labels

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> str:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: str) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
