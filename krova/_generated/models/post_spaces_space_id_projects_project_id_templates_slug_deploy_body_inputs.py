from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar(
    "T", bound="PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBodyInputs"
)


@_attrs_define
class PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBodyInputs:
    """Template input values by key. Secret values are encrypted and never echoed."""

    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        post_spaces_space_id_projects_project_id_templates_slug_deploy_body_inputs = (
            cls()
        )

        post_spaces_space_id_projects_project_id_templates_slug_deploy_body_inputs.additional_properties = d
        return (
            post_spaces_space_id_projects_project_id_templates_slug_deploy_body_inputs
        )

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
