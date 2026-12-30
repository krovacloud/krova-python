"""The ``Krova`` client."""

from __future__ import annotations

import ipaddress
import os
from collections.abc import Mapping
from types import TracebackType
from typing import Any, Literal
from urllib.parse import urlsplit

import httpx

from ._generated.api.spaces import get_space as _get_space
from ._generated.models.space import Space
from ._http import DEFAULT_MAX_RETRIES, Transport
from .apps import Apps
from .backups import BackupDestinations, Backups, BackupShares
from .billing import Usage
from .catalog import Catalog
from .cubes import Cubes
from .databases import Databases
from .deployments import Deployments
from .domains import Domains
from .guest import CubeGuest, guest_path
from .imports import Imports
from .pool import SandboxPool
from .previews import Previews
from .projects import Projects
from .schedules import Schedules
from .snapshots import Snapshots
from .space_env import SpaceEnv
from .tcp_mappings import TcpMappings
from .templates import Templates
from .webhooks import Webhooks

DEFAULT_BASE_URL = "https://krova.cloud"


def _is_loopback(host: str | None) -> bool:
    """True for ``localhost`` and any loopback IP address (``127.0.0.0/8``, ``::1``)."""
    if not host:
        return False
    host = host.lower()
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _check_base_url(url: str, *, allow_insecure: bool) -> str:
    """Refuse a base URL that would send the API key in cleartext.

    ``https`` is always accepted, and ``http`` only to a loopback host or when
    ``allow_insecure`` says so (a local test server). Anything else, including a URL
    with no scheme, raises ``ValueError``. Only the scheme and host go into the message:
    a URL may carry credentials in its user info, which must not be echoed.
    """
    parts = urlsplit(url)
    if parts.hostname and (
        parts.scheme == "https"
        or (parts.scheme == "http" and (allow_insecure or _is_loopback(parts.hostname)))
    ):
        return url
    shown = f"{parts.scheme or 'no scheme'}://{parts.hostname or 'no host'}"
    raise ValueError(
        f"base_url must be https, or http only for a loopback host (localhost, 127.0.0.1, "
        f"::1): refusing {shown}. The API key travels in every request. "
        f"allow_insecure_base_url=True permits http for a local test server."
    )


def _resolve_base_url(base_url: str | None, *, allow_insecure: bool = False) -> str:
    """The argument, then ``KROVA_BASE_URL``, then ``DEFAULT_BASE_URL``; blank counts as unset.

    The resolved URL must be ``https``, or ``http`` to a loopback host (or anywhere when
    ``allow_insecure`` is set).
    """
    for candidate in (base_url, os.environ.get("KROVA_BASE_URL")):
        if candidate and candidate.strip():
            return _check_base_url(candidate.strip(), allow_insecure=allow_insecure)
    return DEFAULT_BASE_URL


class Krova:
    """Client for the Krova Cloud API, scoped to one Space.

    ``api_key`` and ``space_id`` fall back to the ``KROVA_API_KEY`` and ``KROVA_SPACE_ID``
    environment variables, the same ones the Krova CLI reads. ``base_url`` is optional: it falls
    back to ``KROVA_BASE_URL``, then to ``https://krova.cloud``, and a blank value counts as unset.
    It may be the site origin (``/api/v1`` is added for you) or a URL that already ends in
    ``/api/v1``. It must be ``https``, or ``http`` only to a loopback host (``localhost``,
    ``127.0.0.1``, ``::1``): the API key travels in every request, so a cleartext URL to any other
    host is refused. ``allow_insecure_base_url=True`` lifts that for a local test server.
    ``client.base_url`` holds the value as resolved, before ``/api/v1`` is added.
    ``transport`` replaces the HTTP transport, which is how the tests run without a network.
    ``max_retries`` (default 2) is how many times a call is sent again after a 429 or 503, waiting
    the ``Retry-After`` the API sends or else 0.5 s, 1 s, 2 s and so on, never more than 10 s;
    ``0`` turns retries off. Other statuses and network errors are not retried. ``auth_scheme``
    is how the key is presented: ``"x-api-key"`` (the default) sends ``X-API-KEY: <key>`` and
    ``"bearer"`` sends ``Authorization: Bearer <key>``, for a gateway that expects it.

    Resources hang off the client: ``cubes``, ``pool``, ``domains``, ``previews``, ``tcp_mappings``,
    ``snapshots``, ``templates``, ``backups``, ``backup_shares``, ``backup_destinations``,
    ``imports``, ``webhooks`` and ``catalog``, plus ``get_space()``. On an app-platform Space use
    ``apps``, ``space_env``, ``deployments``, ``projects``, ``databases``, ``schedules`` and
    ``usage`` (also ``billing``). The Cube-level ones take the Cube's id. Commands and files run
    through a Cube's SSH connection: ``client.cubes.connect(...)`` returns a ``CubeShell`` with
    ``run`` and ``files``.
    """

    cubes: Cubes
    pool: SandboxPool
    domains: Domains
    previews: Previews
    tcp_mappings: TcpMappings
    snapshots: Snapshots
    templates: Templates
    backups: Backups
    backup_shares: BackupShares
    backup_destinations: BackupDestinations
    imports: Imports
    webhooks: Webhooks
    catalog: Catalog
    apps: Apps
    space_env: SpaceEnv
    deployments: Deployments
    projects: Projects
    databases: Databases
    schedules: Schedules
    usage: Usage
    billing: Usage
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
        allow_insecure_base_url: bool = False,
        max_retries: int = DEFAULT_MAX_RETRIES,
        auth_scheme: Literal["x-api-key", "bearer"] = "x-api-key",
    ) -> None:
        resolved_key = api_key or os.environ.get("KROVA_API_KEY")
        resolved_space = space_id or os.environ.get("KROVA_SPACE_ID")
        if not resolved_key:
            raise ValueError("No API key: pass api_key or set KROVA_API_KEY")
        if not resolved_space:
            raise ValueError("No Space: pass space_id or set KROVA_SPACE_ID")
        self.space_id = resolved_space
        self._timeout = timeout
        self._http_transport = transport
        self._allow_insecure = allow_insecure_base_url
        self.base_url = _resolve_base_url(base_url, allow_insecure=allow_insecure_base_url)
        self._transport = Transport(
            api_key=resolved_key,
            base_url=self.base_url,
            timeout=timeout,
            transport=transport,
            max_retries=max_retries,
            auth_scheme=auth_scheme,
        )
        self.cubes = Cubes(self._transport, resolved_space)
        self.pool = SandboxPool(self._transport, resolved_space)
        self.domains = Domains(self._transport, resolved_space)
        self.previews = Previews(self._transport, resolved_space)
        self.tcp_mappings = TcpMappings(self._transport, resolved_space)
        self.snapshots = Snapshots(self._transport, resolved_space)
        self.templates = Templates(self._transport, resolved_space)
        self.backups = Backups(self._transport, resolved_space)
        self.backup_shares = BackupShares(self._transport, resolved_space)
        self.backup_destinations = BackupDestinations(self._transport, resolved_space)
        self.imports = Imports(self._transport, resolved_space, transport)
        self.webhooks = Webhooks(self._transport, resolved_space)
        self.catalog = Catalog(self._transport)
        self.apps = Apps(self._transport, resolved_space)
        self.space_env = SpaceEnv(self._transport, resolved_space)
        self.deployments = Deployments(self._transport, resolved_space)
        self.projects = Projects(self._transport, resolved_space)
        self.databases = Databases(self._transport, resolved_space)
        self.schedules = Schedules(self._transport, resolved_space)
        self.usage = Usage(self._transport, resolved_space)
        self.billing = self.usage

    def guest(self, cube_id: str) -> CubeGuest:
        """The exec and files API of one Cube: run commands and read and write files over
        HTTPS, without SSH. It needs an API key created with the Run commands and access files
        permission (``exec_access``), and a Cube that is running on a host with the guest
        gateway; otherwise each call raises ``GuestUnavailableError`` or another ``KrovaError``
        that says why, and SSH keeps working. Nothing is sent until the first call."""
        path = guest_path(self.space_id, cube_id)
        return CubeGuest(
            lambda: self._transport.request("POST", path),
            lambda url: _check_base_url(url, allow_insecure=self._allow_insecure),
            timeout=self._timeout,
            transport=self._http_transport,
        )

    def get_space(self) -> Space:
        """The Space this API key is scoped to: its id, name and plan (``tier`` is ``None`` for a
        Space with no plan), its Sandbox Pool (``pool``, or
        ``None`` when it has none; left out for a key limited to one Cube), plus the key's own
        name and expiry. The API resolves it from the key alone, so it needs no ``space_id``."""
        response = self._transport.call(_get_space)
        return Space.from_dict(response.json())

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: Any = None,
        headers: Mapping[str, str] | None = None,
    ) -> httpx.Response:
        """Call any API route by hand and return the ``httpx.Response``, whatever its status.

        The escape hatch for a route the typed methods do not cover yet. ``path`` is relative to
        ``/api/v1`` and starts with ``/``, for example ``"/spaces/spc_1/cubes"`` (a full URL is
        refused, so the key cannot go to another host, and so is a ``.`` or ``..`` segment). The
        key, the base URL and the retries on 429 and 503 apply as for every other call. Unlike
        them it never raises on an error
        status: check ``response.is_success``, or turn the response into the SDK's error with
        ``krova.errors.error_from_response(response)``.
        """
        extra: dict[str, Any] = {}
        if params is not None:
            extra["params"] = params
        if json is not None:
            extra["json"] = json
        if headers is not None:
            extra["headers"] = headers
        return self._transport.request(method, path, **extra)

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
