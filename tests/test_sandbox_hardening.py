"""The fixes from the security review of the Node twin (krova-node PR 116), ported and tested:
adoption and down never touch a protected Cube, empty host keys are retried, baked files and
secret sources stay where the caller allowed, masking holds across chunks, base64 and URL forms and
truncation, a derived Idempotency-Key, SIGTERM, and the small ones."""

from __future__ import annotations

import base64
import os
import re
import signal
import threading
import time
import traceback
import urllib.parse

import pytest
from sandbox_fixture import SandboxFixture, start_sandbox_fixture
from sshd_helper import tools_missing

from krova import HostKeyMismatchError, Sandbox, sandbox_down, sandbox_status, sandbox_up
from krova.sandbox import (
    ResolvedSecret,
    SandboxDownError,
    SandboxError,
    SandboxUpError,
    Secret,
    SecretsError,
    SpecError,
    UpEvent,
    load_spec_file,
    mask_secrets,
    parse_spec_text,
    public_key_of,
    resolve_secrets,
    secret_sources,
    validate_spec,
)
from krova.sandbox.remote import run_script
from krova.sandbox.up import idempotency_key_for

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


def up(fx, spec, **options):
    defaults = {"private_key": fx.private_key, "poll_interval": 0.005, "ssh_retry": 0.02}
    return sandbox_up(fx.client, spec, **{**defaults, **options})


# 1. Adoption and down never touch a protected Cube ---------------------------------------------


@pytest.mark.parametrize("state", ["running", "stopped"])
def test_up_will_not_adopt_a_protected_cube_and_changes_nothing(fx, state):
    fx.add_cube("demo", state=state, labels={"sandbox": "demo"}, terminationProtection=True)

    with pytest.raises(SandboxError, match="termination protection") as caught:
        up(fx, spec_of(secrets=["TOKEN"], create="touch $HOME/x"), secret_values={"TOKEN": SECRET})

    assert "cube_1" in str(caught.value)
    assert fx.commands == []
    assert not fx.method_requests("POST") and not fx.method_requests("DELETE")


def test_a_hand_labeled_foreign_cube_that_is_protected_is_left_alone_by_up_and_down(fx):
    # Somebody labeled their own database sandbox=demo by hand and protected it.
    fx.add_cube("their-db", labels={"sandbox": "demo", "team": "data"}, terminationProtection=True)

    with pytest.raises(SandboxError):
        up(fx, spec_of())
    for stop in (False, True):
        with pytest.raises(SandboxDownError):
            sandbox_down(fx.client, "demo", stop=stop, private_key=fx.private_key)

    assert fx.commands == []
    assert not fx.method_requests("DELETE") and not fx.method_requests("POST")


def test_status_only_reads_so_it_works_on_a_protected_cube(fx):
    fx.add_cube("demo", labels={"sandbox": "demo"}, terminationProtection=True)

    assert sandbox_status(fx.client, "demo").found is True


def test_down_refuses_more_than_one_match_unless_asked_and_up_says_how(fx):
    fx.add_own_cube("demo")
    fx.add_own_cube("demo-2", sandbox="demo")

    with pytest.raises(SandboxDownError, match="allow_many") as caught:
        sandbox_down(fx.client, "demo", private_key=fx.private_key)
    assert caught.value.cube_ids == ["cube_1", "cube_2"]
    assert not fx.method_requests("DELETE")
    with pytest.raises(SpecError, match="allow_many"):
        up(fx, spec_of())

    result = sandbox_down(fx.client, "demo", allow_many=True, private_key=fx.private_key)

    assert result.found == 2 and len(fx.method_requests("DELETE")) == 2


# 2. Empty host keys are retried, a mismatch is not ---------------------------------------------


def test_empty_host_keys_are_retried_with_backoff_and_the_new_cube_is_kept(fx):
    fx.ssh_empty_polls = 3

    result = up(fx, spec_of(create="echo ok > $HOME/ok"), ssh_timeout=30)

    ssh_gets = [r for r in fx.requests if r.method == "GET" and r.url.endswith("/ssh")]
    assert result.created is True and len(ssh_gets) == 4
    assert not fx.method_requests("DELETE")
    assert (fx.home / "ok").read_text() == "ok\n"


def test_host_keys_that_never_arrive_end_after_the_deadline_not_before(fx):
    fx.ssh_empty_polls = 10_000
    started = time.monotonic()
    deleted_at: list[float] = []
    fx.on_delete = lambda: deleted_at.append(time.monotonic())

    with pytest.raises(SandboxUpError, match="host keys") as caught:
        up(fx, spec_of(), ssh_timeout=0.6)

    assert caught.value.phase == "ssh" and caught.value.deleted is True
    assert deleted_at and deleted_at[0] - started >= 0.6
    assert len([r for r in fx.requests if r.url.endswith("/ssh")]) >= 3


def test_a_host_key_that_does_not_match_is_never_retried(fx):
    other = start_sandbox_fixture(fx.home / "other")  # a second server with its own host key
    wrong = other.ssh_answer["hostKeys"]
    other.close()
    fx.ssh_answer = {**fx.ssh_answer, "hostKeys": wrong}

    with pytest.raises(SandboxUpError, match="host key") as caught:
        up(fx, spec_of(), ssh_timeout=30)

    assert caught.value.phase == "ssh"
    assert len([r for r in fx.requests if r.url.endswith("/ssh")]) == 1
    assert HostKeyMismatchError.__name__ in repr(caught.value) or "host key" in str(caught.value)


# 3. Baked files and secret sources stay where the caller allowed -------------------------------


def write(path, text="x"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def test_a_baked_file_may_not_leave_the_specs_folder(tmp_path):
    write(tmp_path / "outside.txt")
    write(tmp_path / "proj" / "ok.txt")
    write(tmp_path / "proj" / "sub" / "deep.txt")
    for source in ("../outside.txt", str(tmp_path / "outside.txt"), "sub/../../outside.txt"):
        spec_file = write(
            tmp_path / "proj" / "krova.yaml",
            f"version: 1\nname: a\nfiles: [{{path: /a, from: '{source}', phase: setup}}]\n",
        )
        with pytest.raises(SpecError, match="outside the folder of the spec") as caught:
            load_spec_file(spec_file)
        assert caught.value.issues[0].path == "/files/0/from"
    spec_file = write(
        tmp_path / "proj" / "krova.yaml",
        "version: 1\nname: a\nfiles: [{path: /a, from: sub/deep.txt}, {path: /b, from: ok.txt}]\n",
    )

    assert len(load_spec_file(spec_file).spec.files) == 2


def test_a_symlink_inside_the_folder_that_points_outside_is_refused(tmp_path):
    write(tmp_path / "secret.txt", "hunter2")
    folder = tmp_path / "proj"
    folder.mkdir()
    (folder / "link.txt").symlink_to(tmp_path / "secret.txt")
    spec_file = write(
        folder / "krova.yaml", "version: 1\nname: a\nfiles: [{path: /a, from: link.txt}]\n"
    )

    with pytest.raises(SpecError, match="outside the folder of the spec"):
        load_spec_file(spec_file)


def test_a_relative_baked_file_in_a_mapping_spec_has_no_folder_and_is_refused_at_read(tmp_path):
    from krova.sandbox import SpecFile, read_baked_file

    with pytest.raises(SpecError, match="absolute"):
        read_baked_file(SpecFile(path="/a", mode="0644", phase="setup", from_="relative.txt"))


def declared(*items):
    return [ResolvedSecret(name=n, from_=f, required=True) for n, f in items]


def test_an_environment_source_needs_an_explicit_opt_in_and_the_error_lists_the_sources():
    with pytest.raises(SecretsError) as caught:
        resolve_secrets(declared(("API_TOKEN", "MY_TOKEN"), ("B", "B")), env={"MY_TOKEN": SECRET})

    message = str(caught.value)
    assert "API_TOKEN (environment variable MY_TOKEN)" in message and "allow_env" in message
    assert SECRET not in message
    ok = resolve_secrets(
        declared(("API_TOKEN", "MY_TOKEN")), env={"MY_TOKEN": SECRET}, allow_env=["MY_TOKEN"]
    )
    assert ok.values["API_TOKEN"].reveal() == SECRET


def test_a_file_source_outside_the_specs_folder_needs_an_opt_in(tmp_path):
    folder = tmp_path / "proj"
    outside = write(tmp_path / "elsewhere" / "tok", SECRET)
    inside = write(folder / "tok", SECRET)

    got = resolve_secrets(declared(("T", f"file:{inside}")), spec_dir=folder)
    assert got.values["T"].reveal() == SECRET
    with pytest.raises(SecretsError, match="allow_files"):
        resolve_secrets(declared(("T", f"file:{outside}")), spec_dir=folder)
    with pytest.raises(SecretsError, match="allow_files"):
        resolve_secrets(declared(("T", f"file:{inside}")))  # no spec folder: nothing is inside
    allowed = resolve_secrets(
        declared(("T", f"file:{outside}")), spec_dir=folder, allow_files=[outside.parent]
    )
    assert allowed.values["T"].reveal() == SECRET


def test_a_symlink_to_a_secret_file_outside_the_folder_is_not_inside_it(tmp_path):
    outside = write(tmp_path / "elsewhere" / "tok", SECRET)
    folder = tmp_path / "proj"
    folder.mkdir()
    (folder / "link").symlink_to(outside)

    with pytest.raises(SecretsError, match="allow_files"):
        resolve_secrets(declared(("T", f"file:{folder / 'link'}")), spec_dir=folder)


def test_secret_sources_lists_names_and_places_never_values():
    listed = secret_sources(declared(("A", "A"), ("B", "file:/x/y")))

    assert listed == ["A (environment variable A)", "B (file /x/y)"]


def test_sandbox_create_lists_the_secret_sources_before_anything_is_sent_and_needs_the_opt_in(
    fx, tmp_path
):
    spec_file = write(
        tmp_path / "proj" / "krova.yaml",
        "version: 1\nsecrets:\n  API_TOKEN: {from: MY_TOKEN}\n",
    )
    seen: list[tuple[str, int]] = []

    def on_event(event: UpEvent) -> None:
        seen.append((event.detail or "", len(fx.requests)))

    common = {
        "private_key": fx.private_key,
        "secret_source": {"MY_TOKEN": SECRET},
        "poll_interval": 0.005,
        "ssh_retry": 0.02,
        "on_event": on_event,
    }
    with pytest.raises(SecretsError, match="allow_secret_env"):
        Sandbox.create(fx.client, spec_file, **common)
    assert fx.requests == []

    Sandbox.create(fx.client, spec_file, allow_secret_env=["MY_TOKEN"], **common)

    listed = [s for s in seen if "MY_TOKEN" in s[0]]
    assert listed and listed[0][1] == 0 and SECRET not in repr(seen)
    assert (fx.home / ".krova/secrets.env").read_text() == f"API_TOKEN='{SECRET}'\n"


# 4. Masking: chunks, truncation, other spellings, short secrets -------------------------------


def test_a_value_split_across_chunks_is_masked_and_nothing_is_lost():
    stream = mask_secrets([SECRET]).stream()
    text = f"before {SECRET} middle {SECRET[:7]}"
    out = ""
    for i in range(0, len(text), 5):
        out += stream.feed(text[i : i + 5])
    out += stream.flush()

    assert out == "before *** middle " + SECRET[:7]


def test_a_value_split_at_every_possible_point_is_masked():
    mask = mask_secrets([SECRET])
    text = f"a {SECRET} b"
    for cut in range(1, len(text)):
        stream = mask.stream()
        out = stream.feed(text[:cut]) + stream.feed(text[cut:]) + stream.flush()
        assert out == "a *** b", cut


def test_the_stream_holds_back_only_what_could_start_a_secret():
    masker = mask_secrets([SECRET])
    stream = masker.stream()

    # The longest spelling (base64 of the value) minus one.
    assert masker.hold >= len(SECRET) - 1
    assert stream.feed("x" * 100) == "x" * (100 - masker.hold)
    assert stream.flush() == "x" * masker.hold


def test_command_output_that_arrives_in_pieces_is_masked_end_to_end(fx):
    out: list[str] = []
    shell = fx.server.connect()
    try:
        run_script(
            shell,
            f"printf %s '{SECRET[:9]}'; sleep 0.3; printf %s '{SECRET[9:]}'; echo",
            timeout=10,
            mask=mask_secrets([SECRET]),
            on_output=lambda stream, text: out.append(text),
        )
    finally:
        shell.close()

    assert SECRET not in "".join(out) and SECRET[:9] not in "".join(out)
    assert "***" in "".join(out)


def test_the_error_tail_is_masked_before_it_is_cut_so_a_cut_cannot_leave_half_a_secret(fx):
    padding = "y" * 1990
    spec = spec_of(secrets=["TOKEN"], create=f'printf %s "$TOKEN"; printf {padding}; exit 5')

    with pytest.raises(SandboxUpError) as caught:
        up(fx, spec, secret_values={"TOKEN": SECRET})

    assert SECRET[13:] not in str(caught.value) and "***" in str(caught.value)


def test_base64_url_encoded_and_shell_quoted_spellings_are_masked():
    value = "p@ss w/rd+tok&en=99?"  # 20 bytes, with characters each spelling changes
    mask = mask_secrets([value])
    spellings = [
        base64.b64encode(value.encode()).decode(),
        base64.b64encode(value.encode()).decode().rstrip("="),
        base64.urlsafe_b64encode(value.encode()).decode(),
        urllib.parse.quote(value, safe=""),
        urllib.parse.quote_plus(value),
        value,
    ]
    for spelling in spellings:
        assert mask(f"x {spelling} y") == "x *** y", spelling


def test_a_base64_value_printed_by_a_command_is_masked_end_to_end(fx):
    run: list[str] = []
    spec = spec_of(secrets=["TOKEN"], create='printf %s "$TOKEN" | base64; exit 4')

    with pytest.raises(SandboxUpError) as caught:
        up(fx, spec, secret_values={"TOKEN": SECRET}, on_output=lambda o: run.append(o.text))

    encoded = base64.b64encode(SECRET.encode()).decode()
    assert encoded not in str(caught.value) and encoded not in "".join(run)


def test_a_secret_shorter_than_4_characters_is_refused_at_validation():
    with pytest.raises(SecretsError, match="at least 4 characters"):
        resolve_secrets(declared(("T", "T")), env={"T": "abc"}, allow_env=["T"])


def test_up_refuses_a_short_secret_value_before_any_api_call(fx):
    with pytest.raises(SecretsError, match="at least 4 characters"):
        up(fx, spec_of(secrets=["TOKEN"]), secret_values={"TOKEN": Secret("abc")})

    assert fx.requests == []


# 5. The Idempotency-Key is derived, not random -------------------------------------------------


def test_the_key_is_the_same_for_the_same_create_and_differs_when_the_body_does(fx):
    start = 1_000_000 * 600_000  # the first millisecond of a 10-minute window

    def key(spec, public="ssh-ed25519 AAAA", space="spc_1", now=start):
        return idempotency_key_for(space, spec, public, now_ms=now)

    a = key(spec_of())

    assert a == key(spec_of())
    assert a == key(spec_of(setup="echo hi"))  # setup is not part of the create body
    assert a != key(spec_of(ttl="2h"))
    assert a != key(spec_of(name="other"))
    assert a != key(spec_of(), public="ssh-ed25519 BBBB")
    assert a != key(spec_of(), space="spc_2")
    # The window is 10 minutes: the same inside it, another one after it.
    assert a == key(spec_of(), now=start + 599_999)
    assert a != key(spec_of(), now=start + 600_000)
    assert a.endswith("-1000000")
    assert re.fullmatch(r"sandbox-[0-9a-f]{32}-\d+", a)


def test_up_sends_the_derived_key_and_an_explicit_key_still_wins(fx):
    up(fx, spec_of())
    fx.cubes.clear()
    up(fx, spec_of(), idempotency_key="my-own-key-1234567890")

    keys = [r.headers["idempotency-key"] for r in fx.method_requests("POST", "/cubes")]
    assert re.fullmatch(r"sandbox-[0-9a-f]{32}-\d+", keys[0])
    assert (
        keys[0].split("-")[1]
        == idempotency_key_for("spc_1", spec_of(), public_key_of(fx.private_key)).split("-")[1]
    )
    assert keys[1] == "my-own-key-1234567890"


def test_up_after_down_gets_a_new_cube_though_the_api_replays_the_old_one_for_the_same_key(fx):
    first = up(fx, spec_of())
    sandbox_down(fx.client, "demo", private_key=fx.private_key)

    again = up(fx, spec_of())

    posts = fx.method_requests("POST", "/cubes")
    keys = [p.headers["idempotency-key"] for p in posts]
    assert again.created is True and again.cube_id != first.cube_id
    # The second create is answered with the deleted Cube; the third asks again under a new key.
    assert len(posts) == 3 and keys[0] == keys[1] != keys[2]
    assert keys[2].startswith(keys[0] + "-")


# 6. SIGTERM and Ctrl-C after the create ---------------------------------------------------------


def test_sigterm_after_the_create_deletes_the_new_cube_and_says_so(fx):
    def terminate(event):
        if (event.phase, event.status) == ("create", "start"):
            os.kill(os.getpid(), signal.SIGTERM)
            time.sleep(1)  # the handler raises here, on the main thread

    before = signal.getsignal(signal.SIGTERM)
    with pytest.raises(KeyboardInterrupt, match="was deleted") as caught:
        up(fx, spec_of(create="echo hi"), on_event=terminate)

    assert "cube_1" in str(caught.value) and "create" in str(caught.value)
    assert len(fx.method_requests("DELETE")) == 1
    assert signal.getsignal(signal.SIGTERM) is before


def test_ctrl_c_says_which_cube_was_deleted_and_keep_on_failure_keeps_it(fx):
    def interrupt(event):
        if (event.phase, event.status) == ("create", "start"):
            raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt, match="was deleted"):
        up(fx, spec_of(create="echo hi"), on_event=interrupt)
    fx.cubes.clear()
    with pytest.raises(KeyboardInterrupt, match="was kept"):
        up(fx, spec_of(create="echo hi"), on_event=interrupt, keep_on_failure=True)

    assert len(fx.method_requests("DELETE")) == 1


def test_up_off_the_main_thread_still_runs_without_touching_signals(fx):
    outcome: list[object] = []

    def work():
        try:
            outcome.append(up(fx, spec_of()))
        except BaseException as error:  # noqa: BLE001
            outcome.append(error)

    thread = threading.Thread(target=work)
    thread.start()
    thread.join()

    assert outcome and not isinstance(outcome[0], BaseException)


# 7. Small ones ----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "name", ["__proto__", "constructor", "__class__", "__dict__", "keys", "get"]
)
def test_names_that_collide_with_object_internals_are_ordinary_names(fx, name):
    spec = spec_of(env={name: "env-value"}, secrets=[name + "_S"])

    up(fx, spec, secret_values={name + "_S": SECRET})

    assert (fx.home / ".krova/env").read_text() == f"{name}='env-value'\n"
    assert (fx.home / ".krova/secrets.env").read_text() == f"{name}_S='{SECRET}'\n"


def test_a_secret_named_like_an_env_name_that_is_a_dunder_still_collides():
    with pytest.raises(SpecError, match="also in env"):
        validate_spec(
            {"version": 1, "name": "a", "env": {"__proto__": "x"}, "secrets": ["__proto__"]}
        )


def test_a_spec_over_256_kib_is_refused_and_one_just_under_is_read():
    with pytest.raises(SpecError, match="256 KB"):
        parse_spec_text("version: 1\n# " + "x" * (256 * 1024) + "\n")

    assert parse_spec_text("version: 1\n# " + "x" * (256 * 1024 - 100) + "\n") == {"version": 1}


def test_a_spec_file_over_256_kib_is_refused(tmp_path):
    big = write(tmp_path / "x" / "krova.yaml", "version: 1\n# " + "x" * (256 * 1024) + "\n")

    with pytest.raises(SpecError, match="256 KB"):
        load_spec_file(big)


def test_a_failed_cleanup_says_deadline_only_when_the_cube_has_one(fx):
    fx.fail_delete_with = (500, "boom")
    with pytest.raises(SandboxUpError, match="its deadline passes"):
        up(fx, spec_of(create="exit 1"))
    fx.cubes.clear()
    fx._replays.clear()

    with pytest.raises(SandboxUpError) as caught:
        up(fx, spec_of(ttl=None, create="exit 1"))

    assert "could not be deleted" in str(caught.value)
    assert "deadline" not in str(caught.value)
    assert "until you delete it" in str(caught.value)


def test_nothing_in_the_failure_chain_of_a_hardening_error_holds_the_secret(fx):
    spec = spec_of(secrets=["TOKEN"], create='echo "$TOKEN" >&2; exit 2')

    with pytest.raises(SandboxUpError) as caught:
        up(fx, spec, secret_values={"TOKEN": SECRET})

    assert SECRET not in "".join(traceback.format_exception(caught.value))
