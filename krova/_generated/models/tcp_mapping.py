from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.tcp_mapping_whitelisted_ips_item import TcpMappingWhitelistedIpsItem


T = TypeVar("T", bound="TcpMapping")


@_attrs_define
class TcpMapping:
    """
    Example:
        {'createdAt': '2026-01-01T00:00:00Z', 'cubeId': 'tz4a98xxat96iws9zmbrgj3a', 'cubePort': 5432, 'host':
            'cube.example.com', 'hostPort': 20123, 'id': 'h3v8nq5yc1xkz7te0pbj4wra', 'isSsh': False, 'label': 'postgres',
            'status': 'active', 'udpEnabled': False, 'updatedAt': '2026-01-01T00:00:00Z', 'whitelistedIps': [{'cidr':
            '203.0.113.4/32', 'id': 'n4x7c1qj9e3vb8k2ytw0szmd'}]}

    Attributes:
        created_at (datetime.datetime):
        cube_id (str):
        cube_port (int):
        host_port (int):
        id (str):
        is_ssh (bool):
        label (None | str):
        status (str):
        udp_enabled (bool): Whether this mapping also forwards UDP on the same host port. True means TCP and UDP; false
            means TCP only. Always false for the platform SSH mapping.
        updated_at (datetime.datetime):
        whitelisted_ips (list[TcpMappingWhitelistedIpsItem]):
        host (None | str | Unset): Where to connect for this mapping: `host:hostPort`. The Cube's own stable hostname,
            which survives migration to another server, falling back to the server's public IP when the Cube has no DNS
            record yet. Identical to `host` from GET .../ssh, and the same value for every mapping on a Cube. Null only when
            the Cube has no server assigned, in which case there is nowhere to connect. Do NOT use `serverDomain` from the
            Cube object — that is the current physical host and changes when the Cube moves.
    """

    created_at: datetime.datetime
    cube_id: str
    cube_port: int
    host_port: int
    id: str
    is_ssh: bool
    label: None | str
    status: str
    udp_enabled: bool
    updated_at: datetime.datetime
    whitelisted_ips: list[TcpMappingWhitelistedIpsItem]
    host: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        created_at = self.created_at.isoformat()

        cube_id = self.cube_id

        cube_port = self.cube_port

        host_port = self.host_port

        id = self.id

        is_ssh = self.is_ssh

        label: None | str
        label = self.label

        status = self.status

        udp_enabled = self.udp_enabled

        updated_at = self.updated_at.isoformat()

        whitelisted_ips = []
        for whitelisted_ips_item_data in self.whitelisted_ips:
            whitelisted_ips_item = whitelisted_ips_item_data.to_dict()
            whitelisted_ips.append(whitelisted_ips_item)

        host: None | str | Unset
        if isinstance(self.host, Unset):
            host = UNSET
        else:
            host = self.host

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "createdAt": created_at,
                "cubeId": cube_id,
                "cubePort": cube_port,
                "hostPort": host_port,
                "id": id,
                "isSsh": is_ssh,
                "label": label,
                "status": status,
                "udpEnabled": udp_enabled,
                "updatedAt": updated_at,
                "whitelistedIps": whitelisted_ips,
            }
        )
        if host is not UNSET:
            field_dict["host"] = host

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.tcp_mapping_whitelisted_ips_item import (
            TcpMappingWhitelistedIpsItem,
        )

        d = dict(src_dict)
        created_at = isoparse(d.pop("createdAt"))

        cube_id = d.pop("cubeId")

        cube_port = d.pop("cubePort")

        host_port = d.pop("hostPort")

        id = d.pop("id")

        is_ssh = d.pop("isSsh")

        def _parse_label(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        label = _parse_label(d.pop("label"))

        status = d.pop("status")

        udp_enabled = d.pop("udpEnabled")

        updated_at = isoparse(d.pop("updatedAt"))

        whitelisted_ips = []
        _whitelisted_ips = d.pop("whitelistedIps")
        for whitelisted_ips_item_data in _whitelisted_ips:
            whitelisted_ips_item = TcpMappingWhitelistedIpsItem.from_dict(
                whitelisted_ips_item_data
            )

            whitelisted_ips.append(whitelisted_ips_item)

        def _parse_host(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        host = _parse_host(d.pop("host", UNSET))

        tcp_mapping = cls(
            created_at=created_at,
            cube_id=cube_id,
            cube_port=cube_port,
            host_port=host_port,
            id=id,
            is_ssh=is_ssh,
            label=label,
            status=status,
            udp_enabled=udp_enabled,
            updated_at=updated_at,
            whitelisted_ips=whitelisted_ips,
            host=host,
        )

        tcp_mapping.additional_properties = d
        return tcp_mapping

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
