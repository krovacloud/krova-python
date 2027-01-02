from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define

from ..models.post_spaces_space_id_apps_app_previews_body_ref_type import (
    PostSpacesSpaceIdAppsAppPreviewsBodyRefType,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="PostSpacesSpaceIdAppsAppPreviewsBody")


@_attrs_define
class PostSpacesSpaceIdAppsAppPreviewsBody:
    """
    Attributes:
        ref (str): Branch name, tag name, 40-hex commit SHA, positive pull request number or image tag according to
            refType.
        commit_sha (str | Unset): Optional 40-hex head SHA for a pull request preview only.
        deploy (bool | Unset):  Default: True.
        env (Any | Unset): Per-preview environment overrides: set/unset keys, secret and scope flags. Values are write-
            only and never returned; only key names and flags appear in responses and audit.
        port (int | Unset):
        ref_type (PostSpacesSpaceIdAppsAppPreviewsBodyRefType | Unset): Preview source type: branch (default), tag,
            commit, image tag or pull request. Git types need a Git base app; image needs a Docker-image base app. Default:
            PostSpacesSpaceIdAppsAppPreviewsBodyRefType.BRANCH.
        ttl_seconds (int | Unset): Preview lifetime in seconds (5 minutes to 7 days); defaults to the app's preview
            setting or 24 hours.
    """

    ref: str
    commit_sha: str | Unset = UNSET
    deploy: bool | Unset = True
    env: Any | Unset = UNSET
    port: int | Unset = UNSET
    ref_type: PostSpacesSpaceIdAppsAppPreviewsBodyRefType | Unset = (
        PostSpacesSpaceIdAppsAppPreviewsBodyRefType.BRANCH
    )
    ttl_seconds: int | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        ref = self.ref

        commit_sha = self.commit_sha

        deploy = self.deploy

        env = self.env

        port = self.port

        ref_type: str | Unset = UNSET
        if not isinstance(self.ref_type, Unset):
            ref_type = self.ref_type.value

        ttl_seconds = self.ttl_seconds

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "ref": ref,
            }
        )
        if commit_sha is not UNSET:
            field_dict["commitSha"] = commit_sha
        if deploy is not UNSET:
            field_dict["deploy"] = deploy
        if env is not UNSET:
            field_dict["env"] = env
        if port is not UNSET:
            field_dict["port"] = port
        if ref_type is not UNSET:
            field_dict["refType"] = ref_type
        if ttl_seconds is not UNSET:
            field_dict["ttlSeconds"] = ttl_seconds

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        ref = d.pop("ref")

        commit_sha = d.pop("commitSha", UNSET)

        deploy = d.pop("deploy", UNSET)

        env = d.pop("env", UNSET)

        port = d.pop("port", UNSET)

        _ref_type = d.pop("refType", UNSET)
        ref_type: PostSpacesSpaceIdAppsAppPreviewsBodyRefType | Unset
        if isinstance(_ref_type, Unset):
            ref_type = UNSET
        else:
            ref_type = PostSpacesSpaceIdAppsAppPreviewsBodyRefType(_ref_type)

        ttl_seconds = d.pop("ttlSeconds", UNSET)

        post_spaces_space_id_apps_app_previews_body = cls(
            ref=ref,
            commit_sha=commit_sha,
            deploy=deploy,
            env=env,
            port=port,
            ref_type=ref_type,
            ttl_seconds=ttl_seconds,
        )

        return post_spaces_space_id_apps_app_previews_body
