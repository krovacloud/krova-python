"""``sandbox_up`` on a paused sandbox: it is resumed, never cold started."""

from __future__ import annotations

import threading

import pytest
from test_sandbox_up import fx, spec_of, up  # noqa: F401 - fx is a fixture

from krova import KrovaError
from krova.sandbox import SandboxUpError


def add(fx, state):  # noqa: F811
    # A short boot timeout in every call, so a wait that would never end fails the test quickly.
    return fx.add_own_cube("demo", state=state)


def go(fx):  # noqa: F811
    return up(fx, spec_of(), boot_timeout=1.5)


def test_resumes_a_paused_cube_and_never_cold_starts_it(fx):  # noqa: F811
    add(fx, "paused")

    result = go(fx)

    assert result.created is False
    assert len(fx.method_requests("POST", "/resume")) == 1
    assert not fx.method_requests("POST", "/wake")


def test_waits_out_a_pause_that_is_under_way_then_resumes(fx):  # noqa: F811
    cube = add(fx, "stopping")
    timer = threading.Timer(0.05, cube.__setitem__, ("state", "paused"))
    timer.start()

    go(fx)
    timer.join()

    assert len(fx.method_requests("POST", "/resume")) == 1


@pytest.mark.parametrize(("status", "code"), [(503, "host_full"), (409, "pool_full")])
def test_reports_a_refused_resume_at_once_and_leaves_the_cube_alone(fx, status, code):  # noqa: F811
    add(fx, "paused")
    fx.resume_refusal = (status, {"error": "No room.", "code": code})

    with pytest.raises(SandboxUpError, match=f"paused and could not be resumed: .*{code}") as info:
        go(fx)

    assert info.value.deleted is False
    assert not fx.method_requests("POST", "/wake")
    assert not fx.method_requests("DELETE")


@pytest.mark.parametrize(
    ("ends", "text"),
    [("paused", "resume did not happen.*paused again"), ("stopped", "memory could not be loaded")],
)
def test_stops_waiting_when_the_resume_did_not_end_running(fx, ends, text):  # noqa: F811
    add(fx, "paused")
    fx.resume_ends = ends

    with pytest.raises(SandboxUpError, match=text):
        go(fx)

    assert not fx.method_requests("POST", "/wake")


def test_waits_for_a_resume_someone_else_started(fx, monkeypatch):  # noqa: F811
    cube = add(fx, "paused")
    timer = threading.Timer(0.05, cube.__setitem__, ("state", "running"))

    def resume(cube_id, **kwargs):
        cube["state"] = "booting"
        timer.start()
        raise KrovaError("Cube is already being resumed.", status=409, code="resume_in_progress")

    monkeypatch.setattr(fx.client.cubes, "resume", resume)

    go(fx)
    timer.join()
