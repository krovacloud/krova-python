"""TCP port mappings of a Cube: list, add and delete."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from ._generated.api.tcp_mappings import (
    delete_spaces_space_id_cubes_cube_id_tcp_mappings_mapping_id as _delete_mapping,
)
from ._generated.api.tcp_mappings import (
    get_spaces_space_id_cubes_cube_id_tcp_mappings as _list_mappings,
)
from ._generated.api.tcp_mappings import (
    post_spaces_space_id_cubes_cube_id_tcp_mappings as _create_mapping,
)
from ._generated.models.get_spaces_space_id_cubes_cube_id_tcp_mappings_response_200 import (
    GetSpacesSpaceIdCubesCubeIdTcpMappingsResponse200,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_tcp_mappings_body import (
    PostSpacesSpaceIdCubesCubeIdTcpMappingsBody,
)
from ._generated.models.post_spaces_space_id_cubes_cube_id_tcp_mappings_response_201 import (
    PostSpacesSpaceIdCubesCubeIdTcpMappingsResponse201,
)
from ._generated.models.tcp_mapping import TcpMapping
from ._generated.types import UNSET
from ._http import Transport, complete_page

# The most items the API returns per page.
_MAX_PAGE_SIZE = 100


@dataclass(frozen=True)
class TcpMappingPage:
    """One page of ``TcpMappings.list_page``: the mappings on it and where they sit."""

    tcp_mappings: list[TcpMapping]
    page: int
    limit: int
    total: int
    total_pages: int


class TcpMappings:
    """``client.tcp_mappings``: the public TCP ports of a Space's Cubes."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list_page(
        self,
        cube_id: str,
        *,
        page: int | None = None,
        limit: int | None = None,
    ) -> TcpMappingPage:
        """Fetch one page of a Cube's TCP mappings, with their place in the whole list.

        Leave ``page`` and ``limit`` out to take the API's defaults (page 1, 10 per page); the
        API clamps ``limit`` to 1 to 100. For every mapping, call ``list`` instead.
        """
        response = self._transport.call(
            _list_mappings,
            self._space_id,
            cube_id,
            page=UNSET if page is None else page,
            limit=UNSET if limit is None else limit,
        )
        data = response.json()
        if "pagination" not in data:
            data["pagination"] = complete_page(data["tcpMappings"])
        parsed = GetSpacesSpaceIdCubesCubeIdTcpMappingsResponse200.from_dict(data)
        return TcpMappingPage(
            tcp_mappings=parsed.tcp_mappings,
            page=parsed.pagination.page,
            limit=parsed.pagination.limit,
            total=parsed.pagination.total,
            total_pages=parsed.pagination.total_pages,
        )

    def list(self, cube_id: str) -> list[TcpMapping]:
        """List every TCP mapping of a Cube, including the platform SSH one.

        The API returns 10 mappings per page unless asked for more, so this reads each page at
        100 until the last one. The pages are read one after another, so a mapping added or
        removed while the walk runs shifts the later ones: one that moves down a page is seen
        twice and returned once, and one that moves up a page can be missed. Call ``list`` again
        if mappings are changing while you read them.
        """
        mappings: dict[str, TcpMapping] = {}
        page = 1
        while True:
            result = self.list_page(cube_id, page=page, limit=_MAX_PAGE_SIZE)
            for mapping in result.tcp_mappings:
                mappings.setdefault(mapping.id, mapping)
            if page >= result.total_pages:
                return list(mappings.values())
            page += 1

    def create(
        self,
        cube_id: str,
        *,
        cube_port: int,
        label: str | None = None,
        whitelisted_ips: Sequence[str] | None = None,
        udp_enabled: bool | None = None,
        idempotency_key: str | None = None,
    ) -> TcpMapping:
        """Publish a port of the Cube on a host port Krova allocates (``mapping.host_port``).

        ``label`` is an optional human label. ``whitelisted_ips`` lists the IPs or CIDRs allowed to
        reach the port; leave it out or pass an empty list to keep the port open to the internet.
        ``udp_enabled`` also forwards UDP on the port (the API default is true). An
        ``idempotency_key`` makes a retried create return the original mapping.
        """
        body = PostSpacesSpaceIdCubesCubeIdTcpMappingsBody(
            cube_port=cube_port,
            label=UNSET if label is None else label,
            whitelisted_ips=UNSET if whitelisted_ips is None else list(whitelisted_ips),
            # The generated model defaults udp_enabled to true; leave it out so the API decides.
            udp_enabled=UNSET if udp_enabled is None else udp_enabled,
        )
        response = self._transport.call(
            _create_mapping,
            self._space_id,
            cube_id,
            body=body,
            idempotency_key=UNSET if idempotency_key is None else idempotency_key,
        )
        return PostSpacesSpaceIdCubesCubeIdTcpMappingsResponse201.from_dict(
            response.json()
        ).tcp_mapping

    def delete(self, cube_id: str, mapping_id: str) -> None:
        """Remove a TCP mapping."""
        self._transport.call(_delete_mapping, self._space_id, cube_id, mapping_id)
