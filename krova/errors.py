"""Exceptions raised by the Krova SDK."""

from __future__ import annotations

import datetime
import re
from collections.abc import Mapping
from typing import Any, Literal

import httpx

_UNPRINTABLE = re.compile(r"[\x00-\x1f\x7f-\x9f]")
_UNPRINTABLE_KEEP_LINES = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]")


def safe_text(text: str, *, keep_lines: bool = False) -> str:
    """``text`` with every control character written out as ``\\xNN``, so text that came from a
    Cube (an error line, a file name) cannot move the cursor, clear the screen or set the title of
    the terminal that prints it. With ``keep_lines`` a newline and a tab stay as they are. Used
    where a message is built; the data fields of a result keep the raw text."""
    pattern = _UNPRINTABLE_KEEP_LINES if keep_lines else _UNPRINTABLE
    return pattern.sub(lambda match: f"\\x{ord(match.group()):02x}", text)


class KrovaError(Exception):
    """An API call failed, or the SDK gave up waiting.

    ``status`` is the HTTP status code, or ``None`` for errors raised by the SDK itself
    (a wait that timed out). ``code`` is a machine-readable error code when the API sends one,
    for example ``termination_protected``. ``request_id`` is the ``X-Request-Id`` response
    header; quote it when you contact support. ``headers`` holds the response headers (names are
    case-insensitive; empty for an error the SDK raised itself), so ``Retry-After`` and
    ``Idempotency-Replayed`` can be read: ``error.headers.get("retry-after")``.
    """

    def __init__(
        self,
        message: str,
        *,
        status: int | None = None,
        code: str | None = None,
        request_id: str | None = None,
        body: Any = None,
        headers: Mapping[str, str] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status = status
        self.code = code
        self.request_id = request_id
        self.body = body
        self.headers = httpx.Headers(headers)

    def __str__(self) -> str:
        parts = [self.message]
        if self.status is not None:
            parts.append(f"status={self.status}")
        if self.code:
            parts.append(f"code={self.code}")
        if self.request_id:
            parts.append(f"request_id={self.request_id}")
        return " ".join(parts) if len(parts) == 1 else f"{parts[0]} ({', '.join(parts[1:])})"


class CubeFailedError(KrovaError):
    """A Cube reached a state it cannot leave on its own while you were waiting for it to run."""

    def __init__(self, message: str, *, cube_id: str, state: str) -> None:
        super().__init__(message)
        self.cube_id = cube_id
        self.state = state


class TerminationProtectedError(KrovaError):
    """``cubes.delete`` was refused: the Cube has termination protection on (status 409, code
    ``termination_protected``). Turn it off with ``cubes.set_termination_protection(id, False)``
    first.

    ``cube_id`` is the Cube the delete named. ``changed_at`` and ``changed_by`` say when and by
    whom the flag was last changed (as the API sent them: an ISO timestamp and ``"user:<id>"``);
    both are ``None`` when the API left them out.
    """

    def __init__(
        self,
        message: str,
        *,
        cube_id: str,
        changed_at: str | None = None,
        changed_by: str | None = None,
        status: int | None = 409,
        code: str | None = "termination_protected",
        request_id: str | None = None,
        body: Any = None,
        headers: Mapping[str, str] | None = None,
    ) -> None:
        super().__init__(
            message, status=status, code=code, request_id=request_id, body=body, headers=headers
        )
        self.cube_id = cube_id
        self.changed_at = changed_at
        self.changed_by = changed_by


def termination_protected_from(error: KrovaError, cube_id: str) -> TerminationProtectedError | None:
    """The typed error for a delete the API refused because of termination protection, or
    ``None`` for any other failure (which the caller raises as it is)."""
    if error.status != 409 or error.code != "termination_protected":
        return None
    block = error.body.get("error") if isinstance(error.body, dict) else None
    cube = block.get("cube") if isinstance(block, dict) else None
    cube = cube if isinstance(cube, dict) else {}

    def text(key: str) -> str | None:
        value = cube.get(key)
        return value if isinstance(value, str) else None

    return TerminationProtectedError(
        error.message,
        cube_id=text("id") or cube_id,
        changed_at=text("terminationProtectionChangedAt"),
        changed_by=text("terminationProtectionChangedBy"),
        status=error.status,
        code=error.code,
        request_id=error.request_id,
        body=error.body,
        headers=error.headers,
    )


class RefusalError(KrovaError):
    """A request the API refused with a flat body: ``{"error": "text", "code": "...", ...}``.

    Match on ``code``, never on the status or the message. Every other field of the body sits
    beside ``code`` at the top level, and ``details`` holds them all (the body without ``error``
    and ``code``), so a field this version does not name is still there. The subclasses below are
    what ``error_from_response`` builds for the codes of the Sandbox Pool and monthly Cube billing;
    each is a ``KrovaError``, so an ``except KrovaError`` still catches it.
    """

    @property
    def details(self) -> dict[str, Any]:
        """The fields beside ``error`` and ``code`` in the response body, or ``{}`` for none."""
        if not isinstance(self.body, dict):
            return {}
        return {key: value for key, value in self.body.items() if key not in ("error", "code")}


class BillingRefusedError(RefusalError):
    """The space's billing state refused the request (status 409). The base class of the six codes
    ``no_plan``, ``no_pool``, ``pool_full``, ``capacity_full``, ``stopped_limit`` and
    ``insufficient_funds``, which create, start, resize, promote, demote, convert and migrate can
    all answer with. Catch it to handle every one of them the same way."""


class NoPlanError(BillingRefusedError):
    """``no_plan``: the space has no paid plan, so nothing can be created, started or bought."""


class NoPoolError(BillingRefusedError):
    """``no_pool``: the space has a paid plan and no Sandbox Pool, so a Sandbox Cube cannot be
    created or started. Create the Cube with ``billing="monthly"``, or buy a pool with
    ``client.pool.set(...)`` first."""


class PoolFullError(BillingRefusedError):
    """``pool_full``: the Sandbox Pool has no room for the request.

    ``resource`` is what is short (``"vcpu"``, ``"ram"`` or ``"disk"``). ``short``, ``pool``,
    ``used`` and ``upsell`` are the objects the API sends beside ``code``, as they came: how much
    is missing, the pool, what is in use, and what adding the missing amount would cost (``None``
    when the pool is already at its largest size). Each is ``None`` when the API left it out.
    """

    @property
    def resource(self) -> str | None:
        value = self.details.get("resource")
        return value if isinstance(value, str) else None

    @property
    def short(self) -> dict[str, Any] | None:
        return self._object("short")

    @property
    def pool(self) -> dict[str, Any] | None:
        return self._object("pool")

    @property
    def used(self) -> dict[str, Any] | None:
        return self._object("used")

    @property
    def upsell(self) -> dict[str, Any] | None:
        return self._object("upsell")

    def _object(self, key: str) -> dict[str, Any] | None:
        value = self.details.get(key)
        return value if isinstance(value, dict) else None


class CapacityFullError(BillingRefusedError):
    """``capacity_full``: the fleet has no room for what the request adds. It is not about the
    space's own pool (that is ``pool_full``). Nothing was charged. ``dimension`` is ``"vcpu"``,
    ``"ram"`` or ``"disk"``, or ``None`` when the API left it out."""

    @property
    def dimension(self) -> str | None:
        value = self.details.get("dimension")
        return value if isinstance(value, str) else None


class StoppedLimitError(BillingRefusedError):
    """``stopped_limit``: a stop or pause you asked for was refused because the space already has
    the most stopped or paused Sandbox Cubes it may. Start or delete one first. ``limit`` is that
    number and ``current`` is how many there are now (``None`` when the API left one out)."""

    @property
    def limit(self) -> int | None:
        return _whole_number(self.details.get("limit"))

    @property
    def current(self) -> int | None:
        return _whole_number(self.details.get("current"))


class InsufficientFundsError(BillingRefusedError):
    """``insufficient_funds``: the first charge of a monthly Cube was refused because another charge
    on the space took the money after the balance check. Nothing was created or charged.
    ``price_usd`` and ``shortfall_usd`` are the amounts the API sends beside ``code`` (``None`` when
    it left one out)."""

    @property
    def price_usd(self) -> float | None:
        return _number(self.details.get("priceUsd"))

    @property
    def shortfall_usd(self) -> float | None:
        return _number(self.details.get("shortfallUsd"))


class PeriodEndedError(RefusalError):
    """``period_ended`` (status 409): the Sandbox Pool's paid period has ended and is waiting to
    renew, so an increase is refused until the renewal runs. Wait for it, then change the size. A
    pool whose renewal payment failed does not renew until it is paid: add credit or update the
    card first (the message says which). A decrease or a cancel is still accepted."""


class CycleEndedError(RefusalError):
    """``cycle_ended`` (status 409): a monthly Cube's paid cycle has ended and is waiting to renew.
    A resize up, or undoing a cancel, is refused until the renewal runs. A Cube already stopped for
    a missed renewal does not renew until that is paid (the message says which)."""


class CancelPendingError(RefusalError):
    """``cancel_pending`` (status 409): ``cubes.demote`` was refused because the Cube is set to
    cancel at the end of its cycle. Undo the cancel with ``cubes.undo_cancel`` first."""


class CubeInErrorStateError(RefusalError):
    """``cube_in_error`` (status 409): the Cube is in the ``error`` state, so its cancel can no
    longer be undone."""


class MonthlyCubeNoDeleteError(RefusalError):
    """``monthly_cube_no_delete`` (status 409): ``cubes.delete`` was refused because a Cube billed
    monthly is canceled with ``cubes.cancel`` and deleted when its paid cycle ends.
    ``cycle_ends_at`` is that moment as the API sent it (an ISO timestamp), or ``None``."""

    @property
    def cycle_ends_at(self) -> str | None:
        value = self.details.get("cycleEndsAt")
        return value if isinstance(value, str) else None


class ForbiddenCubeScopedKeyError(RefusalError):
    """``forbidden_cube_scoped_key`` (status 403): the API key is limited to one Cube, and this
    call is outside what such a key may do. That is every route that is not under its own Cube,
    and also the routes that move the space's money (pool, promote, demote, convert, migrate,
    cancel and undo-cancel), even on its own Cube. Use a key that is not limited to a Cube."""


def _whole_number(value: Any) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def _number(value: Any) -> float | None:
    return float(value) if isinstance(value, int | float) and not isinstance(value, bool) else None


# The response status and ``code`` that build each typed refusal. Both must match: a code that
# arrives with another status is not one of these refusals.
_REFUSALS: dict[str, tuple[int, type[RefusalError]]] = {
    "no_plan": (409, NoPlanError),
    "no_pool": (409, NoPoolError),
    "pool_full": (409, PoolFullError),
    "capacity_full": (409, CapacityFullError),
    "stopped_limit": (409, StoppedLimitError),
    "insufficient_funds": (409, InsufficientFundsError),
    "period_ended": (409, PeriodEndedError),
    "cycle_ended": (409, CycleEndedError),
    "cancel_pending": (409, CancelPendingError),
    "cube_in_error": (409, CubeInErrorStateError),
    "monthly_cube_no_delete": (409, MonthlyCubeNoDeleteError),
    "forbidden_cube_scoped_key": (403, ForbiddenCubeScopedKeyError),
}


class ExtendRefusedError(KrovaError):
    """``cubes.extend_delete_after`` refused and sent no change.

    ``reason`` is ``"no-deadline"`` (the Cube has none, so extending would create one) or
    ``"earlier"`` (the new deadline would be sooner than the current one, so extending would
    shorten it). ``delete_at`` is the deadline the Cube had, if any. Use ``set_delete_after`` to
    set or shorten a deadline on purpose.
    """

    def __init__(
        self,
        reason: Literal["no-deadline", "earlier"],
        message: str,
        *,
        delete_at: datetime.datetime | None = None,
    ) -> None:
        super().__init__(message)
        self.reason = reason
        self.delete_at = delete_at


class WaitTimeoutError(KrovaError):
    """``wait_until_running`` ran out of time before the Cube reached ``running``."""

    def __init__(self, message: str, *, cube_id: str, state: str) -> None:
        super().__init__(message)
        self.cube_id = cube_id
        self.state = state


class SshError(KrovaError):
    """Base class for the errors of the SSH layer: connecting, running commands, files, sync.

    Messages name the path or the Cube involved and never contain a private key, a passphrase or
    any other secret.
    """


class SshFileError(SshError, OSError):
    """A file call on a Cube failed (``shell.files.read``, ``list``, ``stat``, ``remove``).

    The message names the path: ``Cannot read app/x.txt: no such file or directory.`` It is also
    an ``OSError``, as these calls raised before ``SshError`` existed, and a missing file or a
    refused read is a ``SshFileNotFoundError`` or a ``SshPermissionError``, which are also a
    ``FileNotFoundError`` and a ``PermissionError``.
    """


class SshFileNotFoundError(SshFileError, FileNotFoundError):
    """The path does not exist on the Cube."""


class SshPermissionError(SshFileError, PermissionError):
    """The login user on the Cube may not do that to the path."""


class SyncError(SshError):
    """A sync that cannot proceed: a refused target or path, a bad option, a local folder that is
    missing, or a command on the Cube that failed."""


class RunJobError(KrovaError):
    """A ``run_job`` that failed after its Cube was made (or while it was being made).

    ``__cause__`` is the underlying error. ``cube_id`` is the Cube the job used, ``deleted`` is
    true when the job deleted it on the way out, and ``delete_error`` is set when deleting it
    failed: the Cube then still exists and still bills until its delete deadline.
    """

    def __init__(
        self,
        message: str,
        *,
        cube_id: str | None = None,
        deleted: bool = False,
        delete_error: str | None = None,
    ) -> None:
        super().__init__(message)
        self.cube_id = cube_id
        self.deleted = deleted
        self.delete_error = delete_error


class HostKeyMismatchError(SshError):
    """The SSH host key check failed, so the SDK did not connect or dropped the connection.

    Raised when the API has no host keys for the Cube yet, when none of the keys given are usable,
    and when the server presents a key that is not one of them. Connecting is never allowed
    without this check.
    """


class PrivateKeyError(SshError):
    """The private key could not be read: wrong or missing passphrase, or an unsupported format.

    The message never contains any part of the key.
    """


class RunTimeoutError(SshError):
    """A command passed to ``shell.run`` did not finish within its ``timeout``.

    The command's channel is closed. ``stdout`` and ``stderr`` hold what it printed before then.
    """

    def __init__(self, message: str, *, timeout: float, stdout: str = "", stderr: str = "") -> None:
        super().__init__(message)
        self.timeout = timeout
        self.stdout = stdout
        self.stderr = stderr


class OutputLimitError(SshError):
    """A command's output passed ``max_output_bytes``, so the command was stopped.

    ``limit`` is the number of bytes allowed on one stream and ``stream`` is the stream that
    passed it (``"stdout"`` or ``"stderr"``); each stream is counted on its own, as in the Node
    SDK. The command's channel is closed; output before the limit is not returned, because the
    call raises instead of returning a result.
    """

    def __init__(self, message: str, *, limit: int, stream: str) -> None:
        super().__init__(message)
        self.limit = limit
        self.stream = stream


class ProcessError(SshError):
    """A background process call on a Cube failed: there is no such process, it is still running
    and cannot be removed, or it did not start. ``process_id`` is the id the call named."""

    def __init__(self, message: str, *, process_id: str | None = None) -> None:
        super().__init__(message)
        self.process_id = process_id


class PortWaitTimeout(SshError):
    """Nothing listened on the port inside the Cube in time, or the process ended first.

    ``port`` and ``timeout`` (seconds) are what was asked. When the wait belonged to a process,
    ``process_id`` names it and the process is still running if it merely took too long. If it
    ended first, ``exited`` is true, ``exit_code`` is its exit code (``None`` if it left none) and
    ``stderr`` holds the last 4 KB it wrote to stderr.
    """

    def __init__(
        self,
        message: str,
        *,
        port: int,
        timeout: float,
        process_id: str | None = None,
        exited: bool = False,
        exit_code: int | None = None,
        stderr: str = "",
    ) -> None:
        super().__init__(message)
        self.port = port
        self.timeout = timeout
        self.process_id = process_id
        self.exited = exited
        self.exit_code = exit_code
        self.stderr = stderr


def error_from_response(response: httpx.Response) -> KrovaError:
    """Build a ``KrovaError`` from a non-2xx response.

    The API sends ``{"error": "text"}``, often with a machine-readable ``"code"`` beside it (for
    example ``{"error": "Cube is paused.", "code": "cube_paused"}``); a few endpoints send
    ``{"error": {"code", "message"}}``. Anything else (an empty or non-JSON body) falls back to the
    HTTP reason phrase. ``X-Error-Code`` wins over a code in the body.

    The refusals of the Sandbox Pool and monthly Cube billing come back as their own type, a
    subclass of ``KrovaError`` (see ``RefusalError``), chosen by the ``code`` and the status
    together. Every other response is a plain ``KrovaError``.
    """
    body: Any
    try:
        body = response.json()
    except ValueError:
        body = None

    message: str | None = None
    code: str | None = None
    if isinstance(body, dict):
        error = body.get("error")
        if isinstance(error, str):
            message = error
            top_code = body.get("code")
            code = top_code if isinstance(top_code, str) else None
        elif isinstance(error, dict):
            raw_message = error.get("message")
            raw_code = error.get("code")
            message = raw_message if isinstance(raw_message, str) else None
            code = raw_code if isinstance(raw_code, str) else None

    code = response.headers.get("x-error-code") or code
    refusal = _REFUSALS.get(code) if code else None
    kind = refusal[1] if refusal and refusal[0] == response.status_code else KrovaError
    return kind(
        message or response.reason_phrase or f"Request failed with status {response.status_code}",
        status=response.status_code,
        code=code,
        request_id=response.headers.get("x-request-id"),
        body=body,
        headers=response.headers,
    )
