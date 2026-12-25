"""Resuming a paused Cube on the way to ``running``, for ``sandbox_up`` and ``run_job``."""

from __future__ import annotations

from typing import Any

from .errors import KrovaError


def resume_paused(cubes: Any, cube_id: str) -> None:
    """Queue the resume of a paused Cube. A resume that is already under way, or done, is not a
    failure: the caller goes on to wait for ``running``. Any other refusal (no room on the server,
    the Sandbox Pool, the plan, the balance) is raised with its code, and the Cube stays paused."""
    try:
        cubes.resume(cube_id)
    except KrovaError as error:
        if error.code in ("resume_in_progress", "not_paused"):
            return
        # The same error object, so its class, ``status`` and ``code`` stay for the caller.
        error.message = f"The Cube {cube_id} is paused and could not be resumed: {error.message}"
        raise
