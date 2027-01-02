from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.patch_spaces_space_id_apps_app_body_compose_type_1_gateway import (
        PatchSpacesSpaceIdAppsAppBodyComposeType1Gateway,
    )


T = TypeVar("T", bound="PatchSpacesSpaceIdAppsAppBodyComposeType1")


@_attrs_define
class PatchSpacesSpaceIdAppsAppBodyComposeType1:
    """
    Attributes:
        gateway (PatchSpacesSpaceIdAppsAppBodyComposeType1Gateway | Unset):
        yaml (str | Unset):
    """

    gateway: PatchSpacesSpaceIdAppsAppBodyComposeType1Gateway | Unset = UNSET
    yaml: str | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        gateway: dict[str, Any] | Unset = UNSET
        if not isinstance(self.gateway, Unset):
            gateway = self.gateway.to_dict()

        yaml = self.yaml

        field_dict: dict[str, Any] = {}

        field_dict.update({})
        if gateway is not UNSET:
            field_dict["gateway"] = gateway
        if yaml is not UNSET:
            field_dict["yaml"] = yaml

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.patch_spaces_space_id_apps_app_body_compose_type_1_gateway import (
            PatchSpacesSpaceIdAppsAppBodyComposeType1Gateway,
        )

        d = dict(src_dict)
        _gateway = d.pop("gateway", UNSET)
        gateway: PatchSpacesSpaceIdAppsAppBodyComposeType1Gateway | Unset
        if isinstance(_gateway, Unset):
            gateway = UNSET
        else:
            gateway = PatchSpacesSpaceIdAppsAppBodyComposeType1Gateway.from_dict(
                _gateway
            )

        yaml = d.pop("yaml", UNSET)

        patch_spaces_space_id_apps_app_body_compose_type_1 = cls(
            gateway=gateway,
            yaml=yaml,
        )

        return patch_spaces_space_id_apps_app_body_compose_type_1
