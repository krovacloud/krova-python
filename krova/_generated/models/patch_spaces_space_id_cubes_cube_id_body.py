from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.patch_spaces_space_id_cubes_cube_id_body_idle_action import (
    PatchSpacesSpaceIdCubesCubeIdBodyIdleAction,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.patch_spaces_space_id_cubes_cube_id_body_labels import (
        PatchSpacesSpaceIdCubesCubeIdBodyLabels,
    )


T = TypeVar("T", bound="PatchSpacesSpaceIdCubesCubeIdBody")


@_attrs_define
class PatchSpacesSpaceIdCubesCubeIdBody:
    """
    Attributes:
        auto_snapshots (bool | Unset): Take automatic snapshots of the Cube on your plan's schedule. Defaults to true.
        backup_on_delete (bool | Unset): Keep a backup of the Cube when Krova deletes it for you (deleteAfter,
            deleteWhenStopped or idle delete). Defaults to true. Backups are billed by stored size.
        delete_after (int | None | Unset): Delete the Cube this many whole minutes from now, from 5 to 43200 (30 days).
            On a PATCH, the new deadline is that many minutes from the moment of the request; it is not added to the old
            one. null removes the deadline. The response returns the deadline as deleteAt.
        delete_when_stopped (bool | Unset): Delete the Cube when it stops, instead of keeping it stopped. A Cube that
            stopped because its server ran out of memory is not deleted by this option for that stop. Not allowed on a Cube
            with termination protection.
        idle_action (PatchSpacesSpaceIdCubesCubeIdBodyIdleAction | Unset): What happens when the Cube has been idle for
            idleTimeoutMinutes: "stop" (the default) powers it off, "delete" deletes it, "pause" pauses it with its memory
            so it can carry on where it left off (see POST .../pause for what a pause is and its limits; if the pause fails
            three times the Cube is powered off instead). "delete" needs idleTimeoutMinutes to be set on the Cube, and is
            not allowed on a Cube with termination protection. "pause" needs idleTimeoutMinutes too.
        idle_timeout_minutes (int | None | Unset): Minutes without activity after which Krova powers the Cube off, or
            deletes it when idleAction is "delete". Null (the default) turns it off, which isn't allowed while idleAction is
            "delete". A Cube counts as idle when no web terminal or SSH session is open, its CPU stays under 5% busy with a
            5-minute load average under 0.1, and it has little network traffic: no new inbound connections from the network
            (SSH is covered by the SSH check, and Krova's own checks don't count) and under 512 KiB sent and received since
            the last check, which runs every minute. A Cube is never idle while the file /run/krova/keep-awake exists inside
            it. An empty file keeps it awake until the file is removed, and a Unix time in seconds or milliseconds or an ISO
            8601 time in the file keeps it awake until then. Network traffic and the keep-awake file are reported by the
            Cube's guest agent, so a Cube running an older agent ignores both. Termination protection does not stop the
            power-off, but a Cube with termination protection can't use idleAction "delete". A request to the exec and files
            API also counts as activity. Send null to turn it off; anything other than an integer from 10 to 10080 (7 days)
            or null is rejected with 400.
        labels (PatchSpacesSpaceIdCubesCubeIdBodyLabels | Unset): Key/value labels, up to 32 per Cube. Keys use
            lowercase letters, digits, dots, underscores and hyphens, 1 to 63 characters, start and end with a letter or
            digit, and can't start with "krova.". Values use letters, digits, dots, underscores and hyphens, up to 63
            characters, and can be empty. Sending labels replaces all existing labels, and {} clears them.
        name (str | Unset): New display name. 1–64 printable characters after trimming, the same rule as Cube creation.
        sandbox (bool | Unset): Shortcut for a disposable Cube. It deletes itself after 24 hours, and automatic
            snapshots and the backup kept on delete are off. Anything else you send in the same request wins over the
            shortcut, but a sandbox must still delete itself: keep the 24-hour deadline, or send deleteWhenStopped true or
            idleAction "delete" in place of it. On a PATCH, false makes the Cube permanent: the auto-delete is removed and
            automatic snapshots and the backup kept on delete are turned back on. false can't be sent with deleteAfter,
            deleteWhenStopped true or idleAction "delete". A response shows true when the Cube will delete itself in any of
            those ways.
        termination_protection (bool | Unset): Turn protection on or off. Turning it on stamps
            `terminationProtectionChangedAt` and `terminationProtectionChangedBy`; turning it off clears both.
    """

    auto_snapshots: bool | Unset = UNSET
    backup_on_delete: bool | Unset = UNSET
    delete_after: int | None | Unset = UNSET
    delete_when_stopped: bool | Unset = UNSET
    idle_action: PatchSpacesSpaceIdCubesCubeIdBodyIdleAction | Unset = UNSET
    idle_timeout_minutes: int | None | Unset = UNSET
    labels: PatchSpacesSpaceIdCubesCubeIdBodyLabels | Unset = UNSET
    name: str | Unset = UNSET
    sandbox: bool | Unset = UNSET
    termination_protection: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        auto_snapshots = self.auto_snapshots

        backup_on_delete = self.backup_on_delete

        delete_after: int | None | Unset
        if isinstance(self.delete_after, Unset):
            delete_after = UNSET
        else:
            delete_after = self.delete_after

        delete_when_stopped = self.delete_when_stopped

        idle_action: str | Unset = UNSET
        if not isinstance(self.idle_action, Unset):
            idle_action = self.idle_action.value

        idle_timeout_minutes: int | None | Unset
        if isinstance(self.idle_timeout_minutes, Unset):
            idle_timeout_minutes = UNSET
        else:
            idle_timeout_minutes = self.idle_timeout_minutes

        labels: dict[str, Any] | Unset = UNSET
        if not isinstance(self.labels, Unset):
            labels = self.labels.to_dict()

        name = self.name

        sandbox = self.sandbox

        termination_protection = self.termination_protection

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if auto_snapshots is not UNSET:
            field_dict["autoSnapshots"] = auto_snapshots
        if backup_on_delete is not UNSET:
            field_dict["backupOnDelete"] = backup_on_delete
        if delete_after is not UNSET:
            field_dict["deleteAfter"] = delete_after
        if delete_when_stopped is not UNSET:
            field_dict["deleteWhenStopped"] = delete_when_stopped
        if idle_action is not UNSET:
            field_dict["idleAction"] = idle_action
        if idle_timeout_minutes is not UNSET:
            field_dict["idleTimeoutMinutes"] = idle_timeout_minutes
        if labels is not UNSET:
            field_dict["labels"] = labels
        if name is not UNSET:
            field_dict["name"] = name
        if sandbox is not UNSET:
            field_dict["sandbox"] = sandbox
        if termination_protection is not UNSET:
            field_dict["terminationProtection"] = termination_protection

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.patch_spaces_space_id_cubes_cube_id_body_labels import (
            PatchSpacesSpaceIdCubesCubeIdBodyLabels,
        )

        d = dict(src_dict)
        auto_snapshots = d.pop("autoSnapshots", UNSET)

        backup_on_delete = d.pop("backupOnDelete", UNSET)

        def _parse_delete_after(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        delete_after = _parse_delete_after(d.pop("deleteAfter", UNSET))

        delete_when_stopped = d.pop("deleteWhenStopped", UNSET)

        _idle_action = d.pop("idleAction", UNSET)
        idle_action: PatchSpacesSpaceIdCubesCubeIdBodyIdleAction | Unset
        if isinstance(_idle_action, Unset):
            idle_action = UNSET
        else:
            idle_action = PatchSpacesSpaceIdCubesCubeIdBodyIdleAction(_idle_action)

        def _parse_idle_timeout_minutes(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        idle_timeout_minutes = _parse_idle_timeout_minutes(
            d.pop("idleTimeoutMinutes", UNSET)
        )

        _labels = d.pop("labels", UNSET)
        labels: PatchSpacesSpaceIdCubesCubeIdBodyLabels | Unset
        if isinstance(_labels, Unset):
            labels = UNSET
        else:
            labels = PatchSpacesSpaceIdCubesCubeIdBodyLabels.from_dict(_labels)

        name = d.pop("name", UNSET)

        sandbox = d.pop("sandbox", UNSET)

        termination_protection = d.pop("terminationProtection", UNSET)

        patch_spaces_space_id_cubes_cube_id_body = cls(
            auto_snapshots=auto_snapshots,
            backup_on_delete=backup_on_delete,
            delete_after=delete_after,
            delete_when_stopped=delete_when_stopped,
            idle_action=idle_action,
            idle_timeout_minutes=idle_timeout_minutes,
            labels=labels,
            name=name,
            sandbox=sandbox,
            termination_protection=termination_protection,
        )

        patch_spaces_space_id_cubes_cube_id_body.additional_properties = d
        return patch_spaces_space_id_cubes_cube_id_body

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
