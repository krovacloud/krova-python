"""Templates: snapshots kept to create new Cubes from."""

from __future__ import annotations

from collections.abc import Mapping

from ._generated.api.snapshots import (
    delete_spaces_space_id_cubes_cube_id_snapshots_snapshot_id as _delete_snapshot,
)
from ._generated.api.snapshots import (
    get_spaces_space_id_templates as _list_templates,
)
from ._generated.models.get_spaces_space_id_templates_response_200 import (
    GetSpacesSpaceIdTemplatesResponse200,
)
from ._generated.models.snapshot import Snapshot
from ._generated.types import UNSET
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

    def list(self, *, labels: Mapping[str, str] | None = None) -> list[Snapshot]:
        """List the Space's templates, newest first. The API does not page this list.

        ``labels`` keeps only the templates that carry every pair, matched exactly, for example
        ``labels={"spec-hash": "h1-..."}`` to find the template built for one setup. The API
        answers 503 while it is still applying an update that adds snapshot labels; it never
        returns the unfiltered list, so try again.
        """
        terms = UNSET if not labels else [f"{key}={value}" for key, value in labels.items()]
        response = self._transport.call(_list_templates, self._space_id, label=terms)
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
