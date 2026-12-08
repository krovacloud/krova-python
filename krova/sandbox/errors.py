"""Errors of the sandbox layer. None of them ever holds a secret value."""

from __future__ import annotations

from collections.abc import Sequence

from ..errors import KrovaError


class SandboxError(KrovaError):
    """Base class of the errors ``sandbox_up``, ``sandbox_down`` and ``sandbox_status`` raise
    themselves (not API errors, which stay ``KrovaError``)."""


def cube_tail(cube_id: str | None, *, deleted: bool, kept: bool) -> str:
    """The sentence that says what became of the Cube a failed ``sandbox_up`` was working on."""
    if cube_id is None:
        return ""
    if deleted:
        return f" The new Cube {cube_id} was deleted."
    if kept:
        return f" The Cube {cube_id} was kept; delete it with sandbox_down when you are done."
    return f" The Cube {cube_id} was not made by this call and was left as it is."


class SandboxUpError(SandboxError):
    """``sandbox_up`` failed after it began.

    ``phase`` is the step that failed. ``cube_id`` is the Cube involved, if any. ``deleted`` is
    true when a Cube made by this call was deleted because of the failure. The message is masked:
    a secret value in a command's output is replaced with ``***``.
    """

    def __init__(
        self,
        *,
        phase: str,
        message: str,
        cube_id: str | None = None,
        deleted: bool = False,
        kept: bool = False,
    ) -> None:
        tail = cube_tail(cube_id, deleted=deleted, kept=kept)
        super().__init__(f"sandbox up failed in the {phase} step: {message}{tail}")
        self.phase = phase
        self.cube_id = cube_id
        self.deleted = deleted


class SandboxDownError(SandboxError):
    """``sandbox_down`` refused to act, and touched nothing.

    It refuses when a Cube the API returned does not carry the label ``sandbox=<name>``, when a
    Cube is protected against deletion, when a Cube lacks the ``sandbox-id`` label of the key given,
    when more than one Cube matches and ``allow_many`` was not given, and when ``stop`` is asked
    for a Cube that deletes itself when stopped. ``cube_ids`` names the Cubes that caused the
    refusal and ``reason`` says why.
    """

    def __init__(self, message: str, cube_ids: Sequence[str], reason: str = "foreign") -> None:
        super().__init__(message)
        self.cube_ids = list(cube_ids)
        # "foreign" (the label is not exactly sandbox=<name>), "protected", "not-owned" (no
        # sandbox-id of the key given), "several" or "delete-when-stopped" (stop was asked for a
        # Cube that deletes itself when stopped).
        self.reason = reason
