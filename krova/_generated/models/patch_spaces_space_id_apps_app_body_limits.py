from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="PatchSpacesSpaceIdAppsAppBodyLimits")


@_attrs_define
class PatchSpacesSpaceIdAppsAppBodyLimits:
    """
    Attributes:
        disk_gb (int | Unset): Per-workspace disk ceiling is 500 GB (hard maximum), shared by rootfs and data disk.
        ram_mb (int | Unset):
        vcpu (float | Unset):
    """

    disk_gb: int | Unset = UNSET
    ram_mb: int | Unset = UNSET
    vcpu: float | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        disk_gb = self.disk_gb

        ram_mb = self.ram_mb

        vcpu = self.vcpu

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if disk_gb is not UNSET:
            field_dict["diskGb"] = disk_gb
        if ram_mb is not UNSET:
            field_dict["ramMb"] = ram_mb
        if vcpu is not UNSET:
            field_dict["vcpu"] = vcpu

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        disk_gb = d.pop("diskGb", UNSET)

        ram_mb = d.pop("ramMb", UNSET)

        vcpu = d.pop("vcpu", UNSET)

        patch_spaces_space_id_apps_app_body_limits = cls(
            disk_gb=disk_gb,
            ram_mb=ram_mb,
            vcpu=vcpu,
        )

        return patch_spaces_space_id_apps_app_body_limits
