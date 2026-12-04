from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="PostAuthCliPollResponse200")


@_attrs_define
class PostAuthCliPollResponse200:
    """
    Attributes:
        api_key (str): The full API key. Shown once and never returned again — store it securely. Example:
            kro_vT8mQ2xLr5ZcHn0aWd7Ye3JbGf9SiUk6OqA1zRp4NhX.
        space_id (str): The Space the key is scoped to. Example: ck9w3p0n5h2rj8t4yq6dbxe7.
    """

    api_key: str
    space_id: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        api_key = self.api_key

        space_id = self.space_id

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "apiKey": api_key,
                "spaceId": space_id,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        api_key = d.pop("apiKey")

        space_id = d.pop("spaceId")

        post_auth_cli_poll_response_200 = cls(
            api_key=api_key,
            space_id=space_id,
        )

        post_auth_cli_poll_response_200.additional_properties = d
        return post_auth_cli_poll_response_200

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
