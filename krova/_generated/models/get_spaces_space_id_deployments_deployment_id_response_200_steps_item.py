from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.get_spaces_space_id_deployments_deployment_id_response_200_steps_item_key import (
    GetSpacesSpaceIdDeploymentsDeploymentIdResponse200StepsItemKey,
)
from ..models.get_spaces_space_id_deployments_deployment_id_response_200_steps_item_state import (
    GetSpacesSpaceIdDeploymentsDeploymentIdResponse200StepsItemState,
)

T = TypeVar("T", bound="GetSpacesSpaceIdDeploymentsDeploymentIdResponse200StepsItem")


@_attrs_define
class GetSpacesSpaceIdDeploymentsDeploymentIdResponse200StepsItem:
    """
    Attributes:
        key (GetSpacesSpaceIdDeploymentsDeploymentIdResponse200StepsItemKey):
        label (str):
        state (GetSpacesSpaceIdDeploymentsDeploymentIdResponse200StepsItemState):
    """

    key: GetSpacesSpaceIdDeploymentsDeploymentIdResponse200StepsItemKey
    label: str
    state: GetSpacesSpaceIdDeploymentsDeploymentIdResponse200StepsItemState
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        key = self.key.value

        label = self.label

        state = self.state.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "key": key,
                "label": label,
                "state": state,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        key = GetSpacesSpaceIdDeploymentsDeploymentIdResponse200StepsItemKey(
            d.pop("key")
        )

        label = d.pop("label")

        state = GetSpacesSpaceIdDeploymentsDeploymentIdResponse200StepsItemState(
            d.pop("state")
        )

        get_spaces_space_id_deployments_deployment_id_response_200_steps_item = cls(
            key=key,
            label=label,
            state=state,
        )

        get_spaces_space_id_deployments_deployment_id_response_200_steps_item.additional_properties = d
        return get_spaces_space_id_deployments_deployment_id_response_200_steps_item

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
