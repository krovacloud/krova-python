"""A real OpenSSH ``sshd`` on a loopback port, run as the current user with throwaway keys and the
SFTP subsystem on. It is the closest thing to a Cube's sshd a test can start, so the tests that use
it prove the real ``sh``, ``xargs``, ``sha256sum``, ``find`` and SFTP behavior. ``start_sshd``
returns ``None`` when there is no ``sshd`` binary or it will not start."""

from __future__ import annotations

import getpass
import os
import shutil
import socket
import subprocess
import time
from collections.abc import Callable
from pathlib import Path

from exec_server import ed25519_pair

import krova.shell as shell_module

SSHD = shutil.which("sshd") or ("/usr/sbin/sshd" if os.path.exists("/usr/sbin/sshd") else None)
SFTP_SERVER = next(
    (
        path
        for path in (
            "/usr/lib/openssh/sftp-server",
            "/usr/libexec/sftp-server",
            "/usr/lib/ssh/sftp-server",
            "/usr/libexec/openssh/sftp-server",
        )
        if os.path.exists(path)
    ),
    None,
)
# What the sync commands need on the other end.
TOOLS = ("sha256sum", "xargs", "find", "cat", "mv", "chmod", "mkdir")


def tools_missing() -> list[str]:
    return [tool for tool in TOOLS if shutil.which(tool) is None]


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class Sshd:
    def __init__(
        self,
        proc: subprocess.Popen,
        connect: Callable[[], shell_module.CubeShell],
        *,
        port: int = 0,
        user: str = "",
        host_key_line: str = "",
        client_key_text: str = "",
    ):
        self.proc = proc
        self.connect = connect
        self.port = port
        self.user = user
        self.host_key_line = host_key_line
        self.client_key_text = client_key_text

    def stop(self) -> None:
        self.proc.terminate()
        self.proc.wait(10)


def start_sshd(root: Path, home: Path | None = None) -> Sshd | None:
    """Start the sshd. With ``home``, every command runs with ``HOME`` set to that folder (a
    ``ForceCommand`` wrapper does it), so a test never writes in the real home of whoever runs it.
    The wrapper replaces the SFTP subsystem, so use ``home`` only for exec."""
    if SSHD is None:
        return None
    client_text, client_key = ed25519_pair()
    host_text, host_key = ed25519_pair()
    (root / "host_key").write_text(host_text)
    (root / "host_key").chmod(0o600)
    (root / "authorized_keys").write_text(f"{client_key.get_name()} {client_key.get_base64()}\n")
    port = free_port()
    subsystem = f"Subsystem sftp {SFTP_SERVER}" if SFTP_SERVER else "Subsystem sftp internal-sftp"
    force = []
    if home is not None:
        wrapper = root / "run.sh"
        wrapper.write_text(
            f"#!/bin/sh\nHOME='{home}'\nexport HOME\ncd \"$HOME\" || exit 1\n"
            'exec /bin/sh -c "$SSH_ORIGINAL_COMMAND"\n'
        )
        wrapper.chmod(0o755)
        force = [f"ForceCommand {wrapper}"]
    (root / "sshd_config").write_text(
        "\n".join(
            [
                *force,
                f"Port {port}",
                "ListenAddress 127.0.0.1",
                f"HostKey {root / 'host_key'}",
                f"AuthorizedKeysFile {root / 'authorized_keys'}",
                "PasswordAuthentication no",
                "KbdInteractiveAuthentication no",
                "UsePAM no",
                "StrictModes no",
                subsystem,
                f"PidFile {root / 'sshd.pid'}",
                "LogLevel ERROR",
                "",
            ]
        )
    )
    proc = subprocess.Popen(
        [SSHD, "-D", "-e", "-f", str(root / "sshd_config")],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )

    def connect() -> shell_module.CubeShell:
        return shell_module.open_shell(
            host="127.0.0.1",
            port=port,
            user=getpass.getuser(),
            host_keys=[f"{host_key.get_name()} {host_key.get_base64()}"],
            private_key=client_text,
            timeout=10,
        )

    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            return None
        try:
            connect().close()
            return Sshd(
                proc,
                connect,
                port=port,
                user=getpass.getuser(),
                host_key_line=f"{host_key.get_name()} {host_key.get_base64()}",
                client_key_text=client_text,
            )
        except Exception:
            time.sleep(0.2)
    proc.terminate()
    return None
