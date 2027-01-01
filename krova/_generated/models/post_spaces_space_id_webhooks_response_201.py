from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.webhook_with_secret import WebhookWithSecret


T = TypeVar("T", bound="PostSpacesSpaceIdWebhooksResponse201")


@_attrs_define
class PostSpacesSpaceIdWebhooksResponse201:
    """
    Attributes:
        webhook (WebhookWithSecret):  Example: {'createdAt': '2026-01-01T00:00:00Z', 'description': 'App and deploy
            events', 'enabled': True, 'events': ['app.created', 'deployment.succeeded'], 'id': 'b9r4ed7m1xwk0zsa6jqhnc2f',
            'secret': '0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef', 'updatedAt':
            '2026-01-01T00:00:00Z', 'url': 'https://example.com/hooks/krova'}.
    """

    webhook: WebhookWithSecret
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
        from ..models.webhook_with_secret import WebhookWithSecret

        d = dict(src_dict)
        webhook = WebhookWithSecret.from_dict(d.pop("webhook"))

        post_spaces_space_id_webhooks_response_201 = cls(
            webhook=webhook,
        )

        post_spaces_space_id_webhooks_response_201.additional_properties = d
        return post_spaces_space_id_webhooks_response_201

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
