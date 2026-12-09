from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.patch_spaces_space_id_cubes_cube_id_snapshots_snapshot_id_body_labels import (
        PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBodyLabels,
    )


T = TypeVar("T", bound="PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody")


@_attrs_define
class PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody:
    """
    Attributes:
        is_template (bool | Unset): True to mark the snapshot as a template, false to clear the mark. Anything other
            than a boolean is a 400.
        labels (PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBodyLabels | Unset): The snapshot's labels, replacing
            the whole set; `{}` clears them. At most 32 pairs, lowercase keys, values up to 63 characters, no key starting
            with `krova.`. Anything else is a 400.
    """

    is_template: bool | Unset = UNSET
    labels: PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBodyLabels | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        is_template = self.is_template

        labels: dict[str, Any] | Unset = UNSET
        if not isinstance(self.labels, Unset):
            labels = self.labels.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if is_template is not UNSET:
            field_dict["isTemplate"] = is_template
        if labels is not UNSET:
            field_dict["labels"] = labels

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.patch_spaces_space_id_cubes_cube_id_snapshots_snapshot_id_body_labels import (
            PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBodyLabels,
        )

        d = dict(src_dict)
        is_template = d.pop("isTemplate", UNSET)

        _labels = d.pop("labels", UNSET)
        labels: PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBodyLabels | Unset
        if isinstance(_labels, Unset):
            labels = UNSET
        else:
            labels = (
                PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBodyLabels.from_dict(
                    _labels
                )
            )

        patch_spaces_space_id_cubes_cube_id_snapshots_snapshot_id_body = cls(
            is_template=is_template,
            labels=labels,
        )

        patch_spaces_space_id_cubes_cube_id_snapshots_snapshot_id_body.additional_properties = d
        return patch_spaces_space_id_cubes_cube_id_snapshots_snapshot_id_body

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
