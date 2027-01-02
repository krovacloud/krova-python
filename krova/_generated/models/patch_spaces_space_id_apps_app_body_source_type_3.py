from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

from ..models.patch_spaces_space_id_apps_app_body_source_type_3_mode import (
    PatchSpacesSpaceIdAppsAppBodySourceType3Mode,
)
from ..models.patch_spaces_space_id_apps_app_body_source_type_3_type import (
    PatchSpacesSpaceIdAppsAppBodySourceType3Type,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.patch_spaces_space_id_apps_app_body_source_type_3_gateway import (
        PatchSpacesSpaceIdAppsAppBodySourceType3Gateway,
    )


T = TypeVar("T", bound="PatchSpacesSpaceIdAppsAppBodySourceType3")


@_attrs_define
class PatchSpacesSpaceIdAppsAppBodySourceType3:
    """
    Attributes:
        type_ (PatchSpacesSpaceIdAppsAppBodySourceType3Type):
        gateway (PatchSpacesSpaceIdAppsAppBodySourceType3Gateway | Unset): Optional gateway service and target port.
        mode (PatchSpacesSpaceIdAppsAppBodySourceType3Mode | Unset):
        owner (str | Unset):
        path (str | Unset):
        provider (str | Unset):
        ref (str | Unset):
        repo (str | Unset):
        yaml (str | Unset):
    """

    type_: PatchSpacesSpaceIdAppsAppBodySourceType3Type
    gateway: PatchSpacesSpaceIdAppsAppBodySourceType3Gateway | Unset = UNSET
    mode: PatchSpacesSpaceIdAppsAppBodySourceType3Mode | Unset = UNSET
    owner: str | Unset = UNSET
    path: str | Unset = UNSET
    provider: str | Unset = UNSET
    ref: str | Unset = UNSET
    repo: str | Unset = UNSET
    yaml: str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        type_ = self.type_.value

        gateway: dict[str, Any] | Unset = UNSET
        if not isinstance(self.gateway, Unset):
            gateway = self.gateway.to_dict()

        mode: str | Unset = UNSET
        if not isinstance(self.mode, Unset):
            mode = self.mode.value

        owner = self.owner

        path = self.path

        provider = self.provider

        ref = self.ref

        repo = self.repo

        yaml = self.yaml

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "type": type_,
            }
        )
        if gateway is not UNSET:
            field_dict["gateway"] = gateway
        if mode is not UNSET:
            field_dict["mode"] = mode
        if owner is not UNSET:
            field_dict["owner"] = owner
        if path is not UNSET:
            field_dict["path"] = path
        if provider is not UNSET:
            field_dict["provider"] = provider
        if ref is not UNSET:
            field_dict["ref"] = ref
        if repo is not UNSET:
            field_dict["repo"] = repo
        if yaml is not UNSET:
            field_dict["yaml"] = yaml

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.patch_spaces_space_id_apps_app_body_source_type_3_gateway import (
            PatchSpacesSpaceIdAppsAppBodySourceType3Gateway,
        )

        d = dict(src_dict)
        type_ = PatchSpacesSpaceIdAppsAppBodySourceType3Type(d.pop("type"))

        _gateway = d.pop("gateway", UNSET)
        gateway: PatchSpacesSpaceIdAppsAppBodySourceType3Gateway | Unset
        if isinstance(_gateway, Unset):
            gateway = UNSET
        else:
            gateway = PatchSpacesSpaceIdAppsAppBodySourceType3Gateway.from_dict(
                _gateway
            )

        _mode = d.pop("mode", UNSET)
        mode: PatchSpacesSpaceIdAppsAppBodySourceType3Mode | Unset
        if isinstance(_mode, Unset):
            mode = UNSET
        else:
            mode = PatchSpacesSpaceIdAppsAppBodySourceType3Mode(_mode)

        owner = d.pop("owner", UNSET)

        path = d.pop("path", UNSET)

        provider = d.pop("provider", UNSET)

        ref = d.pop("ref", UNSET)

        repo = d.pop("repo", UNSET)

        yaml = d.pop("yaml", UNSET)

        patch_spaces_space_id_apps_app_body_source_type_3 = cls(
            type_=type_,
            gateway=gateway,
            mode=mode,
            owner=owner,
            path=path,
            provider=provider,
            ref=ref,
            repo=repo,
            yaml=yaml,
        )

        return patch_spaces_space_id_apps_app_body_source_type_3
