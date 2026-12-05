from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="PostSpacesSpaceIdCubesCubeIdPowerOffBody")


@_attrs_define
class PostSpacesSpaceIdCubesCubeIdPowerOffBody:
    """
    Attributes:
        force (bool | Unset): Skip the graceful shutdown wait and kill the Cube's process at once. Default: False.
    """

    force: bool | Unset = False

    def to_dict(self) -> dict[str, Any]:
        force = self.force

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if force is not UNSET:
            field_dict["force"] = force

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        force = d.pop("force", UNSET)

        post_spaces_space_id_cubes_cube_id_power_off_body = cls(
            force=force,
        )

        return post_spaces_space_id_cubes_cube_id_power_off_body
