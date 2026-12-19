from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="PostSpacesSpaceIdCubesCubeIdCancelBody")


@_attrs_define
class PostSpacesSpaceIdCubesCubeIdCancelBody:
    """
    Attributes:
        keep_backup (bool | Unset): Keep a backup of the Cube's disk when it is deleted at the end of the month. Refused
            with 422 `backup_not_available` when the plan keeps no backups of deleted Cubes. Default: False.
    """

    keep_backup: bool | Unset = False

    def to_dict(self) -> dict[str, Any]:
        keep_backup = self.keep_backup

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if keep_backup is not UNSET:
            field_dict["keepBackup"] = keep_backup

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        keep_backup = d.pop("keepBackup", UNSET)

        post_spaces_space_id_cubes_cube_id_cancel_body = cls(
            keep_backup=keep_backup,
        )

        return post_spaces_space_id_cubes_cube_id_cancel_body
