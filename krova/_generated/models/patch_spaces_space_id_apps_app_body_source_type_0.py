from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

from ..models.patch_spaces_space_id_apps_app_body_source_type_0_type import (
    PatchSpacesSpaceIdAppsAppBodySourceType0Type,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.patch_spaces_space_id_apps_app_body_source_type_0_build import (
        PatchSpacesSpaceIdAppsAppBodySourceType0Build,
    )


T = TypeVar("T", bound="PatchSpacesSpaceIdAppsAppBodySourceType0")


@_attrs_define
class PatchSpacesSpaceIdAppsAppBodySourceType0:
    """
    Attributes:
        owner (str):
        provider (str):
        ref (str):
        repo (str):
        type_ (PatchSpacesSpaceIdAppsAppBodySourceType0Type):
        build (PatchSpacesSpaceIdAppsAppBodySourceType0Build | Unset): Builder settings: type (nixpacks, dockerfile,
            static, railpack or buildpacks), paths, publish directory, build args, secrets and timeout.
    """

    owner: str
    provider: str
    ref: str
    repo: str
    type_: PatchSpacesSpaceIdAppsAppBodySourceType0Type
    build: PatchSpacesSpaceIdAppsAppBodySourceType0Build | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        owner = self.owner

        provider = self.provider

        ref = self.ref

        repo = self.repo

        type_ = self.type_.value

        build: dict[str, Any] | Unset = UNSET
        if not isinstance(self.build, Unset):
            build = self.build.to_dict()

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "owner": owner,
                "provider": provider,
                "ref": ref,
                "repo": repo,
                "type": type_,
            }
        )
        if build is not UNSET:
            field_dict["build"] = build

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.patch_spaces_space_id_apps_app_body_source_type_0_build import (
            PatchSpacesSpaceIdAppsAppBodySourceType0Build,
        )

        d = dict(src_dict)
        owner = d.pop("owner")

        provider = d.pop("provider")

        ref = d.pop("ref")

        repo = d.pop("repo")

        type_ = PatchSpacesSpaceIdAppsAppBodySourceType0Type(d.pop("type"))

        _build = d.pop("build", UNSET)
        build: PatchSpacesSpaceIdAppsAppBodySourceType0Build | Unset
        if isinstance(_build, Unset):
            build = UNSET
        else:
            build = PatchSpacesSpaceIdAppsAppBodySourceType0Build.from_dict(_build)

        patch_spaces_space_id_apps_app_body_source_type_0 = cls(
            owner=owner,
            provider=provider,
            ref=ref,
            repo=repo,
            type_=type_,
            build=build,
        )

        return patch_spaces_space_id_apps_app_body_source_type_0
