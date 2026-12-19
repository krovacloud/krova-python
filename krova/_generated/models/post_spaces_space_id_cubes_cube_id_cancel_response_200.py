from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

if TYPE_CHECKING:
    from ..models.cube import Cube


T = TypeVar("T", bound="PostSpacesSpaceIdCubesCubeIdCancelResponse200")


@_attrs_define
class PostSpacesSpaceIdCubesCubeIdCancelResponse200:
    """
    Attributes:
        success (bool):
        cancel_at (datetime.datetime): When the Cube is deleted: the end of the month it already paid for.
        keep_backup (bool): Whether a backup of the Cube's disk is kept at deletion.
        cube (Cube | None): The Cube as `GET` returns it. `null` only when the change was queued but the Cube could not
            be read back a moment later; the change is not undone, so read it with `GET`.
    """

    success: bool
    cancel_at: datetime.datetime
    keep_backup: bool
    cube: Cube | None
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.cube import Cube

        success = self.success

        cancel_at = self.cancel_at.isoformat()

        keep_backup = self.keep_backup

        cube: dict[str, Any] | None
        if isinstance(self.cube, Cube):
            cube = self.cube.to_dict()
        else:
            cube = self.cube

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "success": success,
                "cancelAt": cancel_at,
                "keepBackup": keep_backup,
                "cube": cube,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.cube import Cube

        d = dict(src_dict)
        success = d.pop("success")

        cancel_at = isoparse(d.pop("cancelAt"))

        keep_backup = d.pop("keepBackup")

        def _parse_cube(data: object) -> Cube | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                cube_type_1 = Cube.from_dict(data)

                return cube_type_1
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(Cube | None, data)

        cube = _parse_cube(d.pop("cube"))

        post_spaces_space_id_cubes_cube_id_cancel_response_200 = cls(
            success=success,
            cancel_at=cancel_at,
            keep_backup=keep_backup,
            cube=cube,
        )

        post_spaces_space_id_cubes_cube_id_cancel_response_200.additional_properties = d
        return post_spaces_space_id_cubes_cube_id_cancel_response_200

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
