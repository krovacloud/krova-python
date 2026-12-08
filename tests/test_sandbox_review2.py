"""Fix round 2: the gaps the second review found against the Node twin (krova-node PR 116).

Ownership of a Cube (the ``sandbox-id`` label), a replayed create, interrupts during the create and
the cleanup, baked files that stay where they were loaded, the last masking spellings, and the
errors that must be a ``SpecError``.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import signal
import time
import urllib.parse
import uuid

import pytest
from sandbox_fixture import SandboxFixture, start_sandbox_fixture
from sshd_helper import tools_missing

from krova import Sandbox, sandbox_down, sandbox_status, sandbox_up
from krova.sandbox import (
    ResolvedSecret,
    SandboxDownError,
    SandboxError,
    SandboxUpError,
    SecretsError,
    SpecError,
    SpecFile,
    canonical_json,
    load_spec_file,
    mask_secrets,
    parse_spec_text,
    read_baked_file,
    resolve_secrets,
    spec_hash,
    validate_spec,
)
from krova.sandbox.secret import parse_env_file, plain, render_env_file, secret_sources
from krova.sandbox.up import idempotency_key_for, sandbox_owner_id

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


def write(path, text="x"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


# 1. Ownership: the sandbox-id label -------------------------------------------------------------


def test_the_owner_id_is_an_hmac_of_space_name_and_cube_id_keyed_with_the_ssh_key():
    key = "-----BEGIN KEY-----\nabc\n-----END KEY-----"  # no final newline: it is already normal
    expected = hmac.new(
        key.encode(), b"krova-sandbox-id\0spc_1\0demo\0cube_1", hashlib.sha256
    ).hexdigest()[:32]

    got = sandbox_owner_id("spc_1", "demo", key, "cube_1")

    assert got == expected and len(got) == 32
    assert got == sandbox_owner_id("spc_1", "demo", key.encode(), "cube_1")
    assert got != sandbox_owner_id("spc_2", "demo", key, "cube_1")
    assert got != sandbox_owner_id("spc_1", "other", key, "cube_1")
    assert got != sandbox_owner_id("spc_1", "demo", key.replace("abc", "abd"), "cube_1")
    assert got != sandbox_owner_id("spc_1", "demo", key, "cube_2")
    assert key not in got


PARITY_KEY = (
    "-----BEGIN OPENSSH PRIVATE KEY-----\nb3BlbnNzaC1rZXktdjEAAAAA\nline two\n"
    "-----END OPENSSH PRIVATE KEY-----\n"
)


def test_the_owner_id_and_the_idempotency_key_equal_what_nodes_own_code_computed():
    # Computed by Node's code (krova-node 91213e3: sandboxOwnerId, createBody, canonicalJson and
    # stableIdempotencyKey) for the same inputs, in node:22, and copied here.
    assert (
        sandbox_owner_id("spc_1", "demo", PARITY_KEY, "cube_1")
        == "2118d163662fe9810c4eab935fc19f53"
    )
    assert (
        sandbox_owner_id("spc_ü", "dëmo", "kéy ✓", "cube_é") == "83c97f42340026ac176046bda9be3184"
    )
    public = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIExample comment"
    now = 1_796_500_000_123
    plain_spec = spec_of()
    big = spec_of(
        name="big",
        image="debian-12",
        resources={"vcpu": 4, "ramGb": 8, "diskGb": 40},
        region="us-east",
        ttl="2h",
        idle={"after": "30m", "action": "delete"},
        labels={"team": "ml", "a.b": "c"},
    )
    assert (
        idempotency_key_for("spc_1", plain_spec, public, now_ms=now)
        == "sandbox-c81fa99d1f623ed7e7469f8198c3bb1f-2994166"
    )
    assert (
        idempotency_key_for("spc_1", big, public, now_ms=now)
        == "sandbox-f687f339ff8dd251618a6bb6f22eeaff-2994166"
    )


def test_up_labels_the_cube_it_makes_and_a_second_up_finds_its_own_cube(fx):
    first = up(fx, spec_of(labels={"team": "ml"}))
    second = up(fx, spec_of(labels={"team": "ml"}))

    labels = fx.cubes[first.cube_id]["labels"]
    # The run marker is gone, the id is bound to this Cube, the spec's labels are kept.
    assert labels == {
        "team": "ml",
        "sandbox": "demo",
        "sandbox-id": fx.owner_id("demo", first.cube_id),
    }
    assert second.created is False and second.cube_id == first.cube_id
    assert len(fx.method_requests("POST", "/cubes")) == 1
    create_body = json.loads(fx.method_requests("POST", "/cubes")[0].body)
    assert set(create_body["labels"]) == {"team", "sandbox", "sandbox-run"}
    run_id = create_body["labels"]["sandbox-run"]
    assert str(uuid.UUID(run_id, version=4)) == run_id
    # One PATCH, which replaces every label with the final set (no sandbox-run in it).
    patches = fx.method_requests("PATCH")
    assert len(patches) == 1
    assert json.loads(patches[0].body) == {"labels": labels}


def test_the_id_label_copied_onto_another_cube_proves_nothing(fx):
    mine = fx.add_own_cube("demo")
    # Somebody copies my labels, id included, onto their own Cube and removes mine from the list.
    theirs = fx.add_cube("their-box", labels=dict(mine["labels"]))
    mine["labels"] = {}

    with pytest.raises(SandboxUpError, match="sandbox-id"):
        up(fx, spec_of(secrets=["TOKEN"]), secret_values={"TOKEN": SECRET})

    assert fx.commands == [] and theirs["id"] == "cube_2"
    with pytest.raises(SandboxDownError, match="sandbox-id"):
        sandbox_down(fx.client, "demo", private_key=fx.private_key)
    assert not fx.method_requests("DELETE")


def test_a_hand_labeled_decoy_whose_sshd_takes_any_key_gets_no_secrets(fx):
    # The proof of the bug: the fake sshd accepts any key, so a login would have worked.
    fx.add_cube("their-box", labels={"sandbox": "demo"})

    with pytest.raises(SandboxUpError, match="sandbox-id") as caught:
        up(fx, spec_of(secrets=["TOKEN"], create="touch $HOME/x"), secret_values={"TOKEN": SECRET})

    assert caught.value.phase == "find" and caught.value.cube_id == "cube_1"
    assert caught.value.deleted is False and SECRET not in str(caught.value)
    assert fx.commands == [] and not (fx.home / ".krova").exists()
    assert not fx.method_requests("POST") and not fx.method_requests("DELETE")
    assert not [r for r in fx.requests if r.url.endswith("/ssh")]


def test_a_cube_with_the_id_made_by_another_key_is_refused_too(fx):
    other = start_sandbox_fixture(fx.home / "other")
    try:
        fx.add_cube(
            "demo", labels={"sandbox": "demo", "sandbox-id": other.owner_id("demo", "cube_1")}
        )
    finally:
        other.close()

    with pytest.raises(SandboxUpError, match="sandbox-id"):
        up(fx, spec_of())

    assert fx.commands == []


def test_down_given_the_key_leaves_a_hand_labeled_cube_alone(fx):
    fx.add_cube("their-box", labels={"sandbox": "demo"})

    for stop in (False, True):
        with pytest.raises(SandboxDownError, match="sandbox-id") as caught:
            sandbox_down(fx.client, "demo", stop=stop, private_key=fx.private_key)
        assert caught.value.cube_ids == ["cube_1"] and caught.value.reason == "not-owned"

    assert not fx.method_requests("DELETE") and not fx.method_requests("POST")


def test_down_without_a_key_raises_before_any_call_unless_label_only_is_asked_for(fx):
    fx.add_cube("their-box", labels={"sandbox": "demo"})

    for stop in (False, True):
        with pytest.raises(SandboxDownError, match="label_only") as caught:
            sandbox_down(fx.client, "demo", stop=stop)
        assert caught.value.reason == "no-key"
    assert fx.requests == []

    result = sandbox_down(fx.client, "demo", label_only=True)

    assert result.found == 1 and len(fx.method_requests("DELETE")) == 1


def test_down_with_allow_many_acts_on_the_owned_ones_and_reports_what_it_skipped(fx):
    fx.add_own_cube("demo")
    fx.add_cube("their-box", labels={"sandbox": "demo"})
    fx.add_cube(
        "demo-2",
        labels={"sandbox": "demo", "sandbox-id": fx.owner_id("demo", "cube_3")},
        terminationProtection=True,
    )

    with pytest.raises(SandboxDownError, match="allow_many") as caught:
        sandbox_down(fx.client, "demo", private_key=fx.private_key)
    assert caught.value.reason == "several" and not fx.method_requests("DELETE")

    result = sandbox_down(fx.client, "demo", allow_many=True, private_key=fx.private_key)

    assert [a.id for a in result.cubes] == ["cube_1"] and result.found == 3
    assert [(s.id, s.reason) for s in result.skipped] == [
        ("cube_2", "not-owned"),
        ("cube_3", "protected"),
    ]
    assert len(fx.method_requests("DELETE")) == 1


def test_down_with_allow_many_never_touches_a_protected_cube_with_label_only_either(fx):
    fx.add_cube("a", labels={"sandbox": "demo"}, terminationProtection=True)
    fx.add_cube("b", labels={"sandbox": "demo"})

    result = sandbox_down(fx.client, "demo", allow_many=True, label_only=True)

    assert [a.id for a in result.cubes] == ["cube_2"]
    assert [(s.id, s.reason) for s in result.skipped] == [("cube_1", "protected")]


def test_the_sandbox_object_remembers_the_key_so_its_down_checks_ownership(fx, tmp_path):
    spec_file = write(tmp_path / "proj" / "krova.yaml", "version: 1\nname: demo\n")
    sandbox = Sandbox.create(
        fx.client, spec_file, private_key=fx.private_key, poll_interval=0.005, ssh_retry=0.02
    )
    fx.cubes[sandbox.cube_id]["labels"].pop("sandbox-id")

    with pytest.raises(SandboxDownError, match="sandbox-id"):
        sandbox.down()
    assert fx.private_key not in repr(sandbox) and "BEGIN" not in repr(sandbox)
    fx.cubes[sandbox.cube_id]["labels"]["sandbox-id"] = fx.owner_id("demo", sandbox.cube_id)

    assert sandbox.down().found == 1


@pytest.mark.parametrize(
    "key", ["sandbox", "sandbox-id", "sandbox-run", "krova.owner", "krova.x.y"]
)
def test_the_label_keys_sandbox_sandbox_id_sandbox_run_and_krova_dot_are_reserved(key):
    with pytest.raises(SpecError, match="reserved") as caught:
        validate_spec({"version": 1, "name": "a", "labels": {key: "x"}})

    assert (
        caught.value.issues[0].path == f"/labels/{key}" or "labels" in caught.value.issues[0].path
    )


def test_the_label_sandbox_id_is_reserved_and_30_labels_are_the_most():
    with pytest.raises(SpecError, match="sandbox-id"):
        validate_spec({"version": 1, "name": "a", "labels": {"sandbox-id": "x"}})
    thirty = {f"k{i}": "v" for i in range(30)}

    assert validate_spec({"version": 1, "name": "a", "labels": thirty}).spec.labels == thirty
    with pytest.raises(SpecError):
        validate_spec({"version": 1, "name": "a", "labels": {**thirty, "k30": "v"}})


# 2. A replayed create ---------------------------------------------------------------------------


class HidesCubes:
    """An API whose list lags: its first ``hide`` list calls show no Cube, though the create
    answers with one."""

    def __init__(self, fx, hide: int = 1_000_000) -> None:
        self.fx = fx
        self.hide = hide

    def __getattr__(self, name):
        return getattr(self.fx.client, name)

    @property
    def cubes(self):
        real = self.fx.client.cubes
        outer = self

        class Lagging:
            def list(self, **kwargs):
                if outer.hide > 0:
                    outer.hide -= 1
                    return []
                return real.list(**kwargs)

            def __getattr__(self, name):
                return getattr(real, name)

        return Lagging()


def bind_after(fx, gets: int, name: str = "demo"):
    """An ``on_get`` hook that gives a Cube the id label after ``gets`` reads, as the other run's
    own label update would."""
    count = {"n": 0}

    def hook(cube):
        count["n"] += 1
        if count["n"] >= gets:
            cube["labels"] = {"sandbox": name, "sandbox-id": fx.owner_id(name, cube["id"])}

    fx.on_get = hook
    return count


def test_a_cube_another_run_has_made_but_not_yet_bound_is_waited_for_then_used(fx):
    fx.add_cube("demo", labels={"sandbox": "demo", "sandbox-run": "another-run"})
    count = bind_after(fx, 3)

    result = up(fx, spec_of(create="touch $HOME/x"), ownership_wait=5.0)

    assert result.created is False and result.cube_id == "cube_1"
    assert count["n"] >= 3 and not fx.method_requests("POST", "/cubes")
    assert (fx.home / "x").exists() and not fx.method_requests("DELETE")


def test_a_cube_another_run_made_and_never_bound_is_refused_and_nothing_is_sent(fx):
    fx.add_cube("demo", labels={"sandbox": "demo", "sandbox-run": "another-run"})

    with pytest.raises(SandboxUpError, match="sandbox-id") as caught:
        up(fx, spec_of(secrets=["TOKEN"]), secret_values={"TOKEN": SECRET}, ownership_wait=0.1)

    assert caught.value.deleted is False and caught.value.phase == "find"
    assert fx.commands == [] and not fx.method_requests("DELETE")
    assert not fx.method_requests("POST", "/cubes")


def test_up_deletes_the_cube_it_made_when_it_cannot_bind_it_to_its_owner(fx):
    fx.fail_patch_with = (400, "labels refused")

    with pytest.raises(SandboxUpError) as caught:
        up(fx, spec_of(secrets=["TOKEN"]), secret_values={"TOKEN": SECRET})

    assert caught.value.deleted is True and caught.value.cube_id == "cube_1"
    assert len(fx.method_requests("DELETE")) == 1 and fx.commands == []


def test_a_run_whose_create_is_answered_with_another_runs_cube_never_deletes_it(fx):
    other = fx.add_cube("demo", labels={"sandbox": "demo", "sandbox-run": "another-run"})
    fx.replay_next = other["id"]  # the create is answered with the other run's Cube
    bind_after(fx, 2)

    with pytest.raises(SandboxUpError) as caught:
        sandbox_up(
            HidesCubes(fx, hide=1),
            spec_of(create="exit 1"),
            private_key=fx.private_key,
            poll_interval=0.005,
            ssh_retry=0.02,
            ownership_wait=5.0,
        )

    assert caught.value.deleted is False and caught.value.cube_id == other["id"]
    assert not fx.method_requests("DELETE")


def test_a_run_whose_create_is_answered_with_a_cube_that_is_never_bound_leaves_it_alone(fx):
    other = fx.add_cube("demo", labels={"sandbox": "demo", "sandbox-run": "another-run"})
    fx.replay_next = other["id"]

    with pytest.raises(SandboxUpError, match="sandbox-id") as caught:
        sandbox_up(
            HidesCubes(fx, hide=1),
            spec_of(),
            private_key=fx.private_key,
            poll_interval=0.005,
            ownership_wait=0.1,
        )

    assert caught.value.deleted is False and fx.commands == []
    assert not fx.method_requests("DELETE")


def test_a_422_for_a_reused_key_finds_the_sandbox_the_other_run_made(fx):
    # The real API ties a key to its first body, and the body holds a run label of its own: a
    # second run under the same derived key is answered 422. It then looks for the sandbox.
    fx.fingerprint_keys = True
    first = up(fx, spec_of())

    again = sandbox_up(
        HidesCubes(fx, hide=1),
        spec_of(),
        private_key=fx.private_key,
        poll_interval=0.005,
        ssh_retry=0.02,
    )

    posts = fx.method_requests("POST", "/cubes")
    assert again.created is False and again.cube_id == first.cube_id and len(posts) == 2
    assert posts[0].headers["idempotency-key"] == posts[1].headers["idempotency-key"]


def test_a_422_for_a_reused_key_with_no_such_sandbox_asks_again_under_a_new_key(fx):
    fx.fingerprint_keys = True
    first = up(fx, spec_of())
    sandbox_down(fx.client, "demo", private_key=fx.private_key)

    again = up(fx, spec_of())

    posts = fx.method_requests("POST", "/cubes")
    assert again.created is True and again.cube_id != first.cube_id and len(posts) == 3
    assert posts[2].headers["idempotency-key"].startswith(posts[0].headers["idempotency-key"] + "-")


def test_a_replay_of_a_deleted_cube_is_retried_once_when_the_key_was_derived(fx):
    fx.fingerprint_keys = False  # an API that replays the answer (see test_sandbox_round3 for 422)
    first = up(fx, spec_of())
    sandbox_down(fx.client, "demo", private_key=fx.private_key)
    fx.replay_next = first.cube_id  # the API answers with the first request's snapshot

    again = up(fx, spec_of())

    posts = fx.method_requests("POST", "/cubes")
    assert again.created is True and again.cube_id != first.cube_id and len(posts) == 3
    assert posts[2].headers["idempotency-key"].startswith(posts[1].headers["idempotency-key"])
    assert posts[2].headers["idempotency-key"] != posts[1].headers["idempotency-key"]


def test_a_replay_of_this_runs_own_request_is_its_cube_and_is_deleted_on_failure(fx):
    fx.mark_first_answer_replayed = True  # the answer to a retry after a lost answer

    with pytest.raises(SandboxUpError) as caught:
        up(fx, spec_of(create="exit 1"))

    assert caught.value.deleted is True and len(fx.method_requests("DELETE")) == 1
    assert len(fx.method_requests("POST", "/cubes")) == 1


def test_a_replay_of_a_cube_that_is_gone_for_good_is_retried_too(fx):
    fx.fingerprint_keys = False
    first = up(fx, spec_of())
    fx.cubes.pop(first.cube_id)
    fx.replay_next = first.cube_id

    again = up(fx, spec_of())

    assert again.created is True and again.cube_id != first.cube_id
    assert len(fx.method_requests("POST", "/cubes")) == 3


def test_a_replay_under_a_key_the_caller_gave_is_never_retried_and_never_adopted(fx):
    fx.fingerprint_keys = False
    up(fx, spec_of(), idempotency_key="my-own-key-1234567890")
    sandbox_down(fx.client, "demo", private_key=fx.private_key)

    with pytest.raises(SandboxError, match="Idempotency-Key"):
        up(fx, spec_of(), idempotency_key="my-own-key-1234567890")

    assert len(fx.method_requests("POST", "/cubes")) == 2
    assert len(fx.method_requests("DELETE")) == 1  # only the down; the replayed Cube is not ours


def test_the_cube_a_create_returns_is_checked_for_its_label_and_protection_again(fx):
    fx.create_patch = {"terminationProtection": True}

    with pytest.raises(SandboxUpError, match="termination protection"):
        up(fx, spec_of(secrets=["TOKEN"]), secret_values={"TOKEN": SECRET})

    assert fx.commands == []
    assert not [r for r in fx.requests if r.url.endswith("/ssh")]


def test_a_create_that_returns_a_cube_without_the_label_is_refused_before_any_login(fx):
    fx.create_patch = {"labels": {"sandbox": "somebody-else"}}

    with pytest.raises(SandboxUpError, match="label sandbox=demo"):
        up(fx, spec_of(secrets=["TOKEN"]), secret_values={"TOKEN": SECRET})

    assert fx.commands == []


# 3. Interrupts ----------------------------------------------------------------------------------


def test_sigterm_during_the_create_call_is_caught_and_says_a_cube_may_exist(fx):
    def terminate(cube):
        os.kill(os.getpid(), signal.SIGTERM)
        time.sleep(1)  # the handler raises here, on the main thread, inside the API call

    fx.on_create = terminate
    before = signal.getsignal(signal.SIGTERM)

    with pytest.raises(KeyboardInterrupt, match="may exist") as caught:
        up(fx, spec_of())

    assert "sandbox_down" in str(caught.value)
    assert signal.getsignal(signal.SIGTERM) is before


def test_an_interrupt_in_the_create_cube_event_deletes_the_cube_that_was_just_made(fx):
    def interrupt(event):
        if (event.phase, event.status) == ("create-cube", "done"):
            raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt, match="was deleted") as caught:
        up(fx, spec_of(), on_event=interrupt)

    assert "cube_1" in str(caught.value) and len(fx.method_requests("DELETE")) == 1


def test_the_sigterm_handler_stays_until_the_cleanup_has_finished(fx):
    seen: list[bool] = []
    before = signal.getsignal(signal.SIGTERM)

    def interrupt(event):
        if (event.phase, event.status) == ("create", "start"):
            raise KeyboardInterrupt

    fx.on_delete = lambda: seen.append(signal.getsignal(signal.SIGTERM) is not before)

    with pytest.raises(KeyboardInterrupt, match="was deleted"):
        up(fx, spec_of(create="echo hi"), on_event=interrupt)

    assert seen == [True]
    assert signal.getsignal(signal.SIGTERM) is before


def test_a_second_ctrl_c_during_the_delete_still_says_what_may_be_left(fx):
    def interrupt(event):
        if (event.phase, event.status) == ("create", "start"):
            raise KeyboardInterrupt

    def second_ctrl_c():
        raise KeyboardInterrupt

    fx.on_delete = second_ctrl_c

    with pytest.raises(KeyboardInterrupt, match="cube_1") as caught:
        up(fx, spec_of(create="echo hi"), on_event=interrupt)

    assert "delete" in str(caught.value) and "may still exist" in str(caught.value)


# 4. Baked files ---------------------------------------------------------------------------------


def test_a_baked_file_is_stored_as_its_real_path(tmp_path):
    real_dir = tmp_path / "proj" / "real"
    write(real_dir / "a.txt")
    (tmp_path / "proj" / "alias").symlink_to(real_dir)
    spec_file = write(
        tmp_path / "proj" / "krova.yaml",
        "version: 1\nname: a\nfiles: [{path: /a, from: alias/a.txt}]\n",
    )

    loaded = load_spec_file(spec_file).spec

    assert loaded.files[0].from_ == os.path.realpath(real_dir / "a.txt")
    assert read_baked_file(loaded.files[0]) == b"x"


def test_a_file_swapped_for_a_link_out_of_the_folder_after_the_load_is_refused_at_read(tmp_path):
    secret = write(tmp_path / "elsewhere" / "id_ed25519", "PRIVATE")
    target = write(tmp_path / "proj" / "a.txt", "fine")
    spec_file = write(
        tmp_path / "proj" / "krova.yaml",
        "version: 1\nname: a\nfiles: [{path: /a, from: a.txt, phase: setup}]\n",
    )
    loaded = load_spec_file(spec_file).spec
    assert read_baked_file(loaded.files[0]) == b"fine"
    target.unlink()
    target.symlink_to(secret)

    with pytest.raises(SpecError, match="link"):
        read_baked_file(loaded.files[0])
    with pytest.raises(SpecError):
        spec_hash(loaded, read_baked_file)


def test_up_stops_before_any_api_call_when_a_baked_file_was_swapped(fx, tmp_path):
    secret = write(tmp_path / "elsewhere" / "id_ed25519", "PRIVATE")
    target = write(tmp_path / "proj" / "a.txt", "fine")
    spec_file = write(
        tmp_path / "proj" / "krova.yaml",
        "version: 1\nname: demo\nfiles: [{path: /a, from: a.txt, phase: setup}]\n",
    )
    loaded = load_spec_file(spec_file).spec
    target.unlink()
    target.symlink_to(secret)

    with pytest.raises(SpecError):
        up(fx, loaded)

    assert fx.requests == [] and fx.commands == []


def test_an_absolute_from_outside_the_folder_is_refused_also_in_a_base_file(tmp_path):
    outside = write(tmp_path / "elsewhere" / "x.txt")
    write(
        tmp_path / "base" / "b.yaml",
        f"version: 1\nname: a\nfiles: [{{path: /a, from: '{outside}'}}]\n",
    )
    child = write(tmp_path / "app" / "krova.yaml", "extends: ../base/b.yaml\n")

    with pytest.raises(SpecError, match="outside the folder of the spec") as caught:
        load_spec_file(child)

    assert caught.value.issues[0].path == "/files/0/from"


def test_a_nul_byte_in_from_is_a_spec_error_everywhere(tmp_path):
    spec_file = write(
        tmp_path / "proj" / "krova.yaml",
        'version: 1\nname: a\nfiles: [{path: /a, from: "a\\0b"}]\n',
    )
    with pytest.raises(SpecError, match="NUL"):
        load_spec_file(spec_file)
    with pytest.raises(SpecError, match="NUL"):
        validate_spec({"version": 1, "name": "a", "files": [{"path": "/a", "from": "/a\0b"}]})
    with pytest.raises(SpecError, match="NUL"):
        read_baked_file(SpecFile(path="/a", mode="0644", phase="setup", from_="/a\0b"))


# 5. Masking -------------------------------------------------------------------------------------


def test_the_lowercase_percent_encoded_spelling_is_masked():
    value = "p@ss w/rd+tok&en=99?"
    mask = mask_secrets([value])
    spellings = [
        urllib.parse.quote(value, safe="").lower(),
        urllib.parse.quote_plus(value).lower(),
    ]

    assert spellings[0] != urllib.parse.quote(value, safe="")
    for spelling in spellings:
        assert mask(f"x {spelling} y") == "x *** y", spelling


def test_parse_env_file_reads_back_what_render_env_file_wrote():
    text = bytes(render_env_file({"A": "it's", "B": "one two", "C": "x\ny"}))

    assert parse_env_file(text.decode()) == ["it's", "one two", "x\ny"]
    assert parse_env_file("") == [] and parse_env_file("not an assignment\n") == []


def test_status_never_shows_the_output_of_a_failed_ready_command(fx):
    up(fx, spec_of(secrets=["TOKEN"]), secret_values={"TOKEN": SECRET})
    spec = spec_of(secrets=["TOKEN"], ready={"run": 'echo "token=$TOKEN" >&2; exit 1'})

    # No secret_values: the status call does not know the value, only the Cube does.
    result = sandbox_status(
        fx.client, "demo", private_key=fx.private_key, spec=spec, run_ready=True
    )

    notes = " ".join(result.notes)
    assert result.checks == "done" and result.ready is False
    assert SECRET not in notes and "token=" not in notes
    assert "did not pass" in notes and "not shown" in notes


def test_status_runs_a_ready_command_or_url_only_when_asked_to(fx):
    up(fx, spec_of(secrets=["TOKEN"]), secret_values={"TOKEN": SECRET})
    marker = fx.home / "ran"
    spec = spec_of(secrets=["TOKEN"], ready={"run": f"touch {marker}"})

    quiet = sandbox_status(fx.client, "demo", private_key=fx.private_key, spec=spec)

    assert quiet.checks == "done" and quiet.ready is None and not marker.exists()
    assert "run_ready=True" in " ".join(quiet.notes)
    loud = sandbox_status(fx.client, "demo", private_key=fx.private_key, spec=spec, run_ready=True)
    assert loud.ready is True and marker.exists()


# 6. Errors that must be a SpecError -------------------------------------------------------------


def test_a_huge_yaml_integer_is_a_spec_error_not_a_value_error():
    with pytest.raises(SpecError) as caught:
        parse_spec_text("version: 1\nname: a\nttl: " + "9" * 5000 + "\n")

    assert isinstance(caught.value, SpecError) and "integer" in str(caught.value)


def test_a_lone_surrogate_hashes_as_node_does_not_as_an_encode_error():
    assert canonical_json("a\ud800b") == '"a\\ud800b"'
    assert canonical_json({"k\udfff": 1}) == '{"k\\udfff":1}'
    assert canonical_json("a\U0001f600b") == '"a\U0001f600b"'
    lone = validate_spec({"version": 1, "name": "a", "setup": "echo a\ud800b"}).spec
    again = validate_spec({"version": 1, "name": "a", "setup": "echo a\ud800b"}).spec

    assert spec_hash(lone) == spec_hash(again)


def test_a_lone_surrogate_in_baked_content_is_sent_as_the_replacement_character():
    # Node's Buffer.from(text, "utf8") turns it into U+FFFD, and the hash must be the same.
    lone = validate_spec(
        {
            "version": 1,
            "name": "a",
            "files": [{"path": "/a", "content": "a\ud800", "phase": "setup"}],
        }
    ).spec
    fixed = validate_spec(
        {"version": 1, "name": "a", "files": [{"path": "/a", "content": "a�", "phase": "setup"}]}
    ).spec

    assert spec_hash(lone) == spec_hash(fixed)
    assert bytes(render_env_file({"A": "x\ud800"})) == "A='x�'\n".encode()


def declared(*items):
    return [ResolvedSecret(name=n, from_=f, required=True) for n, f in items]


def test_allow_env_given_as_one_string_is_one_name_not_a_substring_match():
    with pytest.raises(SecretsError, match="allow_env"):
        resolve_secrets(declared(("T", "TOKEN")), env={"TOKEN": SECRET}, allow_env="MY_TOKEN")

    got = resolve_secrets(declared(("T", "TOKEN")), env={"TOKEN": SECRET}, allow_env="TOKEN")
    assert got.values["T"].reveal() == SECRET


def test_allow_files_given_as_one_string_is_one_path_not_its_characters(tmp_path):
    inside = write(tmp_path / "a" / "tok", SECRET)

    with pytest.raises(SecretsError, match="allow_files"):
        resolve_secrets(declared(("T", f"file:{inside}")), allow_files=str(tmp_path / "other"))
    got = resolve_secrets(declared(("T", f"file:{inside}")), allow_files=str(tmp_path / "a"))
    assert got.values["T"].reveal() == SECRET


def test_a_nul_byte_in_a_secret_file_path_is_a_secrets_error(tmp_path):
    with pytest.raises(SecretsError, match="NUL"):
        resolve_secrets(declared(("T", "file:/a\0b")), spec_dir=tmp_path)


def test_a_secret_with_a_lone_surrogate_is_sized_and_written_without_an_encode_error():
    got = resolve_secrets(declared(("T", "T")), env={"T": "abcd\ud800"}, allow_env=["T"])

    assert bytes(render_env_file(got.values)) == "T='abcd�'\n".encode()


# 7. Round 3: parity with Node's last fixes -------------------------------------------------------


def test_a_link_that_points_to_nothing_is_refused_at_load(tmp_path):
    folder = tmp_path / "proj"
    folder.mkdir()
    (folder / "link.txt").symlink_to(tmp_path / "not-there.txt")
    spec_file = write(
        folder / "krova.yaml", "version: 1\nname: a\nfiles: [{path: /a, from: link.txt}]\n"
    )

    with pytest.raises(SpecError, match="points to nothing") as caught:
        load_spec_file(spec_file)

    assert caught.value.issues[0].path == "/files/0/from"


def test_control_characters_in_the_names_of_secret_sources_become_question_marks():
    sources = secret_sources(
        declared(
            ("A", "file:/tmp/x\x1b[2Jy\nz"),
            ("B", "ENV\x1b[31mRED"),
            ("C", "file:/tmp/a b\x85c\x7fd"),
        )
    )

    assert sources == [
        "A (file /tmp/x?[2Jy?z)",
        "B (environment variable ENV?[31mRED)",
        "C (file /tmp/a b?c?d)",
    ]
    assert plain("ok text") == "ok text" and plain("\x1b\x07") == "??"


def test_sighup_is_an_interrupt_like_sigterm_and_the_cube_is_deleted(fx):
    def hang_up(event):
        if (event.phase, event.status) == ("create", "start"):
            os.kill(os.getpid(), signal.SIGHUP)
            time.sleep(1)  # the handler raises here, on the main thread

    before = signal.getsignal(signal.SIGHUP)
    with pytest.raises(KeyboardInterrupt, match="was deleted"):
        up(fx, spec_of(create="echo hi"), on_event=hang_up)

    assert len(fx.method_requests("DELETE")) == 1
    assert signal.getsignal(signal.SIGHUP) is before
