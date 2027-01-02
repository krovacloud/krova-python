from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.webhook import Webhook


T = TypeVar("T", bound="GetSpacesSpaceIdWebhooksEndpointIdResponse200")


@_attrs_define
class GetSpacesSpaceIdWebhooksEndpointIdResponse200:
    """
    Attributes:
        webhook (Webhook):  Example: {'createdAt': '2026-01-01T00:00:00Z', 'description': 'App and deploy events',
            'enabled': True, 'events': ['app.created', 'deployment.succeeded'], 'id': 'b9r4ed7m1xwk0zsa6jqhnc2f',
            'updatedAt': '2026-01-01T00:00:00Z', 'url': 'https://example.com/hooks/krova'}.
    """

    webhook: Webhook
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        webhook = self.webhook.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "webhook": webhook,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.webhook import Webhook

        d = dict(src_dict)
        webhook = Webhook.from_dict(d.pop("webhook"))

        get_spaces_space_id_webhooks_endpoint_id_response_200 = cls(
            webhook=webhook,
        )

        get_spaces_space_id_webhooks_endpoint_id_response_200.additional_properties = d
        return get_spaces_space_id_webhooks_endpoint_id_response_200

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
