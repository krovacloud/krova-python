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
            {'createdAt': '2026-01-01T00:00:00Z', 'cubeId': 'tz4a98xxat96iws9zmbrgj3a', 'endReason': None, 'endedAt': None,
                'expiresAt': '2026-01-01T01:00:00Z', 'hostname': '3000-abcdefghijklmnopqrst.s03.2sc.dev', 'id':
                'k2m8x5ytq1wz7vbe0pcj4nra', 'mode': 'view', 'port': 3000, 'readyAt': '2026-01-01T00:00:20Z', 'status': 'ready'}

        Attributes:
            created_at (datetime.datetime):
            cube_id (str):
            end_reason (None | str): Why it ended: `customer`, `expired`, `cube_deleted`, `cube_moved` (the Cube moved to
                another space), `revoked` (Krova ended it, for example for a suspended Cube) or `create_failed`.
            ended_at (datetime.datetime | None):
            expires_at (datetime.datetime):
            hostname (str):
            id (str):
            mode (PreviewMode): Metadata only, shown with the preview. It does not restrict what a visitor can do: a viewer
                link and a control link are different ports of your own app, not different permissions.
            port (int):
            ready_at (datetime.datetime | None):
            status (PreviewStatus): `creating`: the name and the host entry are being made, and the link must not be opened
                yet. `ready`: the link works. `revoking`: a revoke is in flight and stays so until the host confirms it.
                `revoked`, `expired`, `failed`: the link no longer works.
    """

    created_at: datetime.datetime
    cube_id: str
    end_reason: None | str
    ended_at: datetime.datetime | None
    expires_at: datetime.datetime
    hostname: str
    id: str
    mode: PreviewMode
    port: int
    ready_at: datetime.datetime | None
    status: PreviewStatus
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        created_at = self.created_at.isoformat()

        cube_id = self.cube_id

        end_reason: None | str
        end_reason = self.end_reason

        ended_at: None | str
        if isinstance(self.ended_at, datetime.datetime):
            ended_at = self.ended_at.isoformat()
        else:
            ended_at = self.ended_at

        expires_at = self.expires_at.isoformat()

        hostname = self.hostname

        id = self.id

        mode = self.mode.value

        port = self.port

        ready_at: None | str
        if isinstance(self.ready_at, datetime.datetime):
            ready_at = self.ready_at.isoformat()
        else:
            ready_at = self.ready_at

        status = self.status.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "createdAt": created_at,
                "cubeId": cube_id,
                "endReason": end_reason,
                "endedAt": ended_at,
                "expiresAt": expires_at,
                "hostname": hostname,
                "id": id,
                "mode": mode,
                "port": port,
                "readyAt": ready_at,
                "status": status,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        d = dict(src_dict)
        created_at = isoparse(d.pop("createdAt"))

        cube_id = d.pop("cubeId")

        def _parse_end_reason(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        end_reason = _parse_end_reason(d.pop("endReason"))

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

        expires_at = isoparse(d.pop("expiresAt"))

        hostname = d.pop("hostname")

        id = d.pop("id")

        mode = PreviewMode(d.pop("mode"))

        port = d.pop("port")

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

        status = PreviewStatus(d.pop("status"))

        preview = cls(
            created_at=created_at,
            cube_id=cube_id,
            end_reason=end_reason,
            ended_at=ended_at,
            expires_at=expires_at,
            hostname=hostname,
            id=id,
            mode=mode,
            port=port,
            ready_at=ready_at,
            status=status,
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
