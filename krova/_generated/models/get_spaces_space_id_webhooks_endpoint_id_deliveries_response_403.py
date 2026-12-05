from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.get_spaces_space_id_webhooks_endpoint_id_deliveries_response_403_code import (
    GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403Code,
)
from ..types import UNSET, Unset

T = TypeVar("T", bound="GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403")


@_attrs_define
class GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403:
    """
    Example:
        {'error': 'Forbidden: missing permission cube.create'}

    Attributes:
        error (str):
        code (GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403Code | Unset): Present when the API key is limited
            to one Cube and the route is outside it.
    """

    error: str
    code: GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403Code | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        error = self.error

        code: str | Unset = UNSET
        if not isinstance(self.code, Unset):
            code = self.code.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "error": error,
            }
        )
        if code is not UNSET:
            field_dict["code"] = code

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        error = d.pop("error")

        _code = d.pop("code", UNSET)
        code: GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403Code | Unset
        if isinstance(_code, Unset):
            code = UNSET
        else:
            code = GetSpacesSpaceIdWebhooksEndpointIdDeliveriesResponse403Code(_code)

        get_spaces_space_id_webhooks_endpoint_id_deliveries_response_403 = cls(
            error=error,
            code=code,
        )

        get_spaces_space_id_webhooks_endpoint_id_deliveries_response_403.additional_properties = d
        return get_spaces_space_id_webhooks_endpoint_id_deliveries_response_403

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
