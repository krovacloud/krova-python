"""Templates: snapshots kept to create new Cubes from."""

from __future__ import annotations

from ._generated.api.snapshots import (
    delete_spaces_space_id_cubes_cube_id_snapshots_snapshot_id as _delete_snapshot,
)
from ._generated.api.templates import (
    get_spaces_space_id_templates as _list_templates,
)
from ._generated.models.get_spaces_space_id_templates_response_200 import (
    GetSpacesSpaceIdTemplatesResponse200,
)
from ._generated.models.snapshot import Snapshot
from ._http import Transport


class Templates:
    """``client.templates``: the Space's templates.

    A template is a snapshot with ``is_template`` set (``snapshots.set_template``). Retention and
    automatic pruning never remove it, but deleting its source Cube deletes it. Create a Cube
    from one with ``cubes.create(snapshot_id=template.id, ...)``.
    """

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list(self) -> list[Snapshot]:
        """List the Space's templates, newest first. The API does not page this list."""
        response = self._transport.call(_list_templates, self._space_id)
        return GetSpacesSpaceIdTemplatesResponse200.from_dict(response.json()).templates

    def delete(self, template: Snapshot | str, *, source_cube_id: str | None = None) -> None:
        """Delete a template. This deletes the snapshot itself.

        There is no template-only route: the call is the snapshot delete,
        ``DELETE /cubes/{source_cube_id}/snapshots/{id}``. Pass a template from ``list()`` and its
        ``source_cube_id`` is used, or pass the snapshot id with ``source_cube_id=``. Raises
        ``ValueError`` before anything is sent when the Cube id is not known.
        """
        if isinstance(template, str):
            snapshot_id, cube_id = template, source_cube_id
        else:
            snapshot_id = template.id
            cube_id = source_cube_id or (
                template.source_cube_id if isinstance(template.source_cube_id, str) else None
            )
        if not cube_id:
            raise ValueError(
                "templates.delete needs the template's source_cube_id: pass a template from "
                "templates.list() or give source_cube_id="
            )
        self._transport.call(_delete_snapshot, self._space_id, cube_id, snapshot_id)
