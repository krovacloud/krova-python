"""Point your local ``docker`` command at the Docker engine on a Cube.

Krova has no Docker API: the Docker CLI reaches the Cube's engine over the Cube's own SSH, with
``DOCKER_HOST=ssh://...``. This module builds what that needs and writes nothing itself:

- an ``ssh_config`` entry (``ssh_config``) that holds the Cube's address, port, user, your key and
  the pinned host keys, and
- the matching ``known_hosts`` lines (``known_hosts``).

Why a config entry and not a plain ``ssh://user@host:port`` URL: Docker runs the system ``ssh`` as
``ssh -l <user> -p <port> -o ConnectTimeout=30 -T -- <host> docker system dial-stdio`` (checked
against Docker CLI 29.8.2 by the Node SDK) and has no way to add ``-i``, ``-F`` or ``-o``. A host
key can then only be checked against your own ``~/.ssh/known_hosts``, and without it the first
connection has nothing to trust. The URL therefore names only an alias, and the alias resolves
through the entry, which pins the keys Krova reports for the Cube.

Put ``ssh_config`` in a file of its own and have your ``~/.ssh/config`` include it (``Include
<file>``, at the top, before any ``Host`` line). Do not paste it into your own file. Save
``known_hosts`` at the path you gave as ``known_hosts_file``.

Example::

    host = docker_host(cube, known_hosts_file="/home/me/.config/krova/docker/known_hosts")
    host.env  # "DOCKER_HOST=ssh://krova-<cube id>"

Bind mounts in ``docker run -v`` resolve on the Cube, not on your machine: sync the folder first
(``shell.files.sync``) and mount the path on the Cube.
"""

from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

from .errors import SshError

if TYPE_CHECKING:
    from .cubes import SshInfo

# Every alias starts with ``krova-``, so a Cube alias can never shadow a host you ssh to yourself.
_ALIAS = re.compile(r"krova-[a-z0-9][a-z0-9-]{0,56}")
_DNS_NAME = re.compile(
    r"(?=.{1,253}$)[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*"
)
_USER = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._-]{0,63}")
_KEY_TYPE = re.compile(r"[a-z0-9][a-z0-9@.-]{0,63}")
_KEY_BLOB = re.compile(r"[A-Za-z0-9+/]+={0,2}")
# A path that goes between double quotes in ssh_config: no quote, backslash, percent sign or
# control character (``%`` starts a token that ssh expands).
_BAD_PATH = re.compile(r'["\\%\x00-\x1f\x7f]')


@dataclass(frozen=True)
class DockerHost:
    """What Docker needs to reach one Cube.

    ``alias`` is the ``Host`` alias, ``url`` is ``ssh://<alias>`` (what ``DOCKER_HOST`` and
    ``docker context create --docker host=...`` take) and ``env`` is ``DOCKER_HOST=<url>``.
    ``ssh_config`` is the entry and ``known_hosts`` the pinned host key lines, each ending in a
    newline.
    """

    alias: str
    url: str
    env: str
    ssh_config: str
    known_hosts: str


class _CubeLike(Protocol):
    @property
    def id(self) -> str: ...

    def ssh(self) -> SshInfo: ...


def default_docker_alias(cube_id: str) -> str:
    """The alias used when none is given: ``krova-`` and the Cube id, lowercased, with anything
    but ``a-z0-9`` turned into ``-``, at most 63 characters."""
    slug = re.sub(r"[^a-z0-9]+", "-", cube_id.lower()).strip("-")
    return f"krova-{slug}"[:63].rstrip("-")


def _check_config_path(label: str, path: object) -> str:
    if not isinstance(path, str) or path == "" or len(path) > 4096 or _BAD_PATH.search(path):
        raise ValueError(
            f"{label} must be a path of at most 4096 characters with no quote, backslash, "
            "percent sign or control character."
        )
    return path


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return False
    # An IPv6 address may carry a zone (``fe80::1%eth0``); ``%`` is a token in ssh_config.
    return "%" not in host


def build_docker_host(
    info: SshInfo,
    cube_id: str,
    *,
    known_hosts_file: str,
    identity_file: str | None = None,
    alias: str | None = None,
) -> DockerHost:
    """Build the Docker host for a Cube from its SSH info. Pure: nothing is read or written.

    ``known_hosts_file`` is where you are going to save ``known_hosts``; the entry points at it.
    ``identity_file`` is the private key file for the entry; without it ssh picks a key itself.
    ``alias`` is ``krova-`` followed by 1 to 57 of ``a-z``, ``0-9`` and ``-``, starting with a
    letter or digit; the default is ``krova-<cube id>``. Everything that lands in the config text
    is checked first, so a hostile value from the API (or a bad path) cannot add a line such as
    ``ProxyCommand``: a bad alias or path raises ``ValueError``, a bad address, user, port or host
    key raises ``SshError``.
    """
    chosen = default_docker_alias(cube_id) if alias is None else alias
    if not isinstance(chosen, str) or not _ALIAS.fullmatch(chosen):
        raise ValueError(
            "alias must be krova- followed by 1 to 57 characters of a-z, 0-9 and -, "
            "starting with a letter or digit."
        )
    known_hosts_path = _check_config_path("known_hosts_file", known_hosts_file)
    identity_path = (
        None if identity_file is None else _check_config_path("identity_file", identity_file)
    )

    host = info.host
    if host is None or host == "":
        raise SshError("This Cube has no SSH address yet. Wait for it to finish starting.")
    if not isinstance(host, str) or not (_is_ip(host) or _DNS_NAME.fullmatch(host)):
        raise SshError("The Cube's SSH address is not an IP address or a DNS name.")
    if not isinstance(info.user, str) or not _USER.fullmatch(info.user):
        raise SshError("The Cube's SSH user is not a plain user name.")
    port = info.port
    if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
        raise SshError("The Cube's SSH port is not a port number.")
    if not info.host_keys:
        raise SshError(
            "Krova has no host key for this Cube, so there is nothing to pin. "
            "Docker over SSH needs a pinned host key."
        )
    field = host if port == 22 else f"[{host}]:{port}"
    pinned = []
    for key in info.host_keys:
        if not _KEY_TYPE.fullmatch(key.type) or not _KEY_BLOB.fullmatch(key.key):
            raise SshError("The Cube's host key is not in the expected form.")
        pinned.append(f"{field} {key.type} {key.key}\n")

    lines = [
        f"Host {chosen}",
        f"  HostName {host}",
        f"  Port {port}",
        f"  User {info.user}",
        *(
            []
            if identity_path is None
            else [f'  IdentityFile "{identity_path}"', "  IdentitiesOnly yes"]
        ),
        f'  UserKnownHostsFile "{known_hosts_path}"',
        "  StrictHostKeyChecking yes",
        # The Docker engine on a Cube must never see your ssh agent.
        "  ForwardAgent no",
    ]
    url = f"ssh://{chosen}"
    return DockerHost(
        alias=chosen,
        url=url,
        env=f"DOCKER_HOST={url}",
        ssh_config="\n".join(lines) + "\n",
        known_hosts="".join(pinned),
    )


def docker_host(
    cube: _CubeLike,
    *,
    known_hosts_file: str,
    identity_file: str | None = None,
    alias: str | None = None,
) -> DockerHost:
    """The Docker host for a Cube. The address and host keys come from ``cube.ssh()``, so it
    only works for a Cube your API key can reach. See ``build_docker_host`` for the arguments."""
    return build_docker_host(
        cube.ssh(),
        cube.id,
        known_hosts_file=known_hosts_file,
        identity_file=identity_file,
        alias=alias,
    )
