from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.pagination import Pagination
    from ..models.webhook import Webhook


T = TypeVar("T", bound="GetSpacesSpaceIdWebhooksResponse200")


@_attrs_define
class GetSpacesSpaceIdWebhooksResponse200:
    """
    Attributes:
        pagination (Pagination):  Example: {'limit': 10, 'page': 1, 'total': 1, 'totalPages': 1}.
        webhooks (list[Webhook]):
    """

    pagination: Pagination
    webhooks: list[Webhook]
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        pagination = self.pagination.to_dict()

        webhooks = []
        for webhooks_item_data in self.webhooks:
            webhooks_item = webhooks_item_data.to_dict()
            webhooks.append(webhooks_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "pagination": pagination,
                "webhooks": webhooks,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.pagination import Pagination
        from ..models.webhook import Webhook

        d = dict(src_dict)
        pagination = Pagination.from_dict(d.pop("pagination"))

        webhooks = []
        _webhooks = d.pop("webhooks")
        for webhooks_item_data in _webhooks:
            webhooks_item = Webhook.from_dict(webhooks_item_data)

            webhooks.append(webhooks_item)

        get_spaces_space_id_webhooks_response_200 = cls(
            pagination=pagination,
            webhooks=webhooks,
        )

        get_spaces_space_id_webhooks_response_200.additional_properties = d
        return get_spaces_space_id_webhooks_response_200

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
