"""Resuming a paused Cube on the way to ``running``, for ``sandbox_up`` and ``run_job``."""

from __future__ import annotations

from typing import Any

from .errors import KrovaError


def resume_paused(cubes: Any, cube_id: str) -> None:
    """Queue the resume of a paused Cube. A resume that is already under way, or done, is not a
    failure: the caller goes on to wait for ``running``. Another caller's resume can also make this
    one's refusal carry no code, or say the pool is full, so the Cube is read once before giving up.
    Any other refusal (no room on the server, the Sandbox Pool, the plan, the balance) is raised
    with its code, and the Cube stays paused."""
    try:
        cubes.resume(cube_id)
    except KrovaError as error:
        if error.code in ("resume_in_progress", "not_paused"):
            return
        if _resuming_or_running(cubes, cube_id):
            return
        # The same error object, so its class, ``status`` and ``code`` stay for the caller.
        error.message = f"The Cube {cube_id} is paused and could not be resumed: {error.message}"
        raise


def _resuming_or_running(cubes: Any, cube_id: str) -> bool:
    try:
        cube = cubes.get(cube_id)
    except Exception:  # noqa: BLE001 - a failed read leaves the refusal as the error to report
        return False
    if cube.state == "booting":
        operation = cube.data.operation
        return operation is not None and operation.value == "resuming"
    return cube.state == "running"


def resume_failure(cube_id: str, state: str) -> str | None:
    """Why a Cube that was asked to resume will not run, or ``None`` while it still may. The API
    claims the Cube (``booting``) before it answers a resume, so ``paused`` or ``stopped`` after
    that is final."""
    if state == "paused":
        return (
            f"The resume did not happen: the Cube {cube_id} is paused again (its memory is kept). "
            "Try again."
        )
    if state == "stopped":
        return (
            f"The Cube {cube_id} ended stopped instead of resuming: its memory could not be "
            "loaded, or it was powered off. Its disk is kept."
        )
    return None
