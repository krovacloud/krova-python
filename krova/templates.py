"""Templates: snapshots kept to create new Cubes from."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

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
from ._http import Transport, complete_page

# The most items the API returns per page.
_MAX_PAGE_SIZE = 100


@dataclass(frozen=True)
class TemplatePage:
    """One page of ``Templates.list_page``: the templates on it and where it sits in the list."""

    templates: list[Snapshot]
    page: int
    limit: int
    total: int
    total_pages: int


class Templates:
    """``client.templates``: the Space's templates.

    A template is a snapshot with ``is_template`` set (``snapshots.set_template``). Retention and
    automatic pruning never remove it, but deleting its source Cube deletes it. Create a Cube
    from one with ``cubes.create(snapshot_id=template.id, ...)``.
    """

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list_page(
        self,
        *,
        page: int | None = None,
        limit: int | None = None,
        labels: Mapping[str, str] | None = None,
    ) -> TemplatePage:
        """Fetch one page of the Space's templates, newest first, with its place in the list.

        Leave ``page`` and ``limit`` out to take the API's defaults (page 1, 10 per page); the
        API clamps ``limit`` to 1 to 100. ``labels`` keeps only the templates that carry every
        pair, matched exactly, for example ``labels={"spec-hash": "h1-..."}`` to find the
        template built for one setup. The API answers 503 while it is still applying an update
        that adds snapshot labels; it never returns the unfiltered list, so try again. For every
        template, call ``list`` instead.
        """
        terms = UNSET if not labels else [f"{key}={value}" for key, value in labels.items()]
        response = self._transport.call(
            _list_templates,
            self._space_id,
            page=UNSET if page is None else page,
            limit=UNSET if limit is None else limit,
            label=terms,
        )
        data = response.json()
        if "pagination" not in data:
            data["pagination"] = complete_page(data["templates"])
        parsed = GetSpacesSpaceIdTemplatesResponse200.from_dict(data)
        return TemplatePage(
            templates=parsed.templates,
            page=parsed.pagination.page,
            limit=parsed.pagination.limit,
            total=parsed.pagination.total,
            total_pages=parsed.pagination.total_pages,
        )

    def list(self, *, labels: Mapping[str, str] | None = None) -> list[Snapshot]:
        """List every template in the Space, newest first.

        The API returns 10 templates per page unless asked for more, so this reads each page at
        100 until the last one. ``labels`` keeps only the templates that carry every pair, matched
        exactly, for example ``labels={"spec-hash": "h1-..."}`` to find the template built for one
        setup; it applies to every page. The API answers 503 while it is still applying an update
        that adds snapshot labels; it never returns the unfiltered list, so try again.

        The pages are read one after another, so a template added or removed while the walk runs
        shifts the later ones: one that moves down a page is seen twice and returned once, and one
        that moves up a page can be missed. Call ``list`` again if templates are changing while
        you read them.
        """
        templates: dict[str, Snapshot] = {}
        page = 1
        while True:
            result = self.list_page(page=page, limit=_MAX_PAGE_SIZE, labels=labels)
            for template in result.templates:
                templates.setdefault(template.id, template)
            if page >= result.total_pages:
                return list(templates.values())
            page += 1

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
