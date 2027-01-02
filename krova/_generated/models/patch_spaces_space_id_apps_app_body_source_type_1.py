from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

from ..models.patch_spaces_space_id_apps_app_body_source_type_1_type import (
    PatchSpacesSpaceIdAppsAppBodySourceType1Type,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.patch_spaces_space_id_apps_app_body_source_type_1_build import (
        PatchSpacesSpaceIdAppsAppBodySourceType1Build,
    )


T = TypeVar("T", bound="PatchSpacesSpaceIdAppsAppBodySourceType1")


@_attrs_define
class PatchSpacesSpaceIdAppsAppBodySourceType1:
    """
    Attributes:
        archive_key (str): Storage key of the uploaded archive. No public v1 presign route exists; the console upload
            flow writes the object and returns this key.
        bytes_ (int): Declared archive size in bytes, up to 100 MiB; verified against the stored object.
        filename (str):
        sha256 (str): Lowercase hex SHA-256 of the uploaded archive.
        type_ (PatchSpacesSpaceIdAppsAppBodySourceType1Type):
        build (PatchSpacesSpaceIdAppsAppBodySourceType1Build | Unset): Builder settings as for a git source; defaults to
            nixpacks.
        content_type (str | Unset):
    """

    archive_key: str
    bytes_: int
    filename: str
    sha256: str
    type_: PatchSpacesSpaceIdAppsAppBodySourceType1Type
    build: PatchSpacesSpaceIdAppsAppBodySourceType1Build | Unset = UNSET
    content_type: str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        archive_key = self.archive_key

        bytes_ = self.bytes_

        filename = self.filename

        sha256 = self.sha256

        type_ = self.type_.value

        build: dict[str, Any] | Unset = UNSET
        if not isinstance(self.build, Unset):
            build = self.build.to_dict()

        content_type = self.content_type

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "archiveKey": archive_key,
                "bytes": bytes_,
                "filename": filename,
                "sha256": sha256,
                "type": type_,
            }
        )
        if build is not UNSET:
            field_dict["build"] = build
        if content_type is not UNSET:
            field_dict["contentType"] = content_type

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.patch_spaces_space_id_apps_app_body_source_type_1_build import (
            PatchSpacesSpaceIdAppsAppBodySourceType1Build,
        )

        d = dict(src_dict)
        archive_key = d.pop("archiveKey")

        bytes_ = d.pop("bytes")

        filename = d.pop("filename")

        sha256 = d.pop("sha256")

        type_ = PatchSpacesSpaceIdAppsAppBodySourceType1Type(d.pop("type"))

        _build = d.pop("build", UNSET)
        build: PatchSpacesSpaceIdAppsAppBodySourceType1Build | Unset
        if isinstance(_build, Unset):
            build = UNSET
        else:
            build = PatchSpacesSpaceIdAppsAppBodySourceType1Build.from_dict(_build)

        content_type = d.pop("contentType", UNSET)

        patch_spaces_space_id_apps_app_body_source_type_1 = cls(
            archive_key=archive_key,
            bytes_=bytes_,
            filename=filename,
            sha256=sha256,
            type_=type_,
            build=build,
            content_type=content_type,
        )

        return patch_spaces_space_id_apps_app_body_source_type_1
