"""Snapshots of a Cube: list, create, mark as a template, delete and restore."""

from __future__ import annotations

from collections.abc import Mapping

from ._generated.api.snapshots import (
    delete_spaces_space_id_cubes_cube_id_snapshots_snapshot_id as _delete_snapshot,
)
from ._generated.api.snapshots import (
    get_spaces_space_id_cubes_cube_id_snapshots as _list_snapshots,
)
from ._generated.api.snapshots import (
    patch_spaces_space_id_cubes_cube_id_snapshots_snapshot_id as _patch_snapshot,
)
from ._generated.api.snapshots import (
    post_spaces_space_id_cubes_cube_id_restore as _restore,
)
from ._generated.api.snapshots import (
    post_spaces_space_id_cubes_cube_id_snapshots as _create_snapshot,
)
from ._generated.models.get_spaces_space_id_cubes_cube_id_snapshots_response_200 import (
    GetSpacesSpaceIdCubesCubeIdSnapshotsResponse200,
)
from ._generated.models.patch_spaces_space_id_cubes_cube_id_snapshots_snapshot_id_body import (
    PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody,
)
from ._generated.models.patch_spaces_space_id_cubes_cube_id_snapshots_snapshot_id_body_labels import (  # noqa: E501
    PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBodyLabels,
)
from ._generated.models.patch_spaces_space_id_cubes_cube_id_snapshots_snapshot_id_response_200 import (  # noqa: E501
    PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_restore_body import (
    PostSpacesSpaceIdCubesCubeIdRestoreBody,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_snapshots_body import (
    PostSpacesSpaceIdCubesCubeIdSnapshotsBody,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_snapshots_response_201 import (
    PostSpacesSpaceIdCubesCubeIdSnapshotsResponse201,
)
from ._generated.models.snapshot import Snapshot
from ._generated.types import UNSET
from ._http import Transport


class Snapshots:
    """``client.snapshots``: disk snapshots of a Space's Cubes."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list(self, cube_id: str) -> list[Snapshot]:
        """List a Cube's snapshots, automatic ones included."""
        response = self._transport.call(_list_snapshots, self._space_id, cube_id)
        return GetSpacesSpaceIdCubesCubeIdSnapshotsResponse200.from_dict(response.json()).snapshots

    def create(
        self,
        cube_id: str,
        *,
        name: str | None = None,
        idempotency_key: str | None = None,
    ) -> Snapshot:
        """Take a snapshot of a Cube. It starts out ``pending``; poll ``list`` for its status.

        A running Cube keeps writing while its disk is read, so databases and other changing
        files may not restore in a usable state. For a consistent copy, pause the Cube first and
        resume only once the snapshot is ``complete``. Powering off also works, but deletes a Cube
        that has ``delete_when_stopped`` on.

        An ``idempotency_key`` makes a retried create return the original snapshot.
        """
        body = UNSET if name is None else PostSpacesSpaceIdCubesCubeIdSnapshotsBody(name=name)
        response = self._transport.call(
            _create_snapshot,
            self._space_id,
            cube_id,
            body=body,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )
        return PostSpacesSpaceIdCubesCubeIdSnapshotsResponse201.from_dict(response.json()).snapshot

    def set_template(
        self,
        cube_id: str,
        snapshot_id: str,
        is_template: bool,
        *,
        labels: Mapping[str, str] | None = None,
    ) -> Snapshot:
        """Mark a snapshot as a template, or clear the mark, and return the snapshot.

        A template is a snapshot you keep to create new Cubes from
        (``cubes.create(snapshot_id=...)``). Retention and automatic pruning never remove a
        template. Deleting the source Cube deletes its templates. ``krova.templates.list()``
        lists them.

        ``labels`` replaces the snapshot's whole label set (``{}`` clears it); leave it out to
        keep the labels as they are. ``templates.list(labels=...)`` finds templates by them.
        """
        if not isinstance(is_template, bool):
            raise TypeError("is_template must be True or False")
        label_model = UNSET
        if labels is not None:
            label_model = PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBodyLabels()
            label_model.additional_properties = dict(labels)
        body = PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdBody(
            is_template=is_template, labels=label_model
        )
        response = self._transport.call(
            _patch_snapshot, self._space_id, cube_id, snapshot_id, body=body
        )
        return PatchSpacesSpaceIdCubesCubeIdSnapshotsSnapshotIdResponse200.from_dict(
            response.json()
        ).snapshot

    def delete(self, cube_id: str, snapshot_id: str) -> None:
        """Delete a snapshot."""
        self._transport.call(_delete_snapshot, self._space_id, cube_id, snapshot_id)

    def restore(
        self, cube_id: str, snapshot_id: str, *, idempotency_key: str | None = None
    ) -> None:
        """Queue a restore of the Cube from a snapshot. Same call as ``cubes.restore``."""
        body = PostSpacesSpaceIdCubesCubeIdRestoreBody(snapshot_id=snapshot_id)
        self._transport.call(
            _restore,
            self._space_id,
            cube_id,
            body=body,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )
