from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.preview_mode import PreviewMode
from ..models.preview_status import PreviewStatus

T = TypeVar("T", bound="Preview")


@_attrs_define
class Preview:
    """A private preview link of a Cube port. The link itself (hostname plus a secret token) is returned once, by the
    create call, and never again: a preview read shows the hostname and the state but cannot show the token. Anyone who
    holds the link can open the port until the preview expires or is revoked.

        Example:
            {'id': 'k2m8x5ytq1wz7vbe0pcj4nra', 'cubeId': 'tz4a98xxat96iws9zmbrgj3a', 'port': 3000, 'mode': 'view', 'status':
                'ready', 'hostname': '3000-abcdefghijklmnopqrst.s03.2sc.dev', 'expiresAt': '2026-01-01T01:00:00Z', 'createdAt':
                '2026-01-01T00:00:00Z', 'readyAt': '2026-01-01T00:00:20Z', 'endedAt': None, 'endReason': None}

        Attributes:
            id (str):
            cube_id (str):
            port (int):
            mode (PreviewMode): Metadata only, shown with the preview. It does not restrict what a visitor can do: a viewer
                link and a control link are different ports of your own app, not different permissions.
            status (PreviewStatus): `creating`: the name and the host entry are being made, and the link must not be opened
                yet. `ready`: the link works. `revoking`: a revoke is in flight and stays so until the host confirms it.
                `revoked`, `expired`, `failed`: the link no longer works.
            hostname (str):
            expires_at (datetime.datetime):
            created_at (datetime.datetime):
            ready_at (datetime.datetime | None):
            ended_at (datetime.datetime | None):
            end_reason (None | str): Why it ended: `customer`, `expired`, `cube_deleted`, `cube_moved` (the Cube moved to
                another space), `revoked` (Krova ended it, for example for a suspended Cube) or `create_failed`.
    """

    id: str
    cube_id: str
    port: int
    mode: PreviewMode
    status: PreviewStatus
    hostname: str
    expires_at: datetime.datetime
    created_at: datetime.datetime
    ready_at: datetime.datetime | None
    ended_at: datetime.datetime | None
    end_reason: None | str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        cube_id = self.cube_id

        port = self.port

        mode = self.mode.value

        status = self.status.value

        hostname = self.hostname

        expires_at = self.expires_at.isoformat()

        created_at = self.created_at.isoformat()

        ready_at: None | str
        if isinstance(self.ready_at, datetime.datetime):
            ready_at = self.ready_at.isoformat()
        else:
            ready_at = self.ready_at

        ended_at: None | str
        if isinstance(self.ended_at, datetime.datetime):
            ended_at = self.ended_at.isoformat()
        else:
            ended_at = self.ended_at

        end_reason: None | str
        end_reason = self.end_reason

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "cubeId": cube_id,
                "port": port,
                "mode": mode,
                "status": status,
                "hostname": hostname,
                "expiresAt": expires_at,
                "createdAt": created_at,
                "readyAt": ready_at,
                "endedAt": ended_at,
                "endReason": end_reason,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        id = d.pop("id")

        cube_id = d.pop("cubeId")

        port = d.pop("port")

        mode = PreviewMode(d.pop("mode"))

        status = PreviewStatus(d.pop("status"))

        hostname = d.pop("hostname")

        expires_at = isoparse(d.pop("expiresAt"))

        created_at = isoparse(d.pop("createdAt"))

        def _parse_ready_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                ready_at_type_0 = isoparse(data)

                return ready_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        ready_at = _parse_ready_at(d.pop("readyAt"))

        def _parse_ended_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                ended_at_type_0 = isoparse(data)

                return ended_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        ended_at = _parse_ended_at(d.pop("endedAt"))

        def _parse_end_reason(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        end_reason = _parse_end_reason(d.pop("endReason"))

        preview = cls(
            id=id,
            cube_id=cube_id,
            port=port,
            mode=mode,
            status=status,
            hostname=hostname,
            expires_at=expires_at,
            created_at=created_at,
            ready_at=ready_at,
            ended_at=ended_at,
            end_reason=end_reason,
        )

        preview.additional_properties = d
        return preview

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
