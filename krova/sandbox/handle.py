"""``Sandbox``: the minimal object form of ``sandbox_up``. The full class (commands, files,
snapshots, pause) is a later addition; this holds the Cube id and the two operations."""

from __future__ import annotations

import os
from collections.abc import Callable, Mapping
from typing import Any

from .down import SandboxDownResult, SandboxStatusResult, sandbox_down, sandbox_status
from .load import load_spec_file
from .secret import resolve_secrets
from .types import SandboxSpec
from .up import SandboxUpResult, UpEvent, UpOutput, sandbox_up
from .validate import validate_spec


class Sandbox:
    """A sandbox Cube that ``Sandbox.create`` brought up. ``name`` is the sandbox name (the label
    ``sandbox=<name>``), ``cube_id`` the Cube and ``result`` what ``create`` did, including its
    warnings. It holds no key and no secret."""

    def __init__(self, client: Any, result: SandboxUpResult) -> None:
        self._client = client
        self.name = result.name
        self.cube_id = result.cube_id
        self.result = result

    def __repr__(self) -> str:
        return f"Sandbox(name={self.name!r}, cube_id={self.cube_id!r})"

    @classmethod
    def create(
        cls,
        client: Any,
        spec: str | os.PathLike[str] | Mapping[str, Any] | SandboxSpec,
        *,
        private_key: str | bytes,
        passphrase: str | None = None,
        public_key: str | None = None,
        secret_source: Mapping[str, str] | None = None,
        lenient: bool = False,
        keep_on_failure: bool = False,
        on_event: Callable[[UpEvent], None] | None = None,
        on_output: Callable[[UpOutput], None] | None = None,
        poll_interval: float = 2.0,
        boot_timeout: float = 300.0,
        ssh_timeout: float = 180.0,
        ssh_retry: float = 2.0,
        idempotency_key: str | None = None,
    ) -> Sandbox:
        """Read the spec, read its secrets from this machine, and run ``sandbox_up``: find the
        Cube by its label ``sandbox=<name>`` or create it, write env and secrets over SSH, and run
        the phases. A missing required secret raises before any API call.

        ``spec`` is a path to a ``krova.yaml`` (or JSON) file, a mapping with the file's own keys,
        or a validated ``SandboxSpec``. ``secret_source`` is where secrets are read (default: this
        process's environment); a secret can also come from a file, with ``from: file:<path>`` in
        the spec. ``private_key`` logs in to the Cube and is used for this call only.
        """
        if isinstance(spec, SandboxSpec):
            parsed = spec
        elif isinstance(spec, str | os.PathLike):
            parsed = load_spec_file(spec, lenient=lenient).spec
        else:
            parsed = validate_spec(spec, lenient=lenient).spec
        secrets = resolve_secrets(parsed.secrets, env=secret_source)
        result = sandbox_up(
            client,
            parsed,
            private_key=private_key,
            passphrase=passphrase,
            public_key=public_key,
            secret_values=secrets.values,
            keep_on_failure=keep_on_failure,
            on_event=on_event,
            on_output=on_output,
            poll_interval=poll_interval,
            boot_timeout=boot_timeout,
            ssh_timeout=ssh_timeout,
            ssh_retry=ssh_retry,
            idempotency_key=idempotency_key,
        )
        return cls(client, result)

    def down(self, *, stop: bool = False) -> SandboxDownResult:
        """Delete the sandbox's Cube (or power it off with ``stop=True``)."""
        return sandbox_down(self._client, self.name, stop=stop)

    def status(self) -> SandboxStatusResult:
        """What the API says about the sandbox's Cube."""
        return sandbox_status(self._client, self.name)
