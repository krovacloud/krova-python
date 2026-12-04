"""TCP port mappings of a Cube: list, add and delete."""

from __future__ import annotations

from collections.abc import Sequence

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
from ._http import Transport


class TcpMappings:
    """``client.tcp_mappings``: the public TCP ports of a Space's Cubes."""

    def __init__(self, transport: Transport, space_id: str) -> None:
        self._transport = transport
        self._space_id = space_id

    def list(self, cube_id: str) -> list[TcpMapping]:
        """List a Cube's TCP mappings, including the platform SSH one."""
        response = self._transport.call(_list_mappings, self._space_id, cube_id)
        return GetSpacesSpaceIdCubesCubeIdTcpMappingsResponse200.from_dict(
            response.json()
        ).tcp_mappings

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
