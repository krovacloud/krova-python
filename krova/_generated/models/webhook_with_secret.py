from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

T = TypeVar("T", bound="WebhookWithSecret")


@_attrs_define
class WebhookWithSecret:
    """
    Example:
        {'createdAt': '2026-01-01T00:00:00Z', 'description': 'App and deploy events', 'enabled': True, 'events':
            ['app.created', 'deployment.succeeded'], 'id': 'b9r4ed7m1xwk0zsa6jqhnc2f', 'secret':
            '0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef', 'updatedAt': '2026-01-01T00:00:00Z', 'url':
            'https://example.com/hooks/krova'}

    Attributes:
        created_at (datetime.datetime):
        description (None | str):
        enabled (bool):
        events (list[str]):
        id (str):
        secret (str): The signing secret, 64 hex characters. Returned only by this response: store it now, it is never
            shown again.
        updated_at (datetime.datetime):
        url (str):
    """

    created_at: datetime.datetime
    description: None | str
    enabled: bool
    events: list[str]
    id: str
    secret: str
    updated_at: datetime.datetime
    url: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        created_at = self.created_at.isoformat()

        description: None | str
        description = self.description

        enabled = self.enabled

        events = self.events

        id = self.id

        secret = self.secret

        updated_at = self.updated_at.isoformat()

        url = self.url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "createdAt": created_at,
                "description": description,
                "enabled": enabled,
                "events": events,
                "id": id,
                "secret": secret,
                "updatedAt": updated_at,
                "url": url,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        created_at = isoparse(d.pop("createdAt"))

        def _parse_description(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        description = _parse_description(d.pop("description"))

        enabled = d.pop("enabled")

        events = cast(list[str], d.pop("events"))

        id = d.pop("id")

        secret = d.pop("secret")

        updated_at = isoparse(d.pop("updatedAt"))

        url = d.pop("url")

        webhook_with_secret = cls(
            created_at=created_at,
            description=description,
            enabled=enabled,
            events=events,
            id=id,
            secret=secret,
            updated_at=updated_at,
            url=url,
        )

        webhook_with_secret.additional_properties = d
        return webhook_with_secret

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
