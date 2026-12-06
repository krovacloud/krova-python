"""Errors of the sandbox layer. None of them ever holds a secret value."""

from __future__ import annotations

from collections.abc import Sequence

from ..errors import KrovaError


class SandboxError(KrovaError):
    """Base class of the errors ``sandbox_up``, ``sandbox_down`` and ``sandbox_status`` raise
    themselves (not API errors, which stay ``KrovaError``)."""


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
        if cube_id is None:
            tail = ""
        elif deleted:
            tail = f" The new Cube {cube_id} was deleted."
        elif kept:
            tail = f" The Cube {cube_id} was kept; delete it with sandbox_down when you are done."
        else:
            tail = f" The Cube {cube_id} was not made by this call and was left as it is."
        super().__init__(f"sandbox up failed in the {phase} step: {message}{tail}")
        self.phase = phase
        self.cube_id = cube_id
        self.deleted = deleted


class SandboxDownError(SandboxError):
    """``sandbox_down`` refused to act, and touched nothing.

    It refuses when a Cube the API returned does not carry the label ``sandbox=<name>``, and when
    a Cube is protected against deletion. ``cube_ids`` names the Cubes that caused the refusal.
    """

    def __init__(self, message: str, cube_ids: Sequence[str]) -> None:
        super().__init__(message)
        self.cube_ids = list(cube_ids)
