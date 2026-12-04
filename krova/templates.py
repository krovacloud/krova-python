"""Templates: snapshots kept to create new Cubes from."""

from __future__ import annotations

from ._generated.api.templates import (
    delete_spaces_space_id_templates_snapshot_id as _delete_template,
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

    A template is a snapshot with ``is_template`` set (``snapshots.set_template``). It outlives
    its source Cube, and retention and automatic pruning never remove it. Create a Cube from one
    with ``cubes.create(snapshot_id=template.id, ...)``.
    """

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list(self) -> list[Snapshot]:
        """List the Space's templates, including ones whose source Cube is gone
        (``source_cube_id`` is then ``None``)."""
        response = self._transport.call(_list_templates, self._space_id)
        return GetSpacesSpaceIdTemplatesResponse200.from_dict(response.json()).templates

    def delete(self, snapshot_id: str) -> None:
        """Delete a template. This deletes the snapshot itself."""
        self._transport.call(_delete_template, self._space_id, snapshot_id)
