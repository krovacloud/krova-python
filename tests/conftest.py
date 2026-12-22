from __future__ import annotations

import sys

import pytest

import krova.sandbox.up as sandbox_up_module
from krova import RunResult, RunTimeoutError


class FakeFiles:
    def __init__(self) -> None:
        self.store: dict[str, bytes] = {}

    def write(self, path: str, data: str | bytes) -> None:
        if path.startswith("/nope/"):
            raise FileNotFoundError(2, "No such file")
        self.store[path] = data.encode() if isinstance(data, str) else bytes(data)

    def read(self, path: str) -> bytes:
        if path not in self.store:
            raise FileNotFoundError(2, "No such file")
        return self.store[path]


class FakeShell:
    """Stands in for ``CubeShell``: no network, canned results, records every call."""

    def __init__(self) -> None:
        self.files = FakeFiles()
        self.calls: list[tuple[str, str | None, float | None]] = []
        self.result = RunResult(stdout="hello\n", stderr="warn\n", exit_code=3)
        self.raises: Exception | None = None

    def run(self, command, cwd=None, env=None, timeout=None) -> RunResult:
        self.calls.append((command, cwd, timeout))
        if self.raises is not None:
            raise self.raises
        return self.result


@pytest.fixture
def fake_shell() -> FakeShell:
    return FakeShell()


@pytest.fixture
def timeout_error() -> RunTimeoutError:
    return RunTimeoutError(
        "did not finish", timeout=2.0, stdout="partial out", stderr="partial err"
    )


@pytest.fixture(autouse=True)
def _no_ambient_base_url(monkeypatch: pytest.MonkeyPatch) -> None:
    """A KROVA_BASE_URL in the developer's shell must not redirect the mocked requests."""
    monkeypatch.delenv("KROVA_BASE_URL", raising=False)


# krova/sync.py sends each file with `chmod MODE -- TMP` through the shell. That command targets
# Linux Cubes (GNU chmod); the tests that run it in a local shell fail on macOS, whose BSD chmod
# rejects `--`. Linux runs are unchanged.
skip_on_macos_bsd_chmod = pytest.mark.skipif(
    sys.platform == "darwin",
    reason="BSD chmod has no --; the command targets Linux Cubes",
)


@pytest.fixture(autouse=True)
def one_idempotency_window(monkeypatch: pytest.MonkeyPatch) -> None:
    """``sandbox_up`` puts the 10-minute window of the clock into its derived Idempotency-Key, so
    two calls that straddle a boundary send different keys. A test that runs ``up`` twice means two
    runs inside one window: hold the window still. Tests of the window pass ``now_ms``."""
    real = sandbox_up_module.idempotency_key_for

    def pinned(space_id, spec, ssh_public_key, now_ms=None):
        now = 1_000_000 * 600_000 if now_ms is None else now_ms
        return real(space_id, spec, ssh_public_key, now_ms=now)

    monkeypatch.setattr(sandbox_up_module, "idempotency_key_for", pinned)
