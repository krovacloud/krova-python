from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

T = TypeVar("T", bound="PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200")


@_attrs_define
class PostSpacesSpaceIdCubesCubeIdGuestAccessResponse200:
    """
    Attributes:
        base_url (str):  Example: https://peach.krova.cloud/_krova/guest/v1/cubes/cube_test000000000000000001.
        expires_at (datetime.datetime):  Example: 2026-12-26T12:00:00Z.
        token (str):  Example: v1.eyJraWQiOiJ0ZXN0In0.signature.
    """

    base_url: str
    expires_at: datetime.datetime
    token: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        base_url = self.base_url

        expires_at = self.expires_at.isoformat()

        token = self.token

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "baseUrl": base_url,
                "expiresAt": expires_at,
                "token": token,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        base_url = d.pop("baseUrl")

        expires_at = isoparse(d.pop("expiresAt"))

        token = d.pop("token")

        post_spaces_space_id_cubes_cube_id_guest_access_response_200 = cls(
            base_url=base_url,
            expires_at=expires_at,
            token=token,
        )

        post_spaces_space_id_cubes_cube_id_guest_access_response_200.additional_properties = d
        return post_spaces_space_id_cubes_cube_id_guest_access_response_200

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
