"""``run_job``: one command on a throwaway Cube, with the Cube deleted whatever happens.

The API is a stand-in that records every call; the Cube's SSH server is the test server that runs
commands with the local ``/bin/sh``, so the sync, the command and the pull are real."""

from __future__ import annotations

import time
from pathlib import Path

import pytest
from conftest import skip_on_macos_bsd_chmod
from exec_server import ExecServer
from sshd_helper import tools_missing

import krova.jobs as jobs_module
from krova import (
    CubeFailedError,
    HostKey,
    HostKeyMismatchError,
    KrovaError,
    RunJobError,
    RunJobResult,
    RunJobSpec,
    RunTimeoutError,
    SshInfo,
    SyncError,
    run_job,
)
from krova.shell import load_private_key

pytestmark = pytest.mark.skipif(
    bool(tools_missing()), reason=f"needs {', '.join(tools_missing())} on this machine"
)


class FakeCube:
    def __init__(self, cubes: FakeCubes, cube_id: str) -> None:
        self.id = cube_id
        self.delete_at = "2026-12-07T00:00:00Z"
        self._cubes = cubes
        self.state = cubes.state

    def wait_until_running(self, timeout=300.0, *, poll_interval=1.0, max_interval=10.0):
        self._cubes.waits.append(timeout)
        if self._cubes.wait_error is not None:
            raise self._cubes.wait_error
        return self


class FakeCubes:
    """``client.cubes``: records calls; connects to the test SSH server."""

    def __init__(self, server: ExecServer) -> None:
        self.server = server
        self.created: list[dict] = []
        self.deleted: list[str] = []
        self.connected: list[dict] = []
        self.shells: list = []
        self.waits: list[float] = []
        self.wait_error: Exception | None = None
        self.create_error: Exception | None = None
        self.delete_error: Exception | None = None
        self.connect_errors: list[BaseException] = []
        self.ssh_ready_after = 0
        self.ssh_calls = 0
        self.state = "running"
        self.resumed: list[str] = []

    def resume(self, cube_id):
        self.resumed.append(cube_id)

    def create(self, **kwargs):
        if self.create_error is not None:
            raise self.create_error
        self.created.append(kwargs)
        return FakeCube(self, "cube-1")

    def get(self, cube_id):
        return FakeCube(self, cube_id)

    def ssh(self, cube_id):
        self.ssh_calls += 1
        if self.ssh_calls <= self.ssh_ready_after:
            return SshInfo(host=None, port=22, user="u", host_keys=[])
        keys = [HostKey("a", "b")]
        return SshInfo(host="127.0.0.1", port=self.server.port, user="u", host_keys=keys)

    def connect(self, cube_id, *, private_key, passphrase=None, timeout=30.0, host_keys=None):
        self.connected.append({"cube_id": cube_id, "private_key": private_key})
        if self.connect_errors:
            raise self.connect_errors.pop(0)
        shell = self.server.connect()
        self.shells.append(shell)
        return shell

    def delete(self, cube_id):
        if self.delete_error is not None:
            raise self.delete_error
        self.deleted.append(cube_id)


class FakeClient:
    def __init__(self, cubes: FakeCubes) -> None:
        self.cubes = cubes


@pytest.fixture
def server(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    server = ExecServer(home)
    try:
        yield server
    finally:
        server.close()


@pytest.fixture
def cubes(server):
    return FakeCubes(server)


@pytest.fixture
def client(cubes):
    return FakeClient(cubes)


@pytest.fixture
def project(tmp_path):
    folder = tmp_path / "project"
    folder.mkdir()
    (folder / "a.txt").write_text("A")
    (folder / "test.sh").write_text("echo ran; echo oops >&2; cat a.txt\n")
    return folder


def spec(project: Path, **changes) -> RunJobSpec:
    base = {"image": "ubuntu-24.04", "local_dir": str(project), "poll_interval": 0.01}
    return RunJobSpec(**{**base, **changes})


@skip_on_macos_bsd_chmod
def test_a_passing_run_syncs_runs_streams_and_deletes_the_cube(client, cubes, project, server):
    out: list[str] = []
    err: list[str] = []
    steps: list[str] = []

    result = run_job(
        client,
        spec(project),
        "sh test.sh",
        on_stdout=out.append,
        on_stderr=err.append,
        on_status=steps.append,
    )

    assert isinstance(result, RunJobResult)
    assert (result.exit_code, result.stdout, result.stderr) == (0, "ran\nA", "oops\n")
    assert "".join(out) == "ran\nA" and "".join(err) == "oops\n"
    flags = (result.cube_id, result.created, result.deleted, result.kept)
    assert flags == ("cube-1", True, True, False)
    assert result.delete_error is None and result.pull_error is None and result.pulled is None
    assert sorted(result.sync.transferred) == ["a.txt", "test.sh"]
    assert (server.home / "krova-job" / "a.txt").read_text() == "A"
    assert cubes.deleted == ["cube-1"]
    assert steps[0] == "creating Cube" and steps[-1] == "deleting Cube"
    assert any(s.startswith("syncing ") for s in steps)
    assert any(s.startswith("running: ") for s in steps)


@skip_on_macos_bsd_chmod
def test_the_cube_is_a_sandbox_with_a_delete_deadline_and_a_one_job_key(client, cubes, project):
    run_job(client, spec(project, delete_after_minutes=45, region="us-east", name="t1"), "true")

    (made,) = cubes.created
    assert made["sandbox"] is True and made["delete_after"] == 45
    assert (made["image"], made["region"], made["name"]) == ("ubuntu-24.04", "us-east", "t1")
    assert (made["vcpu"], made["ram_gb"], made["disk_gb"]) == (1, 1, 10)
    assert made["ssh_public_key"].startswith("ssh-ed25519 ")
    assert "PRIVATE" not in made["ssh_public_key"]
    # The key that logs in is the one whose public half went into the Cube.
    login = load_private_key(cubes.connected[0]["private_key"])
    assert made["ssh_public_key"] == f"{login.get_name()} {login.get_base64()}"


@skip_on_macos_bsd_chmod
def test_the_default_deadline_is_two_hours_and_the_default_name_says_job(client, cubes, project):
    run_job(client, spec(project), "true")

    assert cubes.created[0]["delete_after"] == 120
    assert cubes.created[0]["name"].startswith("job-")


@skip_on_macos_bsd_chmod
def test_a_snapshot_creates_the_cube_from_it_and_leaves_the_disk_to_the_snapshot(
    client, cubes, project
):
    run_job(client, spec(project, image=None, snapshot_id="snap-9"), "true")

    (made,) = cubes.created
    assert made["snapshot_id"] == "snap-9" and made["image"] is None and made["disk_gb"] is None


@skip_on_macos_bsd_chmod
def test_the_exit_code_of_a_failing_command_passes_through_and_the_cube_is_still_deleted(
    client, cubes, project
):
    result = run_job(client, spec(project), "echo bad >&2; exit 3")

    assert result.exit_code == 3 and result.stderr == "bad\n"
    assert result.deleted is True and cubes.deleted == ["cube-1"]


@skip_on_macos_bsd_chmod
def test_a_list_command_is_one_command_with_quoted_arguments(client, project):
    result = run_job(client, spec(project), ["echo", "a b", "$(id)", "x; id"])

    assert result.stdout == "a b $(id) x; id\n"


@skip_on_macos_bsd_chmod
def test_env_and_cwd_reach_the_command(client, project, server):
    result = run_job(
        client,
        spec(project, remote_path="work/app"),
        "pwd; echo $GREETING",
        env={"GREETING": "hi there"},
    )

    assert result.stdout == f"{server.home}/work/app\nhi there\n"


@skip_on_macos_bsd_chmod
def test_pull_copies_result_files_back_even_when_the_command_fails(client, project):
    result = run_job(
        client,
        spec(project),
        "mkdir -p out && echo '<r/>' > out/results.xml; exit 1",
        pull=["out"],
    )

    assert result.exit_code == 1
    assert result.pulled is not None and result.pulled.transferred == ["out/results.xml"]
    assert (project / "out" / "results.xml").read_text() == "<r/>\n"


@skip_on_macos_bsd_chmod
def test_a_pull_that_fails_is_reported_and_never_changes_the_exit_code(client, cubes, project):
    result = run_job(client, spec(project), "exit 0", pull=["not/there"])

    assert result.exit_code == 0 and result.pulled is None
    assert "not/there" in (result.pull_error or "")
    assert result.deleted is True


@skip_on_macos_bsd_chmod
def test_keep_leaves_the_cube_and_reports_its_deadline(client, cubes, project):
    steps: list[str] = []

    result = run_job(client, spec(project), "true", keep=True, on_status=steps.append)

    assert (result.created, result.deleted, result.kept) == (True, False, True)
    assert result.delete_at == "2026-12-07T00:00:00Z"
    assert cubes.deleted == [] and "deleting Cube" not in steps


@skip_on_macos_bsd_chmod
def test_a_cube_that_already_exists_is_used_and_never_deleted(client, cubes, project):
    key = load_key_text()

    result = run_job(client, spec(project, image=None, cube_id="cube-old", private_key=key), "true")

    assert (result.cube_id, result.created, result.deleted) == ("cube-old", False, False)
    assert cubes.created == [] and cubes.deleted == []


def load_key_text() -> str:
    from exec_server import ed25519_pair

    return ed25519_pair()[0]


def test_a_failed_sync_deletes_the_cube_and_raises_a_job_error_with_the_cause(
    client, cubes, project, server
):
    (server.home / "blocked").write_text("a file where the folder should go")

    with pytest.raises(RunJobError) as caught:
        run_job(client, spec(project, remote_path="blocked/app"), "true")

    error = caught.value
    assert (error.cube_id, error.deleted, error.delete_error) == ("cube-1", True, None)
    assert isinstance(error.__cause__, SyncError)
    assert cubes.deleted == ["cube-1"]
    assert isinstance(error, KrovaError)


def test_a_cube_that_never_runs_is_deleted(client, cubes, project):
    cubes.wait_error = CubeFailedError("died", cube_id="cube-1", state="error")

    with pytest.raises(RunJobError) as caught:
        run_job(client, spec(project), "true")

    assert caught.value.deleted is True and isinstance(caught.value.__cause__, CubeFailedError)
    assert cubes.deleted == ["cube-1"]


@skip_on_macos_bsd_chmod
def test_a_command_timeout_deletes_the_cube_and_keeps_the_partial_output(client, cubes, project):
    with pytest.raises(RunJobError) as caught:
        run_job(client, spec(project), "echo started; sleep 30", timeout=1)

    cause = caught.value.__cause__
    assert isinstance(cause, RunTimeoutError) and cause.stdout == "started\n"
    assert cubes.deleted == ["cube-1"]


def test_ctrl_c_deletes_the_cube_and_then_lets_the_interrupt_through(client, cubes, project):
    cubes.connect_errors = [KeyboardInterrupt()]

    with pytest.raises(KeyboardInterrupt):
        run_job(client, spec(project), "true")

    assert cubes.deleted == ["cube-1"]


@skip_on_macos_bsd_chmod
def test_the_connection_is_closed_before_the_cube_is_deleted(client, cubes, project):
    run_job(client, spec(project), "true")

    (shell,) = cubes.shells
    transport = shell._ssh.get_transport()
    assert transport is None or not transport.is_active()


@skip_on_macos_bsd_chmod
def test_a_delete_that_fails_is_reported_not_hidden(client, cubes, project):
    cubes.delete_error = KrovaError("api down", status=500)

    result = run_job(client, spec(project), "echo hi")

    assert result.exit_code == 0 and result.deleted is False
    assert "api down" in (result.delete_error or "")


def test_a_failure_and_a_failed_delete_are_both_reported(client, cubes, project):
    cubes.wait_error = CubeFailedError("died", cube_id="cube-1", state="error")
    cubes.delete_error = KrovaError("api down", status=500)

    with pytest.raises(RunJobError) as caught:
        run_job(client, spec(project), "true")

    assert caught.value.deleted is False and "api down" in (caught.value.delete_error or "")


def test_a_failed_create_raises_the_api_error_itself_because_nothing_exists_to_clean_up(
    client, cubes, project
):
    cubes.create_error = KrovaError("no capacity", status=503)

    with pytest.raises(KrovaError, match="no capacity") as caught:
        run_job(client, spec(project), "true")

    assert not isinstance(caught.value, RunJobError)
    assert cubes.deleted == []


@skip_on_macos_bsd_chmod
def test_ssh_that_is_not_ready_yet_is_retried(client, cubes, project):
    cubes.ssh_ready_after = 2
    cubes.connect_errors = [OSError("connection refused")]

    result = run_job(client, spec(project), "echo hi")

    assert result.stdout == "hi\n" and cubes.ssh_calls >= 4


def test_a_real_host_key_mismatch_is_not_retried(client, cubes, project):
    cubes.connect_errors = [HostKeyMismatchError("does not match"), OSError("never reached")]

    with pytest.raises(RunJobError) as caught:
        run_job(client, spec(project), "true")

    assert isinstance(caught.value.__cause__, HostKeyMismatchError)
    assert len(cubes.connected) == 1 and cubes.deleted == ["cube-1"]


def test_giving_up_on_ssh_deletes_the_cube(client, cubes, project):
    cubes.connect_errors = [OSError("refused")] * 1000

    started = time.monotonic()
    with pytest.raises(RunJobError, match="Timed out") as caught:
        run_job(client, spec(project), "true", wait_timeout=0.3)

    assert time.monotonic() - started < 20
    assert caught.value.deleted is True and cubes.deleted == ["cube-1"]


@pytest.mark.parametrize(
    ("changes", "command", "match"),
    [
        ({"image": None}, "true", "image or snapshot_id"),
        ({"image": "x", "snapshot_id": "s"}, "true", "not both"),
        ({"image": None, "cube_id": "c"}, "true", "private_key"),
        ({"ssh_public_key": "ssh-ed25519 AAAA"}, "true", "private_key"),
        ({"vcpu": 0}, "true", "vcpu"),
        ({"vcpu": 1.5}, "true", "vcpu"),
        ({"ram_gb": 0}, "true", "ram_gb"),
        ({"disk_gb": 0}, "true", "disk_gb"),
        ({"delete_after_minutes": 4}, "true", "delete_after_minutes"),
        ({"delete_after_minutes": 43201}, "true", "delete_after_minutes"),
        ({}, "", "command is empty"),
        ({}, "   ", "command is empty"),
        ({}, [], "command is empty"),
        ({"local_dir": "/no/such/folder/xyz"}, "true", "does not exist"),
        ({"remote_path": "~/x"}, "true", "~"),
        ({"exclude": ["!x"]}, "true", "negated"),
    ],
)
def test_bad_arguments_are_refused_before_a_cube_is_created(
    client, cubes, project, changes, command, match
):
    with pytest.raises((ValueError, SyncError), match=match):
        run_job(client, spec(project, **changes), command)

    assert cubes.created == [] and cubes.deleted == []


@pytest.mark.parametrize("bad", ["../secret", "/etc/passwd", ".git/config", ".husky/x", "a\\b"])
def test_a_bad_pull_path_is_refused_before_a_cube_is_created(client, cubes, project, bad):
    with pytest.raises(SyncError):
        run_job(client, spec(project), "true", pull=[bad])

    assert cubes.created == []


@skip_on_macos_bsd_chmod
def test_the_private_key_is_in_no_result_and_no_message(client, cubes, project):
    result = run_job(client, spec(project), "echo hi")
    private = cubes.connected[0]["private_key"]

    assert private not in repr(result) and "PRIVATE KEY" not in repr(result)


@skip_on_macos_bsd_chmod
def test_the_module_does_not_keep_the_generated_key(client, cubes, project):
    run_job(client, spec(project), "true")

    assert not any("PRIVATE KEY" in str(value) for value in vars(jobs_module).values())


@skip_on_macos_bsd_chmod
def test_a_dropped_connection_is_reported_and_nothing_is_pulled(client, cubes, project, server):
    def drop(_text: str) -> None:
        for transport in server.transports:
            transport.close()

    steps: list[str] = []

    result = run_job(
        client,
        spec(project),
        "echo started; sleep 2",
        pull=["a.txt"],
        on_stdout=drop,
        on_status=steps.append,
    )

    assert result.connection_lost is True and result.exit_code == -1
    assert result.pulled is None and result.pull_error is None
    assert result.deleted is True and cubes.deleted == ["cube-1"]
    assert any("lost the connection" in s for s in steps)


@skip_on_macos_bsd_chmod
def test_a_run_that_ends_normally_is_not_connection_lost(client, project):
    assert run_job(client, spec(project), "exit 3").connection_lost is False


def test_resumes_a_paused_cube_it_was_given(client, cubes, project, server):
    cubes.state = "paused"
    key, _ = jobs_module._generate_key()

    result = run_job(client, spec(project, image=None, cube_id="cube-1", private_key=key), "true")

    assert result.exit_code == 0
    assert cubes.resumed == ["cube-1"]
    assert cubes.deleted == []
