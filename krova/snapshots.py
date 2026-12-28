"""Snapshots of a Cube: list, create, mark as a template, delete and restore."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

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
from ._http import Transport, complete_page

# The most items the API returns per page.
_MAX_PAGE_SIZE = 100


@dataclass(frozen=True)
class SnapshotPage:
    """One page of ``Snapshots.list_page``: the snapshots on it and where they sit in the list."""

    snapshots: list[Snapshot]
    page: int
    limit: int
    total: int
    total_pages: int


class Snapshots:
    """``client.snapshots``: disk snapshots of a Space's Cubes."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list_page(
        self,
        cube_id: str,
        *,
        page: int | None = None,
        limit: int | None = None,
    ) -> SnapshotPage:
        """Fetch one page of a Cube's snapshots, automatic ones included, with its place in list.

        Leave ``page`` and ``limit`` out to take the API's defaults (page 1, 10 per page); the
        API clamps ``limit`` to 1 to 100. For every snapshot, call ``list`` instead.
        """
        response = self._transport.call(
            _list_snapshots,
            self._space_id,
            cube_id,
            page=UNSET if page is None else page,
            limit=UNSET if limit is None else limit,
        )
        data = response.json()
        if "pagination" not in data:
            data["pagination"] = complete_page(data["snapshots"])
        parsed = GetSpacesSpaceIdCubesCubeIdSnapshotsResponse200.from_dict(data)
        return SnapshotPage(
            snapshots=parsed.snapshots,
            page=parsed.pagination.page,
            limit=parsed.pagination.limit,
            total=parsed.pagination.total,
            total_pages=parsed.pagination.total_pages,
        )

    def list(self, cube_id: str) -> list[Snapshot]:
        """List every snapshot of a Cube, automatic ones included.

        The API returns 10 snapshots per page unless asked for more, so this reads each page at
        100 until the last one. The pages are read one after another, so a snapshot added or
        removed while the walk runs shifts the later ones: one that moves down a page is seen
        twice and returned once, and one that moves up a page can be missed. Call ``list`` again
        if snapshots are changing while you read them.
        """
        snapshots: dict[str, Snapshot] = {}
        page = 1
        while True:
            result = self.list_page(cube_id, page=page, limit=_MAX_PAGE_SIZE)
            for snapshot in result.snapshots:
                snapshots.setdefault(snapshot.id, snapshot)
            if page >= result.total_pages:
                return list(snapshots.values())
            page += 1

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
