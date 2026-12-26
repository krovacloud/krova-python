"""``sandbox_up`` on a paused sandbox: it is resumed, never cold started."""

from __future__ import annotations

import threading

import pytest
from test_sandbox_up import fx, spec_of, up  # noqa: F401 - fx is a fixture

from krova import KrovaError, RunJobError, RunJobSpec, run_job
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


# Another caller wins the resume: the loser gets a refusal, sometimes with no code, while the Cube
# is already on its way.
RACES = [
    pytest.param("resume_in_progress", "booting", id="already-being-resumed"),
    pytest.param(None, "booting", id="no-code"),
    pytest.param("pool_full", "booting", id="winner-took-the-pool"),
    pytest.param(None, "running", id="already-running"),
]


def lose_the_race(fx, cube, monkeypatch, code, state):  # noqa: F811
    timer = threading.Timer(0.05, cube.update, ({"state": "running", "operation": None},))

    def resume(cube_id, **kwargs):
        cube["state"] = state
        cube["operation"] = "resuming" if state == "booting" else None
        timer.start()
        raise KrovaError("Cube is no longer paused.", status=409, code=code)

    monkeypatch.setattr(fx.client.cubes, "resume", resume)
    return timer


@pytest.mark.parametrize(("code", "state"), RACES)
def test_waits_when_another_caller_resumed(fx, monkeypatch, code, state):  # noqa: F811
    timer = lose_the_race(fx, add(fx, "paused"), monkeypatch, code, state)

    go(fx)
    timer.join()


# run_job on a Cube it was given -----------------------------------------------------------------


def job(fx, tmp_path, wait_timeout=3.0):  # noqa: F811
    folder = tmp_path / "project"
    folder.mkdir(exist_ok=True)
    (folder / "a.txt").write_text("A")
    spec = RunJobSpec(
        cube_id="cube_1", private_key=fx.private_key, local_dir=str(folder), poll_interval=0.005
    )
    return run_job(fx.client, spec, "true", wait_timeout=wait_timeout)


def test_run_job_waits_out_a_pause_that_is_under_way_then_resumes(fx, tmp_path):  # noqa: F811
    cube = add(fx, "stopping")
    timer = threading.Timer(0.05, cube.__setitem__, ("state", "paused"))
    timer.start()

    assert job(fx, tmp_path).exit_code == 0
    timer.join()
    assert len(fx.method_requests("POST", "/resume")) == 1


def test_run_job_reports_a_refused_resume_and_leaves_the_cube_alone(fx, tmp_path):  # noqa: F811
    add(fx, "paused")
    fx.resume_refusal = (503, {"error": "No room.", "code": "host_full"})

    with pytest.raises(RunJobError, match="paused and could not be resumed: No room.*host_full"):
        job(fx, tmp_path)

    assert not fx.method_requests("DELETE")


@pytest.mark.parametrize(
    ("ends", "text"),
    [
        ("paused", r"resume did not happen.*paused again \(its memory is kept\)"),
        ("stopped", "ended stopped instead of resuming: its memory could not be loaded"),
    ],
)
def test_run_job_says_why_a_resume_did_not_end_running(fx, tmp_path, ends, text):  # noqa: F811
    add(fx, "paused")
    fx.resume_ends = ends

    with pytest.raises(RunJobError, match=text):
        job(fx, tmp_path)


@pytest.mark.parametrize(("code", "state"), RACES)
def test_run_job_waits_when_another_caller_resumed(fx, tmp_path, monkeypatch, code, state):  # noqa: F811
    timer = lose_the_race(fx, add(fx, "paused"), monkeypatch, code, state)

    assert job(fx, tmp_path).exit_code == 0
    timer.join()


def test_run_job_times_out_on_a_pause_that_never_settles(fx, tmp_path):  # noqa: F811
    add(fx, "stopping")

    with pytest.raises(RunJobError, match="Timed out after 0.1s.*last state stopping"):
        job(fx, tmp_path, wait_timeout=0.1)
