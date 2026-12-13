"""Cubes: create, read, list, update, resize, idle auto-stop, sandbox options, delete, power off,
wake, pause, resume, restart, restore, SSH port and info, connect.

Running commands and moving files live in ``shell.py``; ``connect`` here opens that connection.
"""

from __future__ import annotations

import datetime
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Literal

import paramiko

from ._generated.api.cubes import (
    delete_spaces_space_id_cubes_cube_id as _delete_cube,
)
from ._generated.api.cubes import (
    get_spaces_space_id_cubes as _list_cubes,
)
from ._generated.api.cubes import (
    get_spaces_space_id_cubes_cube_id as _get_cube,
)
from ._generated.api.cubes import (
    get_spaces_space_id_cubes_cube_id_ssh as _get_ssh,
)
from ._generated.api.cubes import (
    patch_spaces_space_id_cubes_cube_id as _update_cube,
)
from ._generated.api.cubes import (
    post_spaces_space_id_cubes as _create_cube,
)
from ._generated.api.cubes import (
    post_spaces_space_id_cubes_cube_id_pause as _pause,
)
from ._generated.api.cubes import (
    post_spaces_space_id_cubes_cube_id_power_off as _power_off,
)
from ._generated.api.cubes import (
    post_spaces_space_id_cubes_cube_id_resize as _resize_cube,
)
from ._generated.api.cubes import (
    post_spaces_space_id_cubes_cube_id_restart as _restart,
)
from ._generated.api.cubes import (
    post_spaces_space_id_cubes_cube_id_resume as _resume,
)
from ._generated.api.cubes import (
    post_spaces_space_id_cubes_cube_id_wake as _wake,
)
from ._generated.api.cubes import (
    put_spaces_space_id_cubes_cube_id_ssh_port as _set_ssh_port,
)
from ._generated.api.snapshots import (
    post_spaces_space_id_cubes_cube_id_restore as _restore,
)
from ._generated.models.cube import Cube as CubeData
from ._generated.models.cube_ssh_info import CubeSshInfo
from ._generated.models.cube_state import CubeState
from ._generated.models.get_spaces_space_id_cubes_cube_id_response_200 import (
    GetSpacesSpaceIdCubesCubeIdResponse200,
)
from ._generated.models.get_spaces_space_id_cubes_response_200 import (
    GetSpacesSpaceIdCubesResponse200,
)
from ._generated.models.patch_spaces_space_id_cubes_cube_id_body import (
    PatchSpacesSpaceIdCubesCubeIdBody,
)
from ._generated.models.patch_spaces_space_id_cubes_cube_id_body_idle_action import (
    PatchSpacesSpaceIdCubesCubeIdBodyIdleAction,
)
from ._generated.models.patch_spaces_space_id_cubes_cube_id_body_labels import (
    PatchSpacesSpaceIdCubesCubeIdBodyLabels,
)
from ._generated.models.patch_spaces_space_id_cubes_cube_id_response_200 import (
    PatchSpacesSpaceIdCubesCubeIdResponse200,
)
from ._generated.models.post_spaces_space_id_cubes_body import PostSpacesSpaceIdCubesBody
from ._generated.models.post_spaces_space_id_cubes_body_idle_action import (
    PostSpacesSpaceIdCubesBodyIdleAction,
)
from ._generated.models.post_spaces_space_id_cubes_body_labels import (
    PostSpacesSpaceIdCubesBodyLabels,
)
from ._generated.models.post_spaces_space_id_cubes_body_resources import (
    PostSpacesSpaceIdCubesBodyResources,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_power_off_body import (
    PostSpacesSpaceIdCubesCubeIdPowerOffBody,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_resize_body import (
    PostSpacesSpaceIdCubesCubeIdResizeBody,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_resize_body_resources import (
    PostSpacesSpaceIdCubesCubeIdResizeBodyResources,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_resize_response_200 import (
    PostSpacesSpaceIdCubesCubeIdResizeResponse200,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_restart_response_200 import (
    PostSpacesSpaceIdCubesCubeIdRestartResponse200,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_restore_body import (
    PostSpacesSpaceIdCubesCubeIdRestoreBody,
)
from ._generated.models.post_spaces_space_id_cubes_response_201 import (
    PostSpacesSpaceIdCubesResponse201,
)
from ._generated.models.put_spaces_space_id_cubes_cube_id_ssh_port_body import (
    PutSpacesSpaceIdCubesCubeIdSshPortBody,
)
from ._generated.types import UNSET, Unset
from ._http import Transport
from .errors import (
    CubeFailedError,
    ExtendRefusedError,
    KrovaError,
    WaitTimeoutError,
    termination_protected_from,
)
from .shell import DEFAULT_KEEPALIVE_INTERVAL, CubeShell, open_shell

# States a Cube cannot leave without you doing something, so waiting for "running" is pointless.
# A resume moves a paused Cube to booting at once, so a Cube still paused is one nobody resumed (or
# one whose resume the host refused).
_DEAD_STATES = frozenset(
    {
        CubeState.ERROR,
        CubeState.DELETED,
        CubeState.STOPPED,
        CubeState.STOPPING,
        CubeState.PAUSED,
    }
)


def _now() -> datetime.datetime:
    return datetime.datetime.now(datetime.UTC)


def _create_labels(labels: Mapping[str, str]) -> PostSpacesSpaceIdCubesBodyLabels:
    model = PostSpacesSpaceIdCubesBodyLabels()
    model.additional_properties = dict(labels)
    return model


def _patch_labels(labels: Mapping[str, str]) -> PatchSpacesSpaceIdCubesCubeIdBodyLabels:
    model = PatchSpacesSpaceIdCubesCubeIdBodyLabels()
    model.additional_properties = dict(labels)
    return model


@dataclass(frozen=True)
class HostKey:
    """One SSH host key of a Cube; pin it instead of trusting the first connection."""

    type: str
    key: str


@dataclass(frozen=True)
class SshInfo:
    """Where and how to connect to a Cube over SSH."""

    host: str | None
    port: int
    user: str
    host_keys: list[HostKey]

    @classmethod
    def _from_generated(cls, info: CubeSshInfo) -> SshInfo:
        return cls(
            host=info.host,
            port=info.port,
            user=info.user,
            host_keys=[HostKey(type=k.type_, key=k.key) for k in info.host_keys],
        )


@dataclass(frozen=True)
class CubeSize:
    """A Cube's vCPU count, RAM in GB and disk in GB."""

    vcpu: int
    ram_gb: float
    disk_gb: int


@dataclass(frozen=True)
class ResizeResult:
    """The answer to a resize request. The change itself is applied by a background job.

    The Cube keeps its current size until ``cube.refresh()`` shows the new one. ``is_live`` means
    the change applies with no restart; ``requires_restart`` is the inverse: the Cube is restarted
    to apply it.
    """

    job_id: str
    is_live: bool
    requires_restart: bool
    previous: CubeSize
    requested: CubeSize

    @classmethod
    def _from_generated(cls, data: PostSpacesSpaceIdCubesCubeIdResizeResponse200) -> ResizeResult:
        return cls(
            job_id=data.job_id,
            is_live=data.is_live,
            requires_restart=data.requires_restart,
            previous=CubeSize(data.previous.vcpu, data.previous.ram_gb, data.previous.disk_gb),
            requested=CubeSize(data.requested.vcpu, data.requested.ram_gb, data.requested.disk_gb),
        )


@dataclass(frozen=True)
class CubePage:
    """One page of ``Cubes.list_page``: the Cubes on it and where it sits in the whole list."""

    cubes: list[Cube]
    page: int
    limit: int
    total: int
    total_pages: int


def _check_extend(
    delete_at: datetime.datetime | None, minutes: int, now: datetime.datetime
) -> tuple[Literal["no-deadline", "earlier"], str] | None:
    """Why a deadline may not be extended to ``minutes`` from ``now``, or ``None`` when it may.
    Only a later (or the same) deadline passes."""
    if delete_at is None:
        return (
            "no-deadline",
            "This Cube has no delete deadline, so there is nothing to extend, and extending would "
            "create one. To set a deadline, create the Cube with delete_after or use "
            "cubes.set_delete_after.",
        )
    if delete_at.tzinfo is None:
        delete_at = delete_at.replace(tzinfo=datetime.UTC)
    if now + datetime.timedelta(minutes=minutes) < delete_at:
        return (
            "earlier",
            f"That would move the deadline earlier: the Cube is deleted at "
            f"{delete_at.isoformat()}. Extend only makes a deadline later. To shorten it on "
            "purpose, use cubes.set_delete_after.",
        )
    return None


# The most Cubes the API returns per page.
_MAX_PAGE_SIZE = 100


class Cube:
    """A Cube and the calls that act on it.

    Fields are a snapshot from the last API response; call ``refresh()`` for fresh ones.
    The full generated model is available as ``cube.data``.
    """

    def __init__(self, cubes: Cubes, data: CubeData) -> None:
        self._cubes = cubes
        self.data = data

    def __repr__(self) -> str:
        return f"Cube(id={self.id!r}, name={self.name!r}, state={self.state!r})"

    @property
    def id(self) -> str:
        return self.data.id

    @property
    def name(self) -> str:
        return self.data.name

    @property
    def state(self) -> str:
        """One of pending, booting, running, paused, stopped, stopping, resizing, error,
        deleted."""
        return self.data.state.value

    @property
    def public_ipv4(self) -> str | None:
        return self.data.public_ipv_4

    @property
    def ssh_user(self) -> str:
        return self.data.ssh_user

    @property
    def idle_timeout_minutes(self) -> int | None:
        """Minutes without activity after which Krova powers the Cube off; ``None`` means off."""
        return self.data.idle_timeout_minutes

    @property
    def last_active_at(self) -> datetime.datetime | None:
        """The last time Krova saw the Cube active; ``None`` until the idle check records one."""
        return self.data.last_active_at

    @property
    def sandbox(self) -> bool:
        """``True`` when the Cube will delete itself: it has a deadline (``delete_at``),
        ``delete_when_stopped`` is true, or ``idle_action`` is ``"delete"``. It is worked out from
        those fields. It does not say whether ``auto_snapshots`` or ``backup_on_delete`` are on.
        """
        return self.data.sandbox

    @property
    def delete_after(self) -> int | None:
        """The minutes the deadline was set to, counted from when it was set. It does not count
        down: read ``delete_at`` for the deadline. ``None`` when the Cube has no deadline.
        """
        return self.data.delete_after

    @property
    def delete_at(self) -> datetime.datetime | None:
        """When Krova deletes the Cube; ``None`` when it has no deadline. A Cube that is resizing,
        moving or taking a snapshot at that moment is deleted once it finishes.
        """
        return self.data.delete_at

    @property
    def delete_when_stopped(self) -> bool:
        """``True`` when Krova deletes the Cube when it stops, instead of keeping it stopped."""
        return self.data.delete_when_stopped

    @property
    def idle_action(self) -> str:
        """What Krova does at ``idle_timeout_minutes`` of idleness: ``"stop"``, ``"pause"`` or
        ``"delete"``."""
        return self.data.idle_action.value

    @property
    def auto_snapshots(self) -> bool:
        """``True`` when Krova takes automatic snapshots on your plan's schedule."""
        return self.data.auto_snapshots

    @property
    def backup_on_delete(self) -> bool:
        """``True`` when Krova keeps a backup of the Cube when it deletes it for you."""
        return self.data.backup_on_delete

    @property
    def labels(self) -> dict[str, str]:
        """The Cube's labels; an empty dict when it has none. A copy: editing it changes nothing."""
        return dict(self.data.labels.additional_properties)

    def refresh(self) -> Cube:
        """Reload this Cube from the API and return it."""
        self.data = self._cubes.get(self.id).data
        return self

    def ssh(self) -> SshInfo:
        return self._cubes.ssh(self.id)

    def connect(
        self,
        *,
        private_key: str | bytes | paramiko.PKey,
        passphrase: str | None = None,
        timeout: float = 30.0,
        host_keys: Sequence[HostKey | str] | None = None,
        keepalive_interval: float = DEFAULT_KEEPALIVE_INTERVAL,
    ) -> CubeShell:
        """Open an SSH connection to this Cube. See ``Cubes.connect``."""
        return self._cubes.connect(
            self.id,
            private_key=private_key,
            passphrase=passphrase,
            timeout=timeout,
            host_keys=host_keys,
            keepalive_interval=keepalive_interval,
        )

    def rename(self, name: str) -> Cube:
        """Rename this Cube and return it, updated. See ``Cubes.rename``."""
        self.data = self._cubes.rename(self.id, name).data
        return self

    def resize(
        self,
        *,
        vcpu: int | None = None,
        ram_gb: float | None = None,
        disk_gb: int | None = None,
        idempotency_key: str | None = None,
    ) -> ResizeResult:
        """Queue a resize of this Cube. See ``Cubes.resize``."""
        return self._cubes.resize(
            self.id,
            vcpu=vcpu,
            ram_gb=ram_gb,
            disk_gb=disk_gb,
            idempotency_key=idempotency_key,
        )

    def set_idle_timeout(self, minutes: int | None) -> Cube:
        """Set or clear the idle auto-stop timeout and return this Cube, updated."""
        self.data = self._cubes.set_idle_timeout(self.id, minutes).data
        return self

    def set_delete_after(self, minutes: int | None) -> Cube:
        """Set or clear the deletion deadline and return this Cube, updated.

        Calling it again with a new value is the keep-alive. See ``Cubes.set_delete_after``.
        """
        self.data = self._cubes.set_delete_after(self.id, minutes).data
        return self

    def extend_delete_after(self, minutes: int) -> Cube:
        """Move the deletion deadline later and return this Cube, updated.
        See ``Cubes.extend_delete_after``."""
        self.data = self._cubes.extend_delete_after(self.id, minutes).data
        return self

    def set_sandbox(self, on: bool) -> Cube:
        """Turn the sandbox shortcut on or off and return this Cube, updated.
        See ``Cubes.set_sandbox``."""
        self.data = self._cubes.set_sandbox(self.id, on).data
        return self

    def set_labels(self, labels: Mapping[str, str]) -> Cube:
        """Replace this Cube's labels and return it, updated. See ``Cubes.set_labels``."""
        self.data = self._cubes.set_labels(self.id, labels).data
        return self

    def set_termination_protection(self, on: bool) -> Cube:
        """Turn termination protection on or off and return this Cube, updated.
        See ``Cubes.set_termination_protection``."""
        self.data = self._cubes.set_termination_protection(self.id, on).data
        return self

    def update(self, **fields: Any) -> Cube:
        """Change any of the settings ``Cubes.update`` takes and return this Cube, updated."""
        self.data = self._cubes.update(self.id, **fields).data
        return self

    def power_off(self, *, force: bool = False, idempotency_key: str | None = None) -> None:
        """Power this Cube off. See ``Cubes.power_off``."""
        self._cubes.power_off(self.id, force=force, idempotency_key=idempotency_key)

    def wake(self, *, idempotency_key: str | None = None) -> None:
        """Start this Cube if it is stopped. See ``Cubes.wake``."""
        self._cubes.wake(self.id, idempotency_key=idempotency_key)

    def pause(self, *, idempotency_key: str | None = None) -> None:
        """Pause this Cube with its memory. See ``Cubes.pause``."""
        self._cubes.pause(self.id, idempotency_key=idempotency_key)

    def resume(self, *, idempotency_key: str | None = None) -> None:
        """Resume this paused Cube. See ``Cubes.resume``."""
        self._cubes.resume(self.id, idempotency_key=idempotency_key)

    def restart(self, *, idempotency_key: str | None = None) -> str:
        """Cold-restart this Cube and return the job id. See ``Cubes.restart``."""
        return self._cubes.restart(self.id, idempotency_key=idempotency_key)

    def restore(self, snapshot_id: str, *, idempotency_key: str | None = None) -> None:
        """Restore this Cube from a snapshot. See ``Cubes.restore``."""
        self._cubes.restore(self.id, snapshot_id, idempotency_key=idempotency_key)

    def set_ssh_port(self, cube_port: int) -> None:
        """Change the port inside this Cube that SSH forwards to. See ``Cubes.set_ssh_port``."""
        self._cubes.set_ssh_port(self.id, cube_port)

    def delete(self, *, idempotency_key: str | None = None) -> None:
        """Queue this Cube for deletion. See ``Cubes.delete``."""
        self._cubes.delete(self.id, idempotency_key=idempotency_key)

    def wait_until_running(
        self,
        timeout: float = 300.0,
        *,
        poll_interval: float = 1.0,
        max_interval: float = 10.0,
    ) -> Cube:
        """Poll until the Cube is ``running`` and return it.

        The wait between polls starts at ``poll_interval`` seconds and grows by half each time,
        up to ``max_interval``. Raises ``WaitTimeoutError`` after ``timeout`` seconds, and
        ``CubeFailedError`` if the Cube lands in ``error``, ``deleted``, ``stopped``, ``stopping``
        or ``paused``, since it will not start running by itself from there. After ``resume()``
        this is the call to wait with: a resume moves the Cube to ``booting`` and it ends
        ``running``, or back at ``paused`` (or ``stopped``) if the memory could not be loaded.
        """
        deadline = time.monotonic() + timeout
        interval = poll_interval
        while True:
            self.refresh()
            if self.data.state is CubeState.RUNNING:
                return self
            if self.data.state in _DEAD_STATES:
                hint = "; call resume() first" if self.data.state is CubeState.PAUSED else ""
                raise CubeFailedError(
                    f"Cube {self.id} is {self.state}, so it will not reach running{hint}",
                    cube_id=self.id,
                    state=self.state,
                )
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise WaitTimeoutError(
                    f"Cube {self.id} was still {self.state} after {timeout:g}s",
                    cube_id=self.id,
                    state=self.state,
                )
            time.sleep(min(interval, remaining))
            interval = min(interval * 1.5, max_interval)


class Cubes:
    """``client.cubes``: the Cube endpoints of one Space."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def create(
        self,
        *,
        name: str,
        vcpu: float,
        ram_gb: float,
        ssh_public_key: str,
        disk_gb: float | None = None,
        image: str | None = None,
        snapshot_id: str | None = None,
        region: str | None = None,
        user_data: str | None = None,
        termination_protection: bool = False,
        idle_timeout_minutes: int | None = None,
        sandbox: bool | None = None,
        delete_after: int | None = None,
        delete_when_stopped: bool | None = None,
        idle_action: Literal["stop", "pause", "delete"] | None = None,
        auto_snapshots: bool | None = None,
        backup_on_delete: bool | None = None,
        labels: Mapping[str, str] | None = None,
        idempotency_key: str | None = None,
    ) -> Cube:
        """Create a Cube. It starts out ``pending``; use ``cube.wait_until_running()``.

        Pass exactly one of ``image`` and ``snapshot_id``. ``snapshot_id`` creates the Cube from a
        completed snapshot in this Space (a template, or any other snapshot): the new Cube takes
        the snapshot's image, and ``disk_gb`` may be left out: it then defaults to the source
        Cube's disk and cannot be smaller. It needs the same permission as a normal create, plus
        access to the snapshot's source Cube. Passing both ``image`` and ``snapshot_id``, or
        neither, or leaving out ``disk_gb`` without a ``snapshot_id``, raises ``ValueError``
        before anything is sent.

        ``ssh_public_key`` is written to the Cube's login user at boot. ``region`` is a slug from
        the regions catalog; omit it or pass ``auto`` to let Krova choose any region with capacity.
        ``user_data`` is a cloud-init script (16 KB at most).
        ``idle_timeout_minutes`` powers the Cube off after that many idle minutes (10 to 10080);
        the disk is kept. Leave it out to keep auto-stop off. An ``idempotency_key`` makes a
        retried create return the original Cube.

        The sandbox options make a disposable Cube; each one you leave out takes the API's default.
        ``sandbox=True`` is the shortcut: the Cube deletes itself after 24 hours, with automatic
        snapshots and the backup kept on delete off. Anything else you pass wins over the
        shortcut, but a sandbox must still delete itself: keep the 24-hour deadline, or pass
        ``delete_when_stopped=True`` or ``idle_action="delete"`` in its place.

        - ``delete_after``: delete the Cube this many whole minutes from now, 5 to 43200
          (30 days). The response returns the deadline as ``cube.delete_at``.
        - ``delete_when_stopped``: delete the Cube when it stops, instead of keeping it stopped.
        - ``idle_action``: ``"stop"`` (the default), ``"pause"`` or ``"delete"`` at
          ``idle_timeout_minutes`` of idleness. ``"pause"`` and ``"delete"`` need
          ``idle_timeout_minutes``.
        - ``auto_snapshots`` and ``backup_on_delete``: both default to true. A delete backup is
          billed by stored size.
        - ``labels``: key/value pairs, up to 32 per Cube.

        A Cube with ``termination_protection`` cannot have an auto-delete: the API answers 400.
        """
        if (image is None) == (snapshot_id is None):
            raise ValueError("Pass exactly one of image or snapshot_id")
        if disk_gb is None and snapshot_id is None:
            raise ValueError("disk_gb is required unless snapshot_id is given")
        body = PostSpacesSpaceIdCubesBody(
            name=name,
            image=UNSET if image is None else image,
            snapshot_id=UNSET if snapshot_id is None else snapshot_id,
            resources=PostSpacesSpaceIdCubesBodyResources(
                vcpu=vcpu,
                ram_gb=ram_gb,
                disk_gb=UNSET if disk_gb is None else disk_gb,
            ),
            ssh_public_key=ssh_public_key,
            region=UNSET if region is None else region,
            user_data=UNSET if user_data is None else user_data,
            termination_protection=termination_protection,
            idle_timeout_minutes=UNSET if idle_timeout_minutes is None else idle_timeout_minutes,
            sandbox=UNSET if sandbox is None else sandbox,
            delete_after=UNSET if delete_after is None else delete_after,
            delete_when_stopped=UNSET if delete_when_stopped is None else delete_when_stopped,
            idle_action=UNSET
            if idle_action is None
            else PostSpacesSpaceIdCubesBodyIdleAction(idle_action),
            auto_snapshots=UNSET if auto_snapshots is None else auto_snapshots,
            backup_on_delete=UNSET if backup_on_delete is None else backup_on_delete,
            labels=UNSET if labels is None else _create_labels(labels),
        )
        response = self._transport.call(
            _create_cube,
            self._space_id,
            body=body,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )
        parsed = PostSpacesSpaceIdCubesResponse201.from_dict(response.json())
        if parsed.cube is UNSET:
            raise KrovaError(
                "The API created the Cube but returned no cube",
                status=response.status_code,
                request_id=response.headers.get("x-request-id"),
            )
        return Cube(self, parsed.cube)

    def get(self, cube_id: str) -> Cube:
        response = self._transport.call(_get_cube, self._space_id, cube_id)
        parsed = GetSpacesSpaceIdCubesCubeIdResponse200.from_dict(response.json())
        return Cube(self, parsed.cube)

    def list_page(
        self,
        *,
        page: int | None = None,
        limit: int | None = None,
        labels: Mapping[str, str] | None = None,
    ) -> CubePage:
        """Fetch one page of the Space's Cubes, with where it sits in the whole list.

        Leave ``page`` and ``limit`` out to take the API's defaults (page 1, 10 per page); the
        API clamps ``limit`` to 1 to 100. For every Cube, call ``list`` instead.
        """
        terms = UNSET if not labels else [f"{key}={value}" for key, value in labels.items()]
        response = self._transport.call(
            _list_cubes,
            self._space_id,
            page=UNSET if page is None else page,
            limit=UNSET if limit is None else limit,
            label=terms,
        )
        parsed = GetSpacesSpaceIdCubesResponse200.from_dict(response.json())
        return CubePage(
            cubes=[Cube(self, c) for c in parsed.cubes],
            page=parsed.pagination.page,
            limit=parsed.pagination.limit,
            total=parsed.pagination.total,
            total_pages=parsed.pagination.total_pages,
        )

    def list(self, *, labels: Mapping[str, str] | None = None) -> list[Cube]:
        """List every Cube in the Space.

        The API returns 10 Cubes per page unless asked for more, so this reads each page at 100
        until the last one. ``labels`` keeps only Cubes that carry every pair, matched exactly (up
        to 10 pairs), and applies to every page. The API answers 503 to a label filter while Krova
        is still applying an update that adds labels, and never returns the list unfiltered: try
        again.

        The pages are read one after another, so a Cube created or deleted while the walk runs
        shifts the ones after it. A Cube that moves down a page is seen twice and returned once.
        One that moves up a page can be missed, and the API gives no way to detect that: call
        ``list`` again if the Space is changing while you read it.
        """
        cubes: dict[str, Cube] = {}
        page = 1
        while True:
            result = self.list_page(page=page, limit=_MAX_PAGE_SIZE, labels=labels)
            for cube in result.cubes:
                cubes.setdefault(cube.id, cube)
            if page >= result.total_pages:
                return list(cubes.values())
            page += 1

    def update(
        self,
        cube_id: str,
        *,
        name: str | Unset = UNSET,
        termination_protection: bool | Unset = UNSET,
        idle_timeout_minutes: int | None | Unset = UNSET,
        delete_after: int | None | Unset = UNSET,
        sandbox: bool | Unset = UNSET,
        labels: Mapping[str, str] | Unset = UNSET,
        delete_when_stopped: bool | Unset = UNSET,
        idle_action: Literal["stop", "pause", "delete"] | Unset = UNSET,
        auto_snapshots: bool | Unset = UNSET,
        backup_on_delete: bool | Unset = UNSET,
    ) -> Cube:
        """Change settings on a Cube and return it, updated. Only what you pass is sent.

        - ``name``: 1 to 64 printable characters. Metadata only: the hostname inside a running
          Cube changes on its next cold restart.
        - ``termination_protection``: on or off.
        - ``idle_timeout_minutes``: 10 to 10080; ``None`` turns auto-stop off. The disk is kept.
        - ``delete_after``: delete the Cube that many minutes from now (5 to 43200); ``None``
          removes the deadline. The new deadline counts from this request, so repeating the call
          is the keep-alive.
        - ``sandbox``: ``True`` sets a 24-hour deadline and turns automatic snapshots and the
          delete backup off; ``False`` makes the Cube permanent again.
        - ``labels``: replaces all existing labels; ``{}`` clears them.
        - ``delete_when_stopped``, ``idle_action``, ``auto_snapshots``, ``backup_on_delete``: as
          on ``create``.

        Leave an argument out to leave that setting alone; ``None`` is a value (it clears).
        """
        body = PatchSpacesSpaceIdCubesCubeIdBody(
            name=name,
            termination_protection=termination_protection,
            idle_timeout_minutes=idle_timeout_minutes,
            delete_after=delete_after,
            sandbox=sandbox,
            labels=labels if isinstance(labels, Unset) else _patch_labels(labels),
            delete_when_stopped=delete_when_stopped,
            idle_action=idle_action
            if isinstance(idle_action, Unset)
            else PatchSpacesSpaceIdCubesCubeIdBodyIdleAction(idle_action),
            auto_snapshots=auto_snapshots,
            backup_on_delete=backup_on_delete,
        )
        response = self._transport.call(_update_cube, self._space_id, cube_id, body=body)
        parsed = PatchSpacesSpaceIdCubesCubeIdResponse200.from_dict(response.json())
        return Cube(self, parsed.cube)

    def rename(self, cube_id: str, name: str) -> Cube:
        """Rename a Cube and return it, updated.

        The name is 1 to 64 printable characters and need not be unique in the Space. This is
        metadata only: the hostname inside a running Cube changes on its next cold restart.
        """
        return self.update(cube_id, name=name)

    def set_idle_timeout(self, cube_id: str, minutes: int | None) -> Cube:
        """Set the idle auto-stop timeout and return the Cube, updated.

        Krova powers the Cube off after ``minutes`` without activity (10 to 10080, the API
        rejects anything else); the disk is kept. Pass ``None`` to turn auto-stop off.
        """
        return self.update(cube_id, idle_timeout_minutes=minutes)

    def set_delete_after(self, cube_id: str, minutes: int | None) -> Cube:
        """Set the deletion deadline and return the Cube, updated. ``None`` removes the deadline.

        Krova deletes the Cube ``minutes`` from now (5 to 43200; the API rejects anything else).
        The new deadline counts from this request: it is not added to the old one, so calling this
        again is the keep-alive. The deadline is ``cube.delete_at``.
        """
        return self.update(cube_id, delete_after=minutes)

    def extend_delete_after(self, cube_id: str, minutes: int) -> Cube:
        """Move the deletion deadline LATER, to ``minutes`` from now, and return the Cube,
        updated.

        It reads the Cube first and raises ``ExtendRefusedError``, with nothing changed, when the
        Cube has no deadline (this would create one: ``reason="no-deadline"``) or when ``minutes``
        from now is earlier than the current deadline (this would shorten it:
        ``reason="earlier"``). Use ``set_delete_after`` for those. The read and the change are two
        requests, so a deadline someone else moved in between is not seen. ``minutes`` must be a
        whole number (a ``TypeError`` before any request otherwise), 5 to 43200 as for
        ``set_delete_after``. Needs the ``cube.manage`` permission and ``cube.view``.
        """
        if isinstance(minutes, bool) or not isinstance(minutes, int):
            raise TypeError(f"delete_after must be a whole number of minutes; got {minutes!r}.")
        current = self.get(cube_id)
        refusal = _check_extend(current.delete_at, minutes, _now())
        if refusal is not None:
            raise ExtendRefusedError(refusal[0], refusal[1], delete_at=current.delete_at)
        return self.update(cube_id, delete_after=minutes)

    def set_sandbox(self, cube_id: str, on: bool) -> Cube:
        """Turn the sandbox shortcut on or off and return the Cube, updated.

        ``True`` sets a new 24-hour deadline from now and turns automatic snapshots and the backup
        kept on delete off again, so repeating it keeps the Cube alive. ``False`` makes the Cube
        permanent: the auto-delete is removed and snapshots and the delete backup come back on.
        """
        return self.update(cube_id, sandbox=on)

    def set_labels(self, cube_id: str, labels: Mapping[str, str]) -> Cube:
        """Replace the Cube's labels and return it, updated. An empty mapping clears them.

        Sending labels replaces all existing ones, so include the pairs you want to keep. Keys use
        lowercase letters, digits, dots, underscores and hyphens, and can't start with ``krova.``.
        """
        return self.update(cube_id, labels=labels)

    def set_termination_protection(self, cube_id: str, on: bool) -> Cube:
        """Turn termination protection on or off and return the Cube, updated.

        While it is on, deleting the Cube raises ``KrovaError`` with status 409 and code
        ``termination_protected``. Power off, wake, restart, restore and snapshots stay allowed.
        A Cube with protection cannot have an auto-delete.
        """
        return self.update(cube_id, termination_protection=on)

    def resize(
        self,
        cube_id: str,
        *,
        vcpu: int | None = None,
        ram_gb: float | None = None,
        disk_gb: int | None = None,
        idempotency_key: str | None = None,
    ) -> ResizeResult:
        """Queue a resize and return what was queued. Send only the sizes you want to change.

        A background job applies it, so the Cube keeps its current size until ``refresh()`` shows
        the new one. Disk can only grow. The Cube must be ``running`` or ``stopped``. The API
        answers 400 for an out-of-range size, a size above your plan's limit, a host without
        room or no change at all, and 409 while a resize is already queued.
        """
        body = PostSpacesSpaceIdCubesCubeIdResizeBody(
            resources=PostSpacesSpaceIdCubesCubeIdResizeBodyResources(
                vcpu=UNSET if vcpu is None else vcpu,
                ram_gb=UNSET if ram_gb is None else ram_gb,
                disk_gb=UNSET if disk_gb is None else disk_gb,
            )
        )
        response = self._transport.call(
            _resize_cube,
            self._space_id,
            cube_id,
            body=body,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )
        return ResizeResult._from_generated(
            PostSpacesSpaceIdCubesCubeIdResizeResponse200.from_dict(response.json())
        )

    def delete(self, cube_id: str, *, idempotency_key: str | None = None) -> None:
        """Queue the Cube for deletion. A Cube with termination protection raises
        ``TerminationProtectedError`` (a ``KrovaError`` with status 409 and code
        ``termination_protected``) with the Cube id and when and by whom the flag was last changed.

        With an ``idempotency_key`` a retry returns the first answer. The API looks the Cube up
        before the key, so a retry sent after the deletion has finished is a 404 and not a replay:
        treat that 404 as the delete having completed.
        """
        try:
            self._transport.call(
                _delete_cube,
                self._space_id,
                cube_id,
                idempotency_key=UNSET if idempotency_key is None else idempotency_key,
            )
        except KrovaError as error:
            protected = termination_protected_from(error, cube_id)
            if protected is None:
                raise
            raise protected from None

    def power_off(
        self, cube_id: str, *, force: bool = False, idempotency_key: str | None = None
    ) -> None:
        """Queue a power off of a running Cube. The disk is kept.

        By default the guest is asked to shut down and has about 30 seconds to unmount its disk
        before the process is killed. ``force=True`` kills the process at once: the guest gets no
        chance to unmount, so the next start may run a filesystem check. A forced power off while
        another power off is queued or running for the Cube is refused with 409 and code
        ``power_off_in_progress``; a graceful one in that case is accepted and covered by the
        queued one.
        """
        body = PostSpacesSpaceIdCubesCubeIdPowerOffBody(force=True) if force else UNSET
        self._transport.call(
            _power_off,
            self._space_id,
            cube_id,
            body=body,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )

    def wake(self, cube_id: str, *, idempotency_key: str | None = None) -> None:
        """Queue the start of a stopped Cube. Use ``cube.wait_until_running()`` to wait for it."""
        self._transport.call(
            _wake,
            self._space_id,
            cube_id,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )

    def pause(self, cube_id: str, *, idempotency_key: str | None = None) -> None:
        """Queue a pause of a running Cube with its memory, and return at once.

        The memory and device state go to the server's disk and the process ends, so the Cube
        frees its CPU and RAM and is billed for storage only (its disk, plus the memory file at
        the same per-GB rate). ``resume`` loads the memory again and the Cube carries on where it
        left off; open network connections do not survive. A background job does the work: the
        Cube reads ``stopping`` while it runs and ``paused`` once it is done, and the
        ``cube.paused`` webhook follows. While it is ``paused`` you can still power it off, delete
        it, snapshot it, rename it and change its labels; wake, restart, resize, restore, move and
        ``set_ssh_port`` are refused with 409 and code ``cube_paused``.

        Limits: a Cube with more than 32 GB of RAM cannot be paused (422 ``pause_ram_too_large``),
        the Free plan cannot pause (403 ``pause_free_plan``), a pause lasts at most 7 days (the
        Cube is powered off then, with a ``cube.pause_expiring`` webhook about 24 hours before),
        and a Cube that is not running or already paused answers 409, as does a server that
        cannot pause (code ``pause_not_available``). A server holding as much paused memory as
        it can, or with no disk room for the file, answers 503 (codes ``pause_host_full`` and
        ``pause_disk_full``) with ``Retry-After``.
        """
        self._transport.call(
            _pause,
            self._space_id,
            cube_id,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )

    def resume(self, cube_id: str, *, idempotency_key: str | None = None) -> None:
        """Queue the resume of a paused Cube, and return at once.

        The Cube moves to ``booting`` and ends ``running``, so wait for it with
        ``cube.wait_until_running()``; the ``cube.resumed`` and ``cube.running`` webhooks follow.
        It is billed like a start (60-second minimum) and checks your Running Cubes limit and
        credit balance. A Cube that is not paused answers 409 (code ``not_paused``). A server
        with no CPU and RAM room answers 503 with code ``host_full`` and ``Retry-After``: the Cube
        stays paused with its memory kept, so try again. If the memory cannot be loaded, the Cube
        ends ``stopped`` with its disk intact: wake it to boot it fresh.
        """
        self._transport.call(
            _resume,
            self._space_id,
            cube_id,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )

    def restart(self, cube_id: str, *, idempotency_key: str | None = None) -> str:
        """Queue a cold restart of a running Cube and return the id of the background job.

        The hypervisor process is stopped and relaunched, so the Cube boots against the host's
        current kernel; disk state is kept. A Cube that is not running, or one already restarting,
        raises ``KrovaError`` with status 409.
        """
        response = self._transport.call(
            _restart,
            self._space_id,
            cube_id,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )
        return PostSpacesSpaceIdCubesCubeIdRestartResponse200.from_dict(response.json()).job_id

    def restore(
        self, cube_id: str, snapshot_id: str, *, idempotency_key: str | None = None
    ) -> None:
        """Queue a restore of the Cube from one of its snapshots (see ``client.snapshots``).

        A restore moves the Cube to ``stopping`` at once, so a retry without an
        ``idempotency_key`` is refused with 422 once the first request was accepted. Send a key
        to make a retry safe.
        """
        body = PostSpacesSpaceIdCubesCubeIdRestoreBody(snapshot_id=snapshot_id)
        self._transport.call(
            _restore,
            self._space_id,
            cube_id,
            body=body,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )

    def set_ssh_port(self, cube_id: str, cube_port: int) -> None:
        """Set the port INSIDE the Cube that SSH is forwarded to (1 to 65535, default 22).

        This is not the host port you connect to; Krova allocates that and it does not change.
        A port nothing listens on inside the Cube makes SSH unreachable.
        """
        body = PutSpacesSpaceIdCubesCubeIdSshPortBody(cube_port=cube_port)
        self._transport.call(_set_ssh_port, self._space_id, cube_id, body=body)

    def ssh(self, cube_id: str) -> SshInfo:
        response = self._transport.call(_get_ssh, self._space_id, cube_id)
        return SshInfo._from_generated(CubeSshInfo.from_dict(response.json()))

    def connect(
        self,
        cube_id: str,
        *,
        private_key: str | bytes | paramiko.PKey,
        passphrase: str | None = None,
        timeout: float = 30.0,
        host_keys: Sequence[HostKey | str] | None = None,
        keepalive_interval: float = DEFAULT_KEEPALIVE_INTERVAL,
    ) -> CubeShell:
        """Open an SSH connection to a running Cube and return a ``CubeShell``.

        ``private_key`` is the private half of the key you passed as ``ssh_public_key`` when you
        created the Cube: an OpenSSH or PEM string (Ed25519, ECDSA or RSA) or a
        ``paramiko.PKey``. ``passphrase`` unlocks an encrypted key. Your SSH agent and
        ``~/.ssh`` are never consulted.

        The Cube's host keys come from ``cubes.ssh``. The server must present one of them, or
        ``HostKeyMismatchError`` is raised; so it is when the API has no keys for the Cube yet.
        ``host_keys`` replaces the keys from the API with ones you hold, as ``HostKey`` objects or
        ``"ssh-ed25519 AAAA..."`` lines. There is no way to turn the check off.

        ``keepalive_interval`` is how often, in seconds, the connection asks the Cube whether it is
        still there (default 10; ``0`` turns it off). After 3 asks in a row with no answer the
        connection is dropped, so a Cube that froze or a network that went away ends a running
        command with ``RunResult.connection_lost`` instead of hanging a ``run`` that has no
        timeout.
        """
        info = self.ssh(cube_id)
        if not info.host:
            raise KrovaError(f"Cube {cube_id} has no SSH address yet: wait until it is running")
        return open_shell(
            host=info.host,
            port=info.port,
            user=info.user,
            host_keys=info.host_keys if host_keys is None else host_keys,
            private_key=private_key,
            passphrase=passphrase,
            timeout=timeout,
            keepalive_interval=keepalive_interval,
        )
