"""An SSH server for tests that runs the commands it is sent with the local ``/bin/sh``.

It speaks the real SSH protocol (paramiko's server side), checks the client's public key, and
streams a command's stdin, stdout and stderr in both directions, so ``run``, ``spawn`` and the
process helpers meet real shell behavior. It does not handle the SSH ``signal`` request and never
sends ``exit-signal``; ``tests/test_sshd.py`` covers those against a real ``sshd``.
"""

from __future__ import annotations

import io
import os
import socket
import subprocess
import threading
import time
from pathlib import Path

import paramiko
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

import krova.shell as shell_module


def ed25519_pair() -> tuple[str, paramiko.PKey]:
    key = ed25519.Ed25519PrivateKey.generate()
    text = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.OpenSSH,
        serialization.NoEncryption(),
    ).decode()
    return text, paramiko.Ed25519Key.from_private_key(io.StringIO(text))


class _Interface(paramiko.ServerInterface):
    def __init__(self, client_key: paramiko.PKey, home: Path) -> None:
        self.client_key = client_key
        self.home = home
        self.path_prefix: str | None = None
        self.path_override: str | None = None
        self.commands: list[str] = []

    def get_allowed_auths(self, username):
        return "publickey"

    def check_auth_publickey(self, username, key):
        ok = key.asbytes() == self.client_key.asbytes()
        return paramiko.AUTH_SUCCESSFUL if ok else paramiko.AUTH_FAILED

    def check_channel_request(self, kind, chanid):
        if kind == "session":
            return paramiko.OPEN_SUCCEEDED
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED

    def check_channel_exec_request(self, channel, command):
        text = command.decode()
        self.commands.append(text)
        threading.Thread(target=self._run, args=(channel, text), daemon=True).start()
        return True

    def _run(self, channel: paramiko.Channel, text: str) -> None:
        # paramiko sends the "exec accepted" reply after check_channel_exec_request returns. A
        # command that finishes first closes the channel before that reply and the client's
        # exec_command fails with "Channel closed", which a real sshd never does. Let the reply go.
        time.sleep(0.03)
        path = self.path_override or os.environ["PATH"]
        if self.path_prefix:
            path = f"{self.path_prefix}:{path}"
        env = {"PATH": path, "HOME": str(self.home)}
        proc = subprocess.Popen(
            ["/bin/sh", "-c", text],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=self.home,
            env=env,
        )

        def pump(stream, send) -> None:
            while True:
                data = os.read(stream.fileno(), 4096)
                if not data:
                    return
                send(data)

        def feed() -> None:
            try:
                while True:
                    data = channel.recv(4096)
                    if not data:
                        break
                    proc.stdin.write(data)
                    proc.stdin.flush()
            except (OSError, ValueError):
                pass
            finally:
                try:
                    proc.stdin.close()
                except OSError:
                    pass

        threading.Thread(target=feed, daemon=True).start()
        pumps = [
            threading.Thread(target=pump, args=(proc.stdout, channel.sendall), daemon=True),
            threading.Thread(target=pump, args=(proc.stderr, channel.sendall_stderr), daemon=True),
        ]
        for thread in pumps:
            thread.start()
        code = proc.wait()
        for thread in pumps:
            thread.join(5)
        try:
            channel.send_exit_status(code if code >= 0 else 128 - code)
            channel.shutdown_write()
            channel.close()
        except (OSError, EOFError, paramiko.SSHException):
            pass


class ExecServer:
    """Listens on a loopback port. ``home`` is the HOME and working directory of every command."""

    def __init__(self, home: Path) -> None:
        self.client_text, client_key = ed25519_pair()
        _, self.host_key = ed25519_pair()
        self.home = home
        self.interface = _Interface(client_key, home)
        self.sock = socket.socket()
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(8)
        self.port = self.sock.getsockname()[1]
        self.transports: list[paramiko.Transport] = []
        threading.Thread(target=self._serve, daemon=True).start()

    def _serve(self) -> None:
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            transport = paramiko.Transport(conn)
            transport.add_server_key(self.host_key)
            self.transports.append(transport)
            try:
                transport.start_server(server=self.interface)
            except Exception:
                continue
            threading.Thread(target=self._accept, args=(transport,), daemon=True).start()

    @staticmethod
    def _accept(transport: paramiko.Transport) -> None:
        kept = []  # a Channel closes itself when garbage collected
        while transport.is_active():
            channel = transport.accept(1)
            if channel is not None:
                kept.append(channel)

    def connect(self, timeout: float = 10):
        return shell_module.open_shell(
            host="127.0.0.1",
            port=self.port,
            user="tester",
            host_keys=[f"{self.host_key.get_name()} {self.host_key.get_base64()}"],
            private_key=self.client_text,
            timeout=timeout,
        )

    def close(self) -> None:
        self.sock.close()
        for transport in self.transports:
            transport.close()
