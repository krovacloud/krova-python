from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.post_spaces_space_id_projects_project_id_templates_slug_deploy_body_inputs import (
        PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBodyInputs,
    )


T = TypeVar("T", bound="PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBody")


@_attrs_define
class PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBody:
    """
    Attributes:
        inputs (PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBodyInputs | Unset): Template input values by key.
            Secret values are encrypted and never echoed.
        database_only (bool | Unset): Deploy only the database services of a services-kind template that also has app
            services. Requires the database subset to fit the Cube; the capacity check uses the database services' limits.
            Returns 422 `invalid_input` with reason `database_only_unavailable` when the template has no database-only
            subset.
        confirm_requires (bool | Unset): Set true after the customer confirms growing the Cube to the template's
            required resources (billed hourly above the included block). Without it, a template that needs more than the
            Cube currently has returns 409 `template_requires_capacity` with {requires, cube, shortfall, growable, options,
            estimate}.
    """

    inputs: PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBodyInputs | Unset = (
        UNSET
    )
    database_only: bool | Unset = UNSET
    confirm_requires: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        inputs: dict[str, Any] | Unset = UNSET
        if not isinstance(self.inputs, Unset):
            inputs = self.inputs.to_dict()

        database_only = self.database_only

        confirm_requires = self.confirm_requires

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if inputs is not UNSET:
            field_dict["inputs"] = inputs
        if database_only is not UNSET:
            field_dict["databaseOnly"] = database_only
        if confirm_requires is not UNSET:
            field_dict["confirmRequires"] = confirm_requires

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.post_spaces_space_id_projects_project_id_templates_slug_deploy_body_inputs import (
            PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBodyInputs,
        )

        d = dict(src_dict)
        _inputs = d.pop("inputs", UNSET)
        inputs: PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBodyInputs | Unset
        if isinstance(_inputs, Unset):
            inputs = UNSET
        else:
            inputs = PostSpacesSpaceIdProjectsProjectIdTemplatesSlugDeployBodyInputs.from_dict(
                _inputs
            )

        database_only = d.pop("databaseOnly", UNSET)

        confirm_requires = d.pop("confirmRequires", UNSET)

        post_spaces_space_id_projects_project_id_templates_slug_deploy_body = cls(
            inputs=inputs,
            database_only=database_only,
            confirm_requires=confirm_requires,
        )

        post_spaces_space_id_projects_project_id_templates_slug_deploy_body.additional_properties = d
        return post_spaces_space_id_projects_project_id_templates_slug_deploy_body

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
