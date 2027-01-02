from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="PostAuthCliStartResponse200")


@_attrs_define
class PostAuthCliStartResponse200:
    """
    Attributes:
        device_code (str): High-entropy code the CLI keeps secret and presents on each poll. Only its hash is stored
            server-side. Example: Xk2vQ9mTt7rLw3HcZp0aNd5uYbJe8GfSiOq1AzRh4Wy.
        expires_in (int): Seconds until the device code expires (600). Example: 600.
        interval (int): Seconds to wait between polls. Example: 5.
        user_code (str): Short human-readable code (KROVA-XXXX-XXXX) the user confirms in the browser. Example: KROVA-
            WDKM-7R3H.
        verification_uri (str): Browser URL where the user approves. Example: https://krova.cloud/cli.
        verification_uri_complete (str): verificationUri with the user code pre-filled. Example:
            https://krova.cloud/cli?code=KROVA-WDKM-7R3H.
    """

    device_code: str
    expires_in: int
    interval: int
    user_code: str
    verification_uri: str
    verification_uri_complete: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        device_code = self.device_code

        expires_in = self.expires_in

        interval = self.interval

        user_code = self.user_code

        verification_uri = self.verification_uri

        verification_uri_complete = self.verification_uri_complete

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "deviceCode": device_code,
                "expiresIn": expires_in,
                "interval": interval,
                "userCode": user_code,
                "verificationUri": verification_uri,
                "verificationUriComplete": verification_uri_complete,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        device_code = d.pop("deviceCode")

        expires_in = d.pop("expiresIn")

        interval = d.pop("interval")

        user_code = d.pop("userCode")

        verification_uri = d.pop("verificationUri")

        verification_uri_complete = d.pop("verificationUriComplete")

        post_auth_cli_start_response_200 = cls(
            device_code=device_code,
            expires_in=expires_in,
            interval=interval,
            user_code=user_code,
            verification_uri=verification_uri,
            verification_uri_complete=verification_uri_complete,
        )

        post_auth_cli_start_response_200.additional_properties = d
        return post_auth_cli_start_response_200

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
