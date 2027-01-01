from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.post_spaces_space_id_apps_body_compose_type_1_gateway import (
        PostSpacesSpaceIdAppsBodyComposeType1Gateway,
    )


T = TypeVar("T", bound="PostSpacesSpaceIdAppsBodyComposeType1")


@_attrs_define
class PostSpacesSpaceIdAppsBodyComposeType1:
    """
    Attributes:
        gateway (PostSpacesSpaceIdAppsBodyComposeType1Gateway | Unset):
        yaml (str | Unset):
    """

    gateway: PostSpacesSpaceIdAppsBodyComposeType1Gateway | Unset = UNSET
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
        from ..models.post_spaces_space_id_apps_body_compose_type_1_gateway import (
            PostSpacesSpaceIdAppsBodyComposeType1Gateway,
        )

        d = dict(src_dict)
        _gateway = d.pop("gateway", UNSET)
        gateway: PostSpacesSpaceIdAppsBodyComposeType1Gateway | Unset
        if isinstance(_gateway, Unset):
            gateway = UNSET
        else:
            gateway = PostSpacesSpaceIdAppsBodyComposeType1Gateway.from_dict(_gateway)

        yaml = d.pop("yaml", UNSET)

        post_spaces_space_id_apps_body_compose_type_1 = cls(
            gateway=gateway,
            yaml=yaml,
        )

        return post_spaces_space_id_apps_body_compose_type_1
