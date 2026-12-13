"""``sandbox_up``, ``sandbox_down`` and ``sandbox_status`` against a fake Krova API (a mock HTTP
transport behind the real client) and a real SSH server that runs every command with the local
``/bin/sh``. Ported from the Node SDK's ``sandbox-up.test.ts``."""

from __future__ import annotations

import json
import os
import re
import stat
import traceback

import pytest
from sandbox_fixture import SandboxFixture, start_sandbox_fixture
from sshd_helper import tools_missing

from krova import KrovaError, PrivateKeyError, Sandbox, sandbox_down, sandbox_status, sandbox_up
from krova.sandbox import (
    RemoteCommandError,
    SandboxDownError,
    SandboxError,
    SandboxUpError,
    Secret,
    SecretsError,
    SpecError,
    UpEvent,
    mask_secrets,
    public_key_of,
    validate_spec,
)
from krova.sandbox.remote import run_script

pytestmark = pytest.mark.skipif(
    bool(tools_missing()), reason=f"needs {', '.join(tools_missing())} on this machine"
)

SECRET = "s3cr3t-token-VALUE-9f2c"


@pytest.fixture
def fx(tmp_path) -> SandboxFixture:
    home = tmp_path / "home"
    home.mkdir()
    fixture = start_sandbox_fixture(home)
    try:
        yield fixture
    finally:
        fixture.close()


def spec_of(**extra):
    return validate_spec({"version": 1, "name": "demo", **extra}).spec


class Run:
    def __init__(self) -> None:
        self.events: list[UpEvent] = []
        self.output: list[str] = []


def up(fx, spec, run=None, **options):
    run = run or Run()
    defaults = {
        "private_key": fx.private_key,
        "poll_interval": 0.005,
        "ssh_retry": 0.02,
        "on_event": run.events.append,
        "on_output": lambda o: run.output.append(o.text),
    }
    return sandbox_up(fx.client, spec, **{**defaults, **options})


def read(fx, rel: str) -> str:
    return (fx.home / rel).read_text()


def posts(fx):
    return fx.method_requests("POST", "/cubes")


# A new sandbox -----------------------------------------------------------------------------------


def test_creates_a_cube_with_the_specs_body_no_user_data_the_label_and_an_idempotency_key(fx):
    spec = spec_of(
        image="debian-12",
        resources={"vcpu": 4, "ramGb": 8, "diskGb": 40},
        region="us-east",
        ttl="2h",
        idle={"after": "30m", "action": "delete"},
        labels={"team": "ml"},
        env={"APP": "one"},
        secrets=["TOKEN"],
    )

    result = up(fx, spec, secret_values={"TOKEN": SECRET})

    body = json.loads(posts(fx)[0].body)
    assert body["name"] == "demo" and body["image"] == "debian-12"
    assert body["resources"] == {"vcpu": 4, "ramGb": 8, "diskGb": 40}
    assert body["region"] == "us-east"
    assert body["sandbox"] is True and body["deleteAfter"] == 120
    assert body["idleTimeoutMinutes"] == 30 and body["idleAction"] == "delete"
    # The create-time marker sandbox-run is replaced by sandbox-id right after (see
    # test_sandbox_review2).
    assert body["labels"]["team"] == "ml" and body["labels"]["sandbox"] == "demo"
    assert set(body["labels"]) == {"team", "sandbox", "sandbox-run"}
    assert body["sshPublicKey"] == public_key_of(fx.private_key)
    assert "userData" not in body
    assert re.fullmatch(r"sandbox-[0-9a-f]{32}-\d+", posts(fx)[0].headers["idempotency-key"])
    assert result.created is True and result.name == "demo" and result.user == "ubuntu"
    assert result.secrets == ["TOKEN"]
    assert result.spec_hash is not None and result.spec_hash.startswith("h1-")


def test_passes_the_auto_region_to_the_create_unchanged(fx):
    up(fx, spec_of(region="auto"))

    assert json.loads(posts(fx)[0].body)["region"] == "auto"


def test_sends_no_deadline_for_ttl_null_and_no_disk_size_for_a_template_and_skips_setup(fx):
    run = Run()
    up(fx, spec_of(ttl=None, template="snap_9", setup="touch should-not-run"), run)

    body = json.loads(posts(fx)[0].body)
    assert "sandbox" not in body and "deleteAfter" not in body
    assert body["snapshotId"] == "snap_9" and "image" not in body
    assert body["resources"] == {"vcpu": 2, "ramGb": 4}
    assert (
        not (fx.home / "should-not-run").exists()
        and not (fx.home / "work" / "should-not-run").exists()
    )
    assert (
        UpEvent("setup", "skipped", "the Cube comes from a template, which already has its setup")
        in run.events
    )


def test_waits_for_running_then_runs_the_phases_in_order(fx):
    fx.boot_polls = 2
    run = Run()

    up(
        fx,
        spec_of(
            setup="echo setup >> $HOME/order",
            create="echo create >> $HOME/order",
            start="echo start >> $HOME/order",
            ready="echo ready >> $HOME/order",
        ),
        run,
        template_cache=False,
    )

    assert read(fx, "order") == "setup\ncreate\nstart\nready\n"
    done = [e.phase for e in run.events if e.status == "done"]
    assert [p for p in done if p in ("boot", "env", "setup", "create", "start", "ready")] == [
        "boot", "setup", "env", "create", "start", "ready",
    ]  # fmt: skip
    gets = [r for r in fx.requests if r.method == "GET" and r.url.endswith("/cubes/cube_1")]
    assert len(gets) >= 3


def test_writes_env_and_a_0600_secrets_file_owned_by_the_login_user_and_sources_them(fx):
    spec = spec_of(
        env={"APP": "one two", "Q": "it's"},
        secrets=["TOKEN"],
        create='printf "%s|%s|%s" "$APP" "$Q" "$TOKEN" > "$HOME/create.out"',
    )

    up(fx, spec, secret_values={"TOKEN": SECRET})

    assert read(fx, ".krova/env") == "APP='one two'\nQ='it'\\''s'\n"
    assert read(fx, ".krova/secrets.env") == f"TOKEN='{SECRET}'\n"
    status = (fx.home / ".krova/secrets.env").stat()
    assert stat.S_IMODE(status.st_mode) == 0o600 and status.st_uid == os.getuid()
    assert stat.S_IMODE((fx.home / ".krova").stat().st_mode) == 0o700
    assert read(fx, "create.out") == f"one two|it's|{SECRET}"
    assert "krova-sandbox-env" in read(fx, ".profile")


def test_gives_setup_only_setup_env_never_env_or_secrets_and_runs_it_before_they_are_written(fx):
    spec = spec_of(
        setupEnv={"ONLY_SETUP": "yes"},
        env={"APP": "one"},
        secrets=["TOKEN"],
        setup=(
            'printf "%s|%s|%s|%s" "$ONLY_SETUP" "${APP:-none}" "${TOKEN:-none}" '
            '"$(test -e "$HOME/.krova/secrets.env" && echo files || echo nofiles)" '
            '> "$HOME/setup.out"'
        ),
        create='printf "%s" "${ONLY_SETUP:-none}" > "$HOME/create.out"',
    )

    up(fx, spec, secret_values={"TOKEN": SECRET})

    assert read(fx, "setup.out") == "yes|none|none|nofiles"
    assert read(fx, "create.out") == "none"


def test_runs_a_list_command_with_no_shell_and_a_map_of_commands_in_parallel(fx):
    up(
        fx,
        spec_of(
            create={"a": "echo a > $HOME/a.out", "b": ["sh", "-c", "echo b > $HOME/b.out"]},
            start=["touch", "two words"],
        ),
    )

    assert read(fx, "a.out") == "a\n" and read(fx, "b.out") == "b\n"
    assert (fx.home / "work" / "two words").exists()


def test_writes_create_files_with_their_mode_and_baked_files_before_setup(fx):
    up(
        fx,
        spec_of(
            files=[
                {"path": "~/conf/app.conf", "content": "k=v\n", "mode": "0600"},
                {"path": "~/baked.txt", "content": "baked", "phase": "setup"},
            ],
            setup='cp "$HOME/baked.txt" "$HOME/seen-by-setup"',
        ),
    )

    assert read(fx, "conf/app.conf") == "k=v\n"
    assert stat.S_IMODE((fx.home / "conf/app.conf").stat().st_mode) == 0o600
    assert read(fx, "seen-by-setup") == "baked"


def test_runs_docker_compose_for_services_at_create(fx):
    with pytest.raises(SandboxUpError):
        up(fx, spec_of(services={"compose": ["a.yaml", "b.yaml"], "run": ["db"]}))

    assert any(
        all(word in c for word in ("docker", "compose", "a.yaml", "b.yaml", "db"))
        for c in fx.commands
    )


# ready -------------------------------------------------------------------------------------------


def test_retries_a_ready_command_until_it_passes(fx):
    up(
        fx,
        spec_of(
            ready=(
                'n=$(cat "$HOME/n" 2>/dev/null || echo 0); echo $((n+1)) > "$HOME/n"; '
                '[ "$n" -ge 2 ]'
            )
        ),
    )

    assert read(fx, "n").strip() == "3"


def test_fails_when_ready_never_passes_before_its_timeout_and_deletes_the_new_cube(fx):
    with pytest.raises(SandboxUpError) as caught:
        up(fx, spec_of(ready="false", timeouts={"ready": "1s"}))

    assert caught.value.phase == "ready" and caught.value.deleted is True
    assert "did not pass" in str(caught.value)
    assert fx.method_requests("DELETE")


def test_checks_a_url_with_curl_on_the_cube(fx):
    with pytest.raises(SandboxUpError):
        up(
            fx,
            spec_of(ready={"url": "http://127.0.0.1:9/", "status": 200}, timeouts={"ready": "1s"}),
        )

    assert any("curl" in c and "http://127.0.0.1:9/" in c for c in fx.commands)


# Running it again --------------------------------------------------------------------------------


def test_a_second_up_finds_the_cube_by_label_creates_nothing_runs_create_once_and_start_again(fx):
    spec = spec_of(
        env={"APP": "v1"},
        secrets=["TOKEN"],
        create='echo c >> "$HOME/create.count"',
        start='echo s >> "$HOME/start.count"',
    )

    first = up(fx, spec, secret_values={"TOKEN": SECRET})
    creates = len(posts(fx))
    second = up(fx, spec, secret_values={"TOKEN": "rotated-secret-VALUE-77"})

    assert first.created is True and second.created is False and second.cube_id == first.cube_id
    assert len(posts(fx)) == creates and len(fx.cubes) == 1
    assert read(fx, "create.count") == "c\n"
    assert read(fx, "start.count") == "s\ns\n"
    assert read(fx, ".krova/secrets.env") == "TOKEN='rotated-secret-VALUE-77'\n"
    assert stat.S_IMODE((fx.home / ".krova/secrets.env").stat().st_mode) == 0o600


def test_wakes_a_stopped_cube(fx):
    fx.add_own_cube("demo", state="stopped")

    result = up(fx, spec_of())

    assert result.created is False
    assert fx.method_requests("POST", "/wake")


def test_refuses_a_cube_in_the_error_state_naming_the_reason(fx):
    fx.add_cube(
        "demo",
        state="error",
        labels={"sandbox": "demo"},
        lastError={"code": "create_failed", "message": "no capacity"},
    )

    with pytest.raises(SandboxUpError, match="error state.*no capacity"):
        up(fx, spec_of())


def test_refuses_two_live_cubes_with_the_label_and_ignores_one_being_deleted(fx):
    fx.add_own_cube("demo")
    fx.add_cube("demo2", labels={"sandbox": "demo"})
    with pytest.raises(SpecError, match="2 Cubes carry the label sandbox=demo"):
        up(fx, spec_of())

    fx.cubes["cube_2"]["operation"] = "deleting"

    assert up(fx, spec_of()).cube_id == "cube_1"


def test_warns_when_the_spec_no_longer_matches_the_cube_and_does_not_delete_it(fx):
    fx.add_own_cube("demo", image="debian-12")

    result = up(fx, spec_of(image="ubuntu-24.04"))

    assert any("image" in w and "debian-12" in w for w in result.warnings)
    assert not fx.method_requests("DELETE")


# Failures ----------------------------------------------------------------------------------------


def test_a_failing_create_command_deletes_the_new_cube_and_says_which_phase_with_the_exit_code(fx):
    with pytest.raises(SandboxUpError) as caught:
        up(fx, spec_of(create="echo oops >&2; exit 3"))

    error = caught.value
    assert error.phase == "create" and error.cube_id == "cube_1" and error.deleted is True
    assert "exit code 3" in str(error) and "oops" in str(error)
    assert len(fx.method_requests("DELETE")) == 1


def test_keeps_the_cube_on_failure_when_asked(fx):
    with pytest.raises(SandboxUpError, match="kept") as caught:
        up(fx, spec_of(create="exit 1"), keep_on_failure=True)

    assert caught.value.deleted is False
    assert not fx.method_requests("DELETE")


def test_does_not_delete_a_cube_it_found_when_a_phase_fails(fx):
    fx.add_cube("demo", labels={"sandbox": "demo"})

    with pytest.raises(SandboxUpError, match="not made by this call"):
        up(fx, spec_of(start="exit 1"))

    assert not fx.method_requests("DELETE")


def test_a_command_that_outlives_its_timeout_fails_with_a_timeout_message(fx):
    with pytest.raises(SandboxUpError, match="timed out") as caught:
        up(fx, spec_of(create="sleep 30", timeouts={"create": "1s"}))

    assert caught.value.phase == "create"


def test_an_ssh_login_that_never_works_ends_with_the_cube_deleted_and_does_not_echo_the_key(fx):
    fx.refuse_ssh()

    with pytest.raises(SandboxUpError) as caught:
        up(fx, spec_of(), ssh_timeout=0.3)

    assert caught.value.phase == "ssh" and caught.value.deleted is True
    assert fx.private_key[40:80] not in str(caught.value)


def test_the_api_refusing_the_create_is_an_api_error_with_no_ssh(fx):
    fx.fail_create_with = (422, "plan limit")

    with pytest.raises(KrovaError) as caught:
        up(fx, spec_of())

    assert caught.value.status == 422 and not isinstance(caught.value, SandboxUpError)
    assert fx.commands == []


def test_stops_before_any_api_call_when_a_required_secret_has_no_value(fx):
    with pytest.raises(SecretsError, match="TOKEN") as caught:
        up(fx, spec_of(secrets=["TOKEN", "OTHER"]), secret_values={"OTHER": SECRET})

    assert caught.value.missing == ["TOKEN"] and fx.requests == []


def test_stops_before_any_api_call_for_a_key_it_cannot_read_or_a_sync_key(fx):
    with pytest.raises(PrivateKeyError):
        up(fx, spec_of(), private_key="not a key")
    with pytest.raises(SpecError, match="sync") as caught:
        up(fx, spec_of(sync={"from": ".", "to": "~/work"}))

    assert fx.requests == [] and "Nothing was created" in str(caught.value)


def test_stops_before_any_api_call_when_a_baked_file_cannot_be_read(fx):
    spec = spec_of(files=[{"path": "/a", "from": "/no/such/file", "phase": "setup"}])

    with pytest.raises(SpecError, match="Cannot read"):
        up(fx, spec)

    assert fx.requests == []


def test_ctrl_c_during_a_phase_deletes_the_new_cube_and_raises_keyboard_interrupt(fx):
    def interrupt(event):
        # Called on the main thread, where Ctrl-C lands.
        if (event.phase, event.status) == ("create", "start"):
            raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        up(fx, spec_of(create="echo hi"), on_event=interrupt)

    assert len(fx.method_requests("DELETE")) == 1


# The secret stays where it belongs ---------------------------------------------------------------


def test_the_secret_is_in_no_request_no_command_line_no_event_no_output_no_result_and_no_error(fx):
    run = Run()
    spec = spec_of(
        env={"APP": "one"},
        secrets=["TOKEN"],
        create='echo "token is $TOKEN"; echo "again $TOKEN" >&2; exit 4',
    )

    with pytest.raises(SandboxUpError) as caught:
        up(fx, spec, run, secret_values={"TOKEN": SECRET})

    error = caught.value
    seen = "\n".join(
        [
            json.dumps([vars(r) for r in fx.requests]),
            "\n".join(fx.commands),
            repr(run.events),
            "\n".join(run.output),
            str(error),
            repr(error),
            "".join(traceback.format_exception(error)),
        ]
    )
    assert SECRET not in seen
    assert "token is ***" in "".join(run.output)
    assert "exit code 4" in str(error)
    assert error.__cause__ is None and error.__context__ is None


def test_a_timed_out_command_leaves_no_output_in_the_error_or_its_chain(fx):
    spec = spec_of(
        secrets=["TOKEN"], create='echo "partial $TOKEN"; sleep 30', timeouts={"create": "1s"}
    )

    with pytest.raises(SandboxUpError) as caught:
        up(fx, spec, secret_values={"TOKEN": SECRET})

    error = caught.value
    assert SECRET not in "".join(traceback.format_exception(error))
    assert error.__cause__ is None and error.__context__ is None


def test_a_timed_out_script_error_does_not_hold_what_the_command_printed_even_in_its_chain(fx):
    shell = fx.server.connect()
    try:
        with pytest.raises(RemoteCommandError) as caught:
            run_script(
                shell, f'echo "partial {SECRET}"; sleep 30', timeout=0.5, mask=mask_secrets([])
            )
    finally:
        shell.close()

    error = caught.value
    assert error.timed_out is True
    assert error.__context__ is None and error.__cause__ is None
    assert SECRET not in "".join(traceback.format_exception(error))


def test_the_secret_is_in_no_request_or_command_line_on_success_and_the_result_names_it_only(fx):
    run = Run()

    result = up(fx, spec_of(secrets=["TOKEN"]), run, secret_values={"TOKEN": SECRET})

    seen = "\n".join(
        [
            json.dumps([vars(r) for r in fx.requests]),
            "\n".join(fx.commands),
            repr(result),
            repr(run.events),
            "".join(run.output),
        ]
    )
    assert SECRET not in seen
    assert read(fx, ".krova/secrets.env") == f"TOKEN='{SECRET}'\n"


def test_the_secret_is_not_in_the_cube_record_the_api_returns(fx):
    up(fx, spec_of(secrets=["TOKEN"]), secret_values={"TOKEN": SECRET})

    assert SECRET not in repr(fx.client.cubes.get("cube_1").data)


def test_a_secret_value_given_as_a_secret_object_works_and_prints_as_stars(fx):
    secret = Secret(SECRET)

    up(fx, spec_of(secrets=["TOKEN"]), secret_values={"TOKEN": secret})

    assert read(fx, ".krova/secrets.env") == f"TOKEN='{SECRET}'\n"
    assert SECRET not in repr({"TOKEN": secret})


def test_no_command_line_the_fake_sshd_saw_holds_a_secret_value_or_a_private_key(fx):
    up(fx, spec_of(secrets=["TOKEN"], env={"A": "b"}), secret_values={"TOKEN": SECRET})

    for command in fx.commands:
        assert SECRET not in command and "PRIVATE KEY" not in command


# sandbox_down ------------------------------------------------------------------------------------


def test_down_deletes_the_cube_found_by_label_and_no_other(fx):
    fx.add_own_cube("demo")
    fx.add_own_cube("other")

    result = sandbox_down(fx.client, "demo", private_key=fx.private_key)

    assert (result.name, result.found) == ("demo", 1)
    assert [(a.id, a.action) for a in result.cubes] == [("cube_1", "delete")]
    assert [r.url.split("?")[0].rsplit("/", 1)[-1] for r in fx.method_requests("DELETE")] == [
        "cube_1"
    ]


def test_down_does_nothing_successfully_when_there_is_no_such_sandbox(fx):
    result = sandbox_down(fx.client, "ghost", private_key=fx.private_key)

    assert (result.found, result.cubes) == (0, [])
    assert not fx.method_requests("DELETE")


def test_down_powers_off_instead_when_asked_to_keep_it(fx):
    fx.add_own_cube("demo")

    result = sandbox_down(fx.client, "demo", stop=True, private_key=fx.private_key)

    assert [(a.id, a.action) for a in result.cubes] == [("cube_1", "stop")]
    assert fx.method_requests("POST", "/power-off") and not fx.method_requests("DELETE")


def test_down_skips_a_cube_that_is_already_being_deleted(fx):
    fx.add_own_cube("demo", operation="deleting")

    assert sandbox_down(fx.client, "demo", private_key=fx.private_key).found == 0


def test_up_then_down_then_up_again_makes_a_new_cube(fx):
    up(fx, spec_of())
    sandbox_down(fx.client, "demo", private_key=fx.private_key)

    again = up(fx, spec_of())

    assert again.created is True and again.cube_id == "cube_2"


def test_down_refuses_a_name_that_is_not_a_label_value_before_any_api_call(fx):
    for bad in ("a b", "x" * 64, "", "a,b", "a\n"):
        with pytest.raises(SpecError):
            sandbox_down(fx.client, bad, private_key=fx.private_key)

    assert fx.requests == []


class MislabeledApi:
    """What an API that ignored the label filter would answer: the Cubes it has, filtered or not."""

    def __init__(self, fx) -> None:
        self.fx = fx

    def __getattr__(self, name):
        return getattr(self.fx.client, name)

    @property
    def cubes(self):
        fixture = self.fx
        real = fixture.client.cubes

        class Unfiltered:
            def list(self, *, labels=None):
                return real.list()  # the filter is dropped, as by a server that ignores it

            def __getattr__(self, name):
                return getattr(real, name)

        return Unfiltered()


def test_down_refuses_a_cube_without_the_sandboxs_own_label_and_touches_nothing(fx):
    fx.add_own_cube("demo")
    fx.add_cube("somebody-elses-database", labels={"team": "data"})
    fx.add_cube("another-sandbox", labels={"sandbox": "other"})

    with pytest.raises(SandboxDownError) as caught:
        sandbox_down(MislabeledApi(fx), "demo", private_key=fx.private_key)

    assert sorted(caught.value.cube_ids) == ["cube_2", "cube_3"]
    assert not fx.method_requests("DELETE") and not fx.method_requests("POST", "/power-off")


def test_down_with_stop_refuses_a_foreign_cube_the_same_way(fx):
    fx.add_cube("somebody-elses-database", labels={"team": "data"})

    with pytest.raises(SandboxDownError):
        sandbox_down(MislabeledApi(fx), "demo", stop=True, private_key=fx.private_key)

    assert not fx.method_requests("POST", "/power-off")


def test_down_refuses_a_protected_cube_and_touches_nothing(fx):
    fx.add_own_cube("demo", terminationProtection=True)

    with pytest.raises(SandboxDownError, match="termination protection") as caught:
        sandbox_down(fx.client, "demo", private_key=fx.private_key)

    assert caught.value.cube_ids == ["cube_1"]
    assert not fx.method_requests("DELETE")
    with pytest.raises(SandboxDownError):
        sandbox_down(fx.client, "demo", stop=True, private_key=fx.private_key)
    assert not fx.method_requests("POST", "/power-off")


def test_up_will_not_write_secrets_to_a_cube_that_lacks_the_label(fx):
    fx.add_cube("somebody-elses-database", labels={"team": "data"})

    with pytest.raises(SandboxError, match="do not carry the label"):
        sandbox_up(
            MislabeledApi(fx),
            spec_of(secrets=["TOKEN"]),
            private_key=fx.private_key,
            secret_values={"TOKEN": SECRET},
        )

    assert fx.commands == [] and not posts(fx)


# sandbox_status ----------------------------------------------------------------------------------


def test_status_reports_the_cube_from_the_api_without_ssh_when_no_key_is_given(fx):
    fx.add_cube("demo", labels={"sandbox": "demo"}, state="stopped")

    status = sandbox_status(fx.client, "demo")

    assert (
        status.found is True and status.cubes[0].state == "stopped" and status.checks == "skipped"
    )
    assert fx.commands == []


def test_status_says_not_found_for_an_unknown_name(fx):
    status = sandbox_status(fx.client, "ghost")

    assert status.found is False and status.cubes == []


def test_status_checks_ready_and_ports_over_ssh_with_a_key_and_the_spec(fx):
    up(fx, spec_of(ready='test -f "$HOME/ok"', create='touch "$HOME/ok"'))

    ok = sandbox_status(
        fx.client,
        "demo",
        private_key=fx.private_key,
        spec=spec_of(ready='test -f "$HOME/ok"', ports=[1]),
        run_ready=True,
    )
    bad = sandbox_status(
        fx.client, "demo", private_key=fx.private_key, spec=spec_of(ready="false"), run_ready=True
    )

    assert ok.checks == "done" and ok.ready is True
    assert ok.ports is not None and (ok.ports[0].port, ok.ports[0].listening) == (1, False)
    assert bad.ready is False


# Sandbox.create ----------------------------------------------------------------------------------


def test_sandbox_create_reads_the_file_and_the_secrets_then_down_deletes_it(fx, tmp_path):
    spec_file = tmp_path / "proj" / "krova.yaml"
    spec_file.parent.mkdir()
    spec_file.write_text(
        "version: 1\nenv: {APP: one}\nsecrets: [TOKEN]\n"
        "create: 'printf %s \"$TOKEN\" > $HOME/t.out'\n"
    )

    sandbox = Sandbox.create(
        fx.client,
        spec_file,
        private_key=fx.private_key,
        secret_source={"TOKEN": SECRET},
        allow_secret_env=["TOKEN"],
        poll_interval=0.005,
        ssh_retry=0.02,
    )

    assert sandbox.name == "proj" and sandbox.cube_id == "cube_1"
    assert read(fx, "t.out") == SECRET
    assert SECRET not in repr(sandbox) and SECRET not in repr(sandbox.result)
    assert sandbox.status().found is True
    assert sandbox.down().found == 1


def test_sandbox_create_accepts_a_mapping_and_stops_before_any_api_call_without_a_secret(fx):
    with pytest.raises(SecretsError):
        Sandbox.create(
            fx.client,
            {"version": 1, "name": "m", "secrets": ["NOPE_TOKEN_XYZ"]},
            private_key=fx.private_key,
            secret_source={},
            allow_secret_env=["NOPE_TOKEN_XYZ"],
        )

    assert fx.requests == []
    sandbox = Sandbox.create(
        fx.client,
        {"version": 1, "name": "m"},
        private_key=fx.private_key,
        poll_interval=0.005,
        ssh_retry=0.02,
    )
    assert sandbox.name == "m"


def test_remote_command_error_carries_the_exit_code_and_the_masked_tail():
    error = RemoteCommandError(exit_code=3, timed_out=False, tail="oops", command_name="a")

    assert str(error) == 'command "a" failed with exit code 3: oops'
    assert (error.exit_code, error.timed_out) == (3, False)
