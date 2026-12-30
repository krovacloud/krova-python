from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_steps_item_key import (
    GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItemKey,
)
from ..models.get_spaces_space_id_apps_app_deployments_response_200_items_item_steps_item_state import (
    GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItemState,
)

T = TypeVar(
    "T", bound="GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItem"
)


@_attrs_define
class GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItem:
    """
    Attributes:
        key (GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItemKey):
        label (str):
        state (GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItemState):
    """

    key: GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItemKey
    label: str
    state: GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItemState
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
        key = GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItemKey(
            d.pop("key")
        )

        label = d.pop("label")

        state = GetSpacesSpaceIdAppsAppDeploymentsResponse200ItemsItemStepsItemState(
            d.pop("state")
        )

        get_spaces_space_id_apps_app_deployments_response_200_items_item_steps_item = (
            cls(
                key=key,
                label=label,
                state=state,
            )
        )

        get_spaces_space_id_apps_app_deployments_response_200_items_item_steps_item.additional_properties = d
        return (
            get_spaces_space_id_apps_app_deployments_response_200_items_item_steps_item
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
