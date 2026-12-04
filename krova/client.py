"""The ``Krova`` client."""

from __future__ import annotations

import os
from types import TracebackType

import httpx

from ._generated.api.spaces import get_space as _get_space
from ._generated.models.space import Space
from ._http import Transport
from .backups import Backups, BackupShares
from .catalog import Catalog
from .cubes import Cubes
from .domains import Domains
from .imports import Imports
from .snapshots import Snapshots
from .tcp_mappings import TcpMappings
from .templates import Templates
from .webhooks import Webhooks

DEFAULT_BASE_URL = "https://krova.cloud"


def _resolve_base_url(base_url: str | None) -> str:
    """The argument, then ``KROVA_BASE_URL``, then ``DEFAULT_BASE_URL``; blank counts as unset."""
    for candidate in (base_url, os.environ.get("KROVA_BASE_URL")):
        if candidate and candidate.strip():
            return candidate.strip()
    return DEFAULT_BASE_URL


class Krova:
    """Client for the Krova Cloud API, scoped to one Space.

    ``api_key`` and ``space_id`` fall back to the ``KROVA_API_KEY`` and ``KROVA_SPACE_ID``
    environment variables, the same ones the Krova CLI reads. ``base_url`` is optional: it falls
    back to ``KROVA_BASE_URL``, then to ``https://krova.cloud``, and a blank value counts as unset.
    It may be the site origin (``/api/v1`` is added for you) or a URL that already ends in
    ``/api/v1``. ``client.base_url`` holds the value as resolved, before ``/api/v1`` is added.
    ``transport`` replaces the HTTP transport, which is how the tests run without a network.

    Resources hang off the client: ``cubes``, ``domains``, ``tcp_mappings``, ``snapshots``,
    ``templates``, ``backups``, ``backup_shares``, ``imports``, ``webhooks`` and ``catalog``, plus
    ``get_space()``. The Cube-level ones take the Cube's id. Commands and files run through a
    Cube's SSH connection: ``client.cubes.connect(...)`` returns a ``CubeShell`` with ``run`` and
    ``files``.
    """

    cubes: Cubes
    domains: Domains
    tcp_mappings: TcpMappings
    snapshots: Snapshots
    templates: Templates
    backups: Backups
    backup_shares: BackupShares
    imports: Imports
    webhooks: Webhooks
    catalog: Catalog
    space_id: str
    base_url: str

    def __init__(
        self,
        api_key: str | None = None,
        space_id: str | None = None,
        base_url: str | None = None,
        *,
        timeout: float = 30.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        resolved_key = api_key or os.environ.get("KROVA_API_KEY")
        resolved_space = space_id or os.environ.get("KROVA_SPACE_ID")
        if not resolved_key:
            raise ValueError("No API key: pass api_key or set KROVA_API_KEY")
        if not resolved_space:
            raise ValueError("No Space: pass space_id or set KROVA_SPACE_ID")
        self.space_id = resolved_space
        self.base_url = _resolve_base_url(base_url)
        self._transport = Transport(
            api_key=resolved_key, base_url=self.base_url, timeout=timeout, transport=transport
        )
        self.cubes = Cubes(self._transport, resolved_space)
        self.domains = Domains(self._transport, resolved_space)
        self.tcp_mappings = TcpMappings(self._transport, resolved_space)
        self.snapshots = Snapshots(self._transport, resolved_space)
        self.templates = Templates(self._transport, resolved_space)
        self.backups = Backups(self._transport, resolved_space)
        self.backup_shares = BackupShares(self._transport, resolved_space)
        self.imports = Imports(self._transport, resolved_space, transport)
        self.webhooks = Webhooks(self._transport, resolved_space)
        self.catalog = Catalog(self._transport)

    def get_space(self) -> Space:
        """The Space this API key is scoped to: its id, name and plan tier, plus the key's own
        name and expiry. The API resolves it from the key alone, so it needs no ``space_id``."""
        response = self._transport.call(_get_space)
        return Space.from_dict(response.json())

    def close(self) -> None:
        self._transport.close()

    def __enter__(self) -> Krova:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()
