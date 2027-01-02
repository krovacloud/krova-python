from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

from ..models.post_spaces_space_id_apps_body_source_type_0_type import (
    PostSpacesSpaceIdAppsBodySourceType0Type,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.post_spaces_space_id_apps_body_source_type_0_build import (
        PostSpacesSpaceIdAppsBodySourceType0Build,
    )


T = TypeVar("T", bound="PostSpacesSpaceIdAppsBodySourceType0")


@_attrs_define
class PostSpacesSpaceIdAppsBodySourceType0:
    """
    Attributes:
        owner (str):
        provider (str):
        ref (str):
        repo (str):
        type_ (PostSpacesSpaceIdAppsBodySourceType0Type):
        build (PostSpacesSpaceIdAppsBodySourceType0Build | Unset): Builder settings: type (nixpacks, dockerfile, static,
            railpack or buildpacks), paths, publish directory, build args, secrets and timeout.
    """

    owner: str
    provider: str
    ref: str
    repo: str
    type_: PostSpacesSpaceIdAppsBodySourceType0Type
    build: PostSpacesSpaceIdAppsBodySourceType0Build | Unset = UNSET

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
        from ..models.post_spaces_space_id_apps_body_source_type_0_build import (
            PostSpacesSpaceIdAppsBodySourceType0Build,
        )

        d = dict(src_dict)
        owner = d.pop("owner")

        provider = d.pop("provider")

        ref = d.pop("ref")

        repo = d.pop("repo")

        type_ = PostSpacesSpaceIdAppsBodySourceType0Type(d.pop("type"))

        _build = d.pop("build", UNSET)
        build: PostSpacesSpaceIdAppsBodySourceType0Build | Unset
        if isinstance(_build, Unset):
            build = UNSET
        else:
            build = PostSpacesSpaceIdAppsBodySourceType0Build.from_dict(_build)

        post_spaces_space_id_apps_body_source_type_0 = cls(
            owner=owner,
            provider=provider,
            ref=ref,
            repo=repo,
            type_=type_,
            build=build,
        )

        return post_spaces_space_id_apps_body_source_type_0
