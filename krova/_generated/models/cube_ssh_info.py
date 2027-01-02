from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.cube_ssh_info_host_keys_item import CubeSshInfoHostKeysItem


T = TypeVar("T", bound="CubeSshInfo")


@_attrs_define
class CubeSshInfo:
    """
    Example:
        {'host': 'cube.example.com', 'hostKeys': [{'key': 'AAAAC3NzaC1lZDI1NTE5AAAAI...', 'type': 'ssh-ed25519'}],
            'port': 2201, 'user': 'ubuntu'}

    Attributes:
        host (None | str):
        host_keys (list[CubeSshInfoHostKeysItem]):
        port (int):
        user (str):
    """

    host: None | str
    host_keys: list[CubeSshInfoHostKeysItem]
    port: int
    user: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        host: None | str
        host = self.host

        host_keys = []
        for host_keys_item_data in self.host_keys:
            host_keys_item = host_keys_item_data.to_dict()
            host_keys.append(host_keys_item)

        port = self.port

        user = self.user

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "host": host,
                "hostKeys": host_keys,
                "port": port,
                "user": user,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.cube_ssh_info_host_keys_item import CubeSshInfoHostKeysItem

        d = dict(src_dict)

        def _parse_host(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        host = _parse_host(d.pop("host"))

        host_keys = []
        _host_keys = d.pop("hostKeys")
        for host_keys_item_data in _host_keys:
            host_keys_item = CubeSshInfoHostKeysItem.from_dict(host_keys_item_data)

            host_keys.append(host_keys_item)

        port = d.pop("port")

        user = d.pop("user")

        cube_ssh_info = cls(
            host=host,
            host_keys=host_keys,
            port=port,
            user=user,
        )

        cube_ssh_info.additional_properties = d
        return cube_ssh_info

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
