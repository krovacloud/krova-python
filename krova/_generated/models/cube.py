from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field
from dateutil.parser import isoparse

from ..models.cube_billing import CubeBilling
from ..models.cube_idle_action import CubeIdleAction
from ..models.cube_operation_type_0 import CubeOperationType0
from ..models.cube_state import CubeState
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.cube_labels import CubeLabels
    from ..models.cube_last_error_type_0 import CubeLastErrorType0
    from ..models.cube_resources import CubeResources


T = TypeVar("T", bound="Cube")


@_attrs_define
class Cube:
    """
    Example:
        {'id': 'tz4a98xxat96iws9zmbrgj3a', 'name': 'my-cube', 'state': 'running', 'operation': None, 'lastError': None,
            'publicIpv4': None, 'resources': {'vcpu': 1, 'ramGb': 1, 'diskGb': 5}, 'image': 'ubuntu-24.04', 'sshUser':
            'ubuntu', 'billing': 'pool', 'monthlyPriceUsd': None, 'paidThrough': None, 'cancelAtCycleEnd': False,
            'terminationProtection': False, 'terminationProtectionChangedAt': None, 'terminationProtectionChangedBy': None,
            'idleTimeoutMinutes': None, 'lastActiveAt': '2026-01-01T00:05:00Z', 'deleteAfter': None, 'deleteAt': None,
            'deleteWhenStopped': False, 'idleAction': 'stop', 'autoSnapshots': True, 'backupOnDelete': True, 'labels': {},
            'sandbox': False, 'createdAt': '2026-01-01T00:00:00Z', 'updatedAt': '2026-01-01T00:05:00Z'}

    Attributes:
        id (str):
        name (str):
        state (CubeState):
        operation (CubeOperationType0 | None): What the Cube is doing while it is between states, or null when it is at
            rest. "creating" is its first boot, "starting" a boot after it has run before, "stopping" a power-off,
            "resizing" a live resize with the Cube still running, "moving" a move to another server (the Cube can still read
            running), and "deleting" a delete that is running. "pausing" is a pause that is writing the memory of the Cube
            to disk, and "resuming" a resume that is loading it back. It is null for a Cube whose delete failed: read
            lastError. It tells a stopping Cube that is being powered off from one that is being deleted. "stopping" is also
            what a restart, a cold resize and a snapshot restore read while they run. Read state for the Cube's power state
            and this field for what is happening to it.
        last_error (CubeLastErrorType0 | None): Why the Cube is in the error state, or null when it is not. code is one
            of delete_failed (a delete was asked for and Krova could not finish it), create_failed (the Cube has no recorded
            start), recovering (it ran before and Krova may start it again on its own, which is not a promise) or
            recovery_failed (the automatic attempts are used up, or the Cube is suspended). message is a short sentence you
            can show to a person. It clears by itself when the Cube recovers, and Krova keeps no history of past errors in
            this field. Match on code, not on message, which can be reworded.
        public_ipv_4 (None | str):
        resources (CubeResources):
        image (str):
        ssh_user (str): The account to SSH in as: `ubuntu` or `debian` on Cubes created from images that ship a default
            user, `root` on Cubes created before that change or imported from an archive that has none. The same value on
            create, GET and GET .../ssh (`user`). Recorded while the Cube provisions; the create response reports the
            image's default user, which is what the recorded value will be.
        billing (CubeBilling): Which rail pays for the Cube. "pool" is a Sandbox: it has no price of its own and draws
            on the space's Sandbox Pool. "monthly" is a Cube with a flat monthly price, charged on its own monthly
            anniversary. "legacy" is the per-second hourly Cube that only spaces already billing by the hour can still
            create. "app" is an app-platform Cube whose workspace is billed by the app-platform plan. It is not the
            `sandbox` field, which means the Cube deletes itself, and it has nothing to do with the warm-Cube pool.
        monthly_price_usd (float | None): The flat monthly price in US dollars of a Cube with billing monthly. Null for
            the other two kinds and for a caller without `billing.view`.
        paid_through (datetime.datetime | None): When the cycle the Cube has paid for ends, which is also when its next
            full price is charged (or when it is deleted, with cancelAtCycleEnd). Null unless billing is monthly.
        cancel_at_cycle_end (bool): True when a cancel was requested: the Cube runs to paidThrough with no refund, then
            is deleted. It can be undone before then. Always false unless billing is monthly.
        termination_protection (bool): Per-cube opt-in flag. When true, customer-initiated destroy paths return 409 with
            `error.code = "termination_protected"`. Power-off, wake, restart, restore, network-reset, and snapshot ops are
            NOT termination and remain allowed. Default false.
        termination_protection_changed_at (datetime.datetime | None): ISO8601 timestamp of the most recent toggle of
            `terminationProtection`. Null when the flag has never been turned on.
        termination_protection_changed_by (None | str): Identifies the actor that last toggled the flag: `"user:<id>"`
            for a customer, `"admin:<id>"` for an operator, `"system:<job-name>"` for an automated change. Null when the
            flag has never been turned on.
        idle_timeout_minutes (int | None): Minutes without activity after which Krova powers the Cube off, or deletes it
            when idleAction is "delete". Null (the default) turns it off, which isn't allowed while idleAction is "delete".
            A Cube counts as idle when no web terminal or SSH session is open, its CPU stays under 5% busy with a 5-minute
            load average under 0.1, and it has little network traffic: no new inbound connections from the network (SSH is
            covered by the SSH check, and Krova's own checks don't count) and under 512 KiB sent and received since the last
            check, which runs every minute. A Cube is never idle while the file /run/krova/keep-awake exists inside it. An
            empty file keeps it awake until the file is removed, and a Unix time in seconds or milliseconds or an ISO 8601
            time in the file keeps it awake until then. Network traffic and the keep-awake file are reported by the Cube's
            guest agent, so a Cube running an older agent ignores both. Termination protection does not stop the power-off,
            but a Cube with termination protection can't use idleAction "delete". A request to the exec and files API also
            counts as activity.
        last_active_at (datetime.datetime | None): ISO8601 timestamp of the last time Krova saw the Cube active (a web
            terminal or SSH session open, or CPU at or above 5% busy, or a 5-minute load average at or above 0.1, or the
            keep-awake file in place, or network traffic). Null until the idle check has recorded one.
        delete_after (int | None): The number of minutes the deadline was set to, counted from the moment it was set
            (1440 when sandbox: true set it). It doesn't count down: read deleteAt for the deadline. Null when the Cube has
            no deadline.
        delete_at (datetime.datetime | None): ISO8601 timestamp (UTC) of when Krova deletes the Cube. Null when the Cube
            has no deadline. A Cube that is resizing, moving or taking a snapshot at that moment is deleted once it
            finishes. A PATCH that sets a new deadline moves it.
        delete_when_stopped (bool): True when Krova deletes the Cube when it stops, instead of keeping it stopped.
        idle_action (CubeIdleAction): What Krova does when the Cube has been idle for idleTimeoutMinutes: "stop" powers
            it off and "delete" deletes it.
        auto_snapshots (bool): True when Krova takes automatic snapshots of the Cube on your plan's schedule.
        backup_on_delete (bool): True when Krova keeps a backup of the Cube when it deletes it for you (deleteAfter,
            deleteWhenStopped or idle delete). Backups are billed by stored size.
        labels (CubeLabels): The Cube's labels as key/value pairs. An empty object when it has none.
        sandbox (bool): True when the Cube will delete itself: it has a deadline (deleteAt), deleteWhenStopped is true,
            or idleAction is "delete". It is worked out from those fields, so it always matches them. It doesn't say whether
            automatic snapshots or the delete backup are on: read autoSnapshots and backupOnDelete. To change it, send
            sandbox or those fields on a create or PATCH.
        created_at (datetime.datetime):
        updated_at (datetime.datetime):
        server_domain (None | str | Unset): The hostname of the server currently hosting this Cube (e.g.
            `mango.krova.cloud`), shared by every Cube on that server. This is NOT the Cube's own SSH target — use `host`
            from GET .../ssh for that, which is the Cube's own stable hostname and survives migration to another server.
            Null when the Cube has no server assigned. Only present on the single-Cube GET; list and create responses omit
            it.
    """

    id: str
    name: str
    state: CubeState
    operation: CubeOperationType0 | None
    last_error: CubeLastErrorType0 | None
    public_ipv_4: None | str
    resources: CubeResources
    image: str
    ssh_user: str
    billing: CubeBilling
    monthly_price_usd: float | None
    paid_through: datetime.datetime | None
    cancel_at_cycle_end: bool
    termination_protection: bool
    termination_protection_changed_at: datetime.datetime | None
    termination_protection_changed_by: None | str
    idle_timeout_minutes: int | None
    last_active_at: datetime.datetime | None
    delete_after: int | None
    delete_at: datetime.datetime | None
    delete_when_stopped: bool
    idle_action: CubeIdleAction
    auto_snapshots: bool
    backup_on_delete: bool
    labels: CubeLabels
    sandbox: bool
    created_at: datetime.datetime
    updated_at: datetime.datetime
    server_domain: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        from ..models.cube_last_error_type_0 import CubeLastErrorType0

        id = self.id

        name = self.name

        state = self.state.value

        operation: None | str
        if isinstance(self.operation, CubeOperationType0):
            operation = self.operation.value
        else:
            operation = self.operation

        last_error: dict[str, Any] | None
        if isinstance(self.last_error, CubeLastErrorType0):
            last_error = self.last_error.to_dict()
        else:
            last_error = self.last_error

        public_ipv_4: None | str
        public_ipv_4 = self.public_ipv_4

        resources = self.resources.to_dict()

        image = self.image

        ssh_user = self.ssh_user

        billing = self.billing.value

        monthly_price_usd: float | None
        monthly_price_usd = self.monthly_price_usd

        paid_through: None | str
        if isinstance(self.paid_through, datetime.datetime):
            paid_through = self.paid_through.isoformat()
        else:
            paid_through = self.paid_through

        cancel_at_cycle_end = self.cancel_at_cycle_end

        termination_protection = self.termination_protection

        termination_protection_changed_at: None | str
        if isinstance(self.termination_protection_changed_at, datetime.datetime):
            termination_protection_changed_at = (
                self.termination_protection_changed_at.isoformat()
            )
        else:
            termination_protection_changed_at = self.termination_protection_changed_at

        termination_protection_changed_by: None | str
        termination_protection_changed_by = self.termination_protection_changed_by

        idle_timeout_minutes: int | None
        idle_timeout_minutes = self.idle_timeout_minutes

        last_active_at: None | str
        if isinstance(self.last_active_at, datetime.datetime):
            last_active_at = self.last_active_at.isoformat()
        else:
            last_active_at = self.last_active_at

        delete_after: int | None
        delete_after = self.delete_after

        delete_at: None | str
        if isinstance(self.delete_at, datetime.datetime):
            delete_at = self.delete_at.isoformat()
        else:
            delete_at = self.delete_at

        delete_when_stopped = self.delete_when_stopped

        idle_action = self.idle_action.value

        auto_snapshots = self.auto_snapshots

        backup_on_delete = self.backup_on_delete

        labels = self.labels.to_dict()

        sandbox = self.sandbox

        created_at = self.created_at.isoformat()

        updated_at = self.updated_at.isoformat()

        server_domain: None | str | Unset
        if isinstance(self.server_domain, Unset):
            server_domain = UNSET
        else:
            server_domain = self.server_domain

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "name": name,
                "state": state,
                "operation": operation,
                "lastError": last_error,
                "publicIpv4": public_ipv_4,
                "resources": resources,
                "image": image,
                "sshUser": ssh_user,
                "billing": billing,
                "monthlyPriceUsd": monthly_price_usd,
                "paidThrough": paid_through,
                "cancelAtCycleEnd": cancel_at_cycle_end,
                "terminationProtection": termination_protection,
                "terminationProtectionChangedAt": termination_protection_changed_at,
                "terminationProtectionChangedBy": termination_protection_changed_by,
                "idleTimeoutMinutes": idle_timeout_minutes,
                "lastActiveAt": last_active_at,
                "deleteAfter": delete_after,
                "deleteAt": delete_at,
                "deleteWhenStopped": delete_when_stopped,
                "idleAction": idle_action,
                "autoSnapshots": auto_snapshots,
                "backupOnDelete": backup_on_delete,
                "labels": labels,
                "sandbox": sandbox,
                "createdAt": created_at,
                "updatedAt": updated_at,
            }
        )
        if server_domain is not UNSET:
            field_dict["serverDomain"] = server_domain

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.cube_labels import CubeLabels
        from ..models.cube_last_error_type_0 import CubeLastErrorType0
        from ..models.cube_resources import CubeResources

        d = dict(src_dict)
        id = d.pop("id")

        name = d.pop("name")

        state = CubeState(d.pop("state"))

        def _parse_operation(data: object) -> CubeOperationType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                operation_type_0 = CubeOperationType0(data)

                return operation_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(CubeOperationType0 | None, data)

        operation = _parse_operation(d.pop("operation"))

        def _parse_last_error(data: object) -> CubeLastErrorType0 | None:
            if data is None:
                return data
            try:
                if not isinstance(data, dict):
                    raise TypeError()
                last_error_type_0 = CubeLastErrorType0.from_dict(data)

                return last_error_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(CubeLastErrorType0 | None, data)

        last_error = _parse_last_error(d.pop("lastError"))

        def _parse_public_ipv_4(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        public_ipv_4 = _parse_public_ipv_4(d.pop("publicIpv4"))

        resources = CubeResources.from_dict(d.pop("resources"))

        image = d.pop("image")

        ssh_user = d.pop("sshUser")

        billing = CubeBilling(d.pop("billing"))

        def _parse_monthly_price_usd(data: object) -> float | None:
            if data is None:
                return data
            return cast(float | None, data)

        monthly_price_usd = _parse_monthly_price_usd(d.pop("monthlyPriceUsd"))

        def _parse_paid_through(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                paid_through_type_0 = isoparse(data)

                return paid_through_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        paid_through = _parse_paid_through(d.pop("paidThrough"))

        cancel_at_cycle_end = d.pop("cancelAtCycleEnd")

        termination_protection = d.pop("terminationProtection")

        def _parse_termination_protection_changed_at(
            data: object,
        ) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                termination_protection_changed_at_type_0 = isoparse(data)

                return termination_protection_changed_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        termination_protection_changed_at = _parse_termination_protection_changed_at(
            d.pop("terminationProtectionChangedAt")
        )

        def _parse_termination_protection_changed_by(data: object) -> None | str:
            if data is None:
                return data
            return cast(None | str, data)

        termination_protection_changed_by = _parse_termination_protection_changed_by(
            d.pop("terminationProtectionChangedBy")
        )

        def _parse_idle_timeout_minutes(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        idle_timeout_minutes = _parse_idle_timeout_minutes(d.pop("idleTimeoutMinutes"))

        def _parse_last_active_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                last_active_at_type_0 = isoparse(data)

                return last_active_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        last_active_at = _parse_last_active_at(d.pop("lastActiveAt"))

        def _parse_delete_after(data: object) -> int | None:
            if data is None:
                return data
            return cast(int | None, data)

        delete_after = _parse_delete_after(d.pop("deleteAfter"))

        def _parse_delete_at(data: object) -> datetime.datetime | None:
            if data is None:
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                delete_at_type_0 = isoparse(data)

                return delete_at_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None, data)

        delete_at = _parse_delete_at(d.pop("deleteAt"))

        delete_when_stopped = d.pop("deleteWhenStopped")

        idle_action = CubeIdleAction(d.pop("idleAction"))

        auto_snapshots = d.pop("autoSnapshots")

        backup_on_delete = d.pop("backupOnDelete")

        labels = CubeLabels.from_dict(d.pop("labels"))

        sandbox = d.pop("sandbox")

        created_at = isoparse(d.pop("createdAt"))

        updated_at = isoparse(d.pop("updatedAt"))

        def _parse_server_domain(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        server_domain = _parse_server_domain(d.pop("serverDomain", UNSET))

        cube = cls(
            id=id,
            name=name,
            state=state,
            operation=operation,
            last_error=last_error,
            public_ipv_4=public_ipv_4,
            resources=resources,
            image=image,
            ssh_user=ssh_user,
            billing=billing,
            monthly_price_usd=monthly_price_usd,
            paid_through=paid_through,
            cancel_at_cycle_end=cancel_at_cycle_end,
            termination_protection=termination_protection,
            termination_protection_changed_at=termination_protection_changed_at,
            termination_protection_changed_by=termination_protection_changed_by,
            idle_timeout_minutes=idle_timeout_minutes,
            last_active_at=last_active_at,
            delete_after=delete_after,
            delete_at=delete_at,
            delete_when_stopped=delete_when_stopped,
            idle_action=idle_action,
            auto_snapshots=auto_snapshots,
            backup_on_delete=backup_on_delete,
            labels=labels,
            sandbox=sandbox,
            created_at=created_at,
            updated_at=updated_at,
            server_domain=server_domain,
        )

        cube.additional_properties = d
        return cube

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
