from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Self, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.post_spaces_space_id_cubes_body_billing import (
    PostSpacesSpaceIdCubesBodyBilling,
)
from ..models.post_spaces_space_id_cubes_body_idle_action import (
    PostSpacesSpaceIdCubesBodyIdleAction,
)
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.post_spaces_space_id_cubes_body_labels import (
        PostSpacesSpaceIdCubesBodyLabels,
    )
    from ..models.post_spaces_space_id_cubes_body_resources import (
        PostSpacesSpaceIdCubesBodyResources,
    )


T = TypeVar("T", bound="PostSpacesSpaceIdCubesBody")


@_attrs_define
class PostSpacesSpaceIdCubesBody:
    """
    Attributes:
        name (str):
        resources (PostSpacesSpaceIdCubesBodyResources):
        ssh_public_key (str): SSH public key written to the Cube login user's authorized_keys at boot
            (~/.ssh/authorized_keys for the ubuntu or debian user; /root/.ssh/authorized_keys on Cubes created before the
            default-user change). GET /cubes/{cubeId}/ssh reports the login user for a given Cube. Must start with ssh-
            ed25519, ssh-rsa, ecdsa-sha2-*, ssh-dss, or sk-*@openssh.com.
        auto_snapshots (bool | Unset): Take automatic snapshots of the Cube on your plan's schedule. Defaults to true.
            Default: True.
        backup_on_delete (bool | Unset): Keep a backup of the Cube when Krova deletes it for you (deleteAfter,
            deleteWhenStopped or idle delete). Defaults to true. Backups are billed by stored size. Default: True.
        billing (PostSpacesSpaceIdCubesBodyBilling | Unset): Optional. "pool" creates a Sandbox in the space's Sandbox
            Pool. "monthly" creates a Cube with a flat monthly price, and its size must be one of the five sizes in GET
            /pricing cubeSizes (any other size is a 422 that lists them) and needs the `billing.manage` and `billing.view`
            permissions as well as `cube.create`, because it charges the space. Left out, the space decides: a space that
            was already billing by the hour keeps creating "legacy" Cubes, a space with an active pool creates "pool" Cubes,
            a space with a paid plan and no pool gets 409 no_pool, and a space with no paid plan gets 409 no_plan.
        delete_after (int | None | Unset): Delete the Cube this many whole minutes from now, from 5 to 43200 (30 days).
            On a PATCH, the new deadline is that many minutes from the moment of the request; it is not added to the old
            one. null removes the deadline. The response returns the deadline as deleteAt.
        delete_when_stopped (bool | Unset): Delete the Cube when it stops, instead of keeping it stopped. A Cube that
            stopped because its server ran out of memory is not deleted by this option for that stop. Not allowed on a Cube
            with termination protection.
        idle_action (PostSpacesSpaceIdCubesBodyIdleAction | Unset): What happens when the Cube has been idle for
            idleTimeoutMinutes: "stop" (the default) powers it off, "delete" deletes it, "pause" pauses it with its memory
            so it can carry on where it left off (see POST .../pause for what a pause is and its limits; if the pause fails
            three times the Cube is powered off instead). "delete" needs idleTimeoutMinutes to be set on the Cube, and is
            not allowed on a Cube with termination protection. "pause" needs idleTimeoutMinutes too. Default:
            PostSpacesSpaceIdCubesBodyIdleAction.STOP.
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
            API also counts as activity. Optional; an integer from 10 to 10080 (7 days) or null, anything else is rejected
            with 400.
        image (str | Unset): The image to boot, from GET /images. Required unless you send `snapshotId`; sending both is
            a 400, because a Cube created from a snapshot always boots the snapshot's image.
        labels (PostSpacesSpaceIdCubesBodyLabels | Unset): Key/value labels, up to 32 per Cube. Keys use lowercase
            letters, digits, dots, underscores and hyphens, 1 to 63 characters, start and end with a letter or digit, and
            can't start with "krova.". Values use letters, digits, dots, underscores and hyphens, up to 63 characters, and
            can be empty. Sending labels replaces all existing labels, and {} clears them.
        region (str | Unset): Region slug from /v1/regions. Optional: omit it, or pass `auto`, to let Krova place the
            Cube in any region with capacity.
        sandbox (bool | Unset): Shortcut for a disposable Cube. It deletes itself after 24 hours, and automatic
            snapshots and the backup kept on delete are off. Anything else you send in the same request wins over the
            shortcut, but a sandbox must still delete itself: keep the 24-hour deadline, or send deleteWhenStopped true or
            idleAction "delete" in place of it. On a PATCH, false makes the Cube permanent: the auto-delete is removed and
            automatic snapshots and the backup kept on delete are turned back on. false can't be sent with deleteAfter,
            deleteWhenStopped true or idleAction "delete". A response shows true when the Cube will delete itself in any of
            those ways.
        snapshot_id (str | Unset): The id of a completed snapshot to create the Cube from, instead of from a fresh
            image. The new Cube boots the snapshot's image with the snapshot's disk contents, so `image` can't be sent with
            it (400). `resources.diskGb` is optional and can't be smaller than the source Cube's disk. `userData` can't be
            sent with it (400), because the new Cube starts from the snapshot's disk and never runs it. The snapshot must be
            in this space and `complete` (422 if not; 404 if it isn't in this space). A clone reads the source Cube's disk,
            so the caller needs `cube.manage` as well as `cube.create` (403 without it), and access to the snapshot's source
            Cube. A source Cube that Krova has suspended can't be cloned (403). The plan, create-rate and credit checks of a
            normal create apply, and `Idempotency-Key` works as on a normal create. The new Cube's `sshUser` is the source
            Cube's. Any snapshot can be the source; mark a manual one as a template with PATCH .../snapshots/{snapshotId} to
            find it again with GET /spaces/{spaceId}/templates. Legacy Cube surface: an app-platform Cube is refused with
            404 and `code: "wrong_product_mode"` before any work, because app data lives on the Cube's separate data disk,
            which snapshots, clones, backups, imports and transfers do not copy.
        termination_protection (bool | Unset): Create the Cube with termination protection already on, so it is never
            briefly deletable between create and a follow-up PATCH. Optional; anything other than a boolean is rejected with
            400. Default: False.
        user_data (str | Unset): cloud-init script (max 16 KB, optional). Can't be sent with `snapshotId` (400): a Cube
            created from a snapshot starts from the snapshot's disk and never runs it.
    """

    name: str
    resources: PostSpacesSpaceIdCubesBodyResources
    ssh_public_key: str
    auto_snapshots: bool | Unset = True
    backup_on_delete: bool | Unset = True
    billing: PostSpacesSpaceIdCubesBodyBilling | Unset = UNSET
    delete_after: int | None | Unset = UNSET
    delete_when_stopped: bool | Unset = UNSET
    idle_action: PostSpacesSpaceIdCubesBodyIdleAction | Unset = (
        PostSpacesSpaceIdCubesBodyIdleAction.STOP
    )
    idle_timeout_minutes: int | None | Unset = UNSET
    image: str | Unset = UNSET
    labels: PostSpacesSpaceIdCubesBodyLabels | Unset = UNSET
    region: str | Unset = UNSET
    sandbox: bool | Unset = UNSET
    snapshot_id: str | Unset = UNSET
    termination_protection: bool | Unset = False
    user_data: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        resources = self.resources.to_dict()

        ssh_public_key = self.ssh_public_key

        auto_snapshots = self.auto_snapshots

        backup_on_delete = self.backup_on_delete

        billing: str | Unset = UNSET
        if not isinstance(self.billing, Unset):
            billing = self.billing.value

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

        image = self.image

        labels: dict[str, Any] | Unset = UNSET
        if not isinstance(self.labels, Unset):
            labels = self.labels.to_dict()

        region = self.region

        sandbox = self.sandbox

        snapshot_id = self.snapshot_id

        termination_protection = self.termination_protection

        user_data = self.user_data

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "name": name,
                "resources": resources,
                "sshPublicKey": ssh_public_key,
            }
        )
        if auto_snapshots is not UNSET:
            field_dict["autoSnapshots"] = auto_snapshots
        if backup_on_delete is not UNSET:
            field_dict["backupOnDelete"] = backup_on_delete
        if billing is not UNSET:
            field_dict["billing"] = billing
        if delete_after is not UNSET:
            field_dict["deleteAfter"] = delete_after
        if delete_when_stopped is not UNSET:
            field_dict["deleteWhenStopped"] = delete_when_stopped
        if idle_action is not UNSET:
            field_dict["idleAction"] = idle_action
        if idle_timeout_minutes is not UNSET:
            field_dict["idleTimeoutMinutes"] = idle_timeout_minutes
        if image is not UNSET:
            field_dict["image"] = image
        if labels is not UNSET:
            field_dict["labels"] = labels
        if region is not UNSET:
            field_dict["region"] = region
        if sandbox is not UNSET:
            field_dict["sandbox"] = sandbox
        if snapshot_id is not UNSET:
            field_dict["snapshotId"] = snapshot_id
        if termination_protection is not UNSET:
            field_dict["terminationProtection"] = termination_protection
        if user_data is not UNSET:
            field_dict["userData"] = user_data

        return field_dict

    @classmethod
    def from_dict(cls, src_dict: Mapping[str, Any]) -> Self:
        from ..models.post_spaces_space_id_cubes_body_labels import (
            PostSpacesSpaceIdCubesBodyLabels,
        )
        from ..models.post_spaces_space_id_cubes_body_resources import (
            PostSpacesSpaceIdCubesBodyResources,
        )

        d = dict(src_dict)
        name = d.pop("name")

        resources = PostSpacesSpaceIdCubesBodyResources.from_dict(d.pop("resources"))

        ssh_public_key = d.pop("sshPublicKey")

        auto_snapshots = d.pop("autoSnapshots", UNSET)

        backup_on_delete = d.pop("backupOnDelete", UNSET)

        _billing = d.pop("billing", UNSET)
        billing: PostSpacesSpaceIdCubesBodyBilling | Unset
        if isinstance(_billing, Unset):
            billing = UNSET
        else:
            billing = PostSpacesSpaceIdCubesBodyBilling(_billing)

        def _parse_delete_after(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        delete_after = _parse_delete_after(d.pop("deleteAfter", UNSET))

        delete_when_stopped = d.pop("deleteWhenStopped", UNSET)

        _idle_action = d.pop("idleAction", UNSET)
        idle_action: PostSpacesSpaceIdCubesBodyIdleAction | Unset
        if isinstance(_idle_action, Unset):
            idle_action = UNSET
        else:
            idle_action = PostSpacesSpaceIdCubesBodyIdleAction(_idle_action)

        def _parse_idle_timeout_minutes(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        idle_timeout_minutes = _parse_idle_timeout_minutes(
            d.pop("idleTimeoutMinutes", UNSET)
        )

        image = d.pop("image", UNSET)

        _labels = d.pop("labels", UNSET)
        labels: PostSpacesSpaceIdCubesBodyLabels | Unset
        if isinstance(_labels, Unset):
            labels = UNSET
        else:
            labels = PostSpacesSpaceIdCubesBodyLabels.from_dict(_labels)

        region = d.pop("region", UNSET)

        sandbox = d.pop("sandbox", UNSET)

        snapshot_id = d.pop("snapshotId", UNSET)

        termination_protection = d.pop("terminationProtection", UNSET)

        user_data = d.pop("userData", UNSET)

        post_spaces_space_id_cubes_body = cls(
            name=name,
            resources=resources,
            ssh_public_key=ssh_public_key,
            auto_snapshots=auto_snapshots,
            backup_on_delete=backup_on_delete,
            billing=billing,
            delete_after=delete_after,
            delete_when_stopped=delete_when_stopped,
            idle_action=idle_action,
            idle_timeout_minutes=idle_timeout_minutes,
            image=image,
            labels=labels,
            region=region,
            sandbox=sandbox,
            snapshot_id=snapshot_id,
            termination_protection=termination_protection,
            user_data=user_data,
        )

        post_spaces_space_id_cubes_body.additional_properties = d
        return post_spaces_space_id_cubes_body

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
