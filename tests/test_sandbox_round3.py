"""Fix round 3: the changes of Node PR 116 round 3 (krova-node 91213e3) and its review findings
(b061578), ported and tested.

A 422 ``idempotency_key_reused`` answered to a derived key, ``status`` logging in only to a Cube
this key made, a failed read-back after the create, the leftover of an ``up`` that never bound its
Cube, the bind that keeps other tools' labels, the key normalization before the HMAC, and the
names shown for approval.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta

import pytest
from sandbox_fixture import SandboxFixture, start_sandbox_fixture
from sshd_helper import tools_missing
from test_sandbox_review2 import HidesCubes, bind_after

from krova import KrovaError, sandbox_down, sandbox_status, sandbox_up
from krova.sandbox import SandboxDownError, SandboxUpError, SpecError, validate_spec
from krova.sandbox.find import owner_key_bytes, sandbox_owner_id
from krova.sandbox.secret import plain

pytestmark = pytest.mark.skipif(
    bool(tools_missing()), reason=f"needs {', '.join(tools_missing())} on this machine"
)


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


def up(fx, spec, client=None, **options):
    defaults = {"private_key": fx.private_key, "poll_interval": 0.005, "ssh_retry": 0.02}
    return sandbox_up(client or fx.client, spec, **{**defaults, **options})


def posts(fx):
    return fx.method_requests("POST", "/cubes")


# 1. A 422 idempotency_key_reused ---------------------------------------------------------------


def test_the_second_run_of_a_window_gets_a_422_and_adopts_the_cube_the_first_made(fx):
    first = up(fx, spec_of())

    again = up(fx, spec_of(), client=HidesCubes(fx, hide=1))

    assert again.created is False and again.cube_id == first.cube_id
    assert len(posts(fx)) == 2 and len(fx.cubes) == 1
    keys = [p.headers["idempotency-key"] for p in posts(fx)]
    assert keys[0] == keys[1]  # the same derived key, and a different body (its own run label)


@pytest.mark.parametrize(
    ("status_message", "body"),
    [
        # The code alone, with a message that never says "idempotency".
        ("Unprocessable", {"error": "Unprocessable", "code": "idempotency_key_reused"}),
        # The word alone, with no code.
        ("The Idempotency-Key was used before", {"error": "The Idempotency-Key was used before"}),
    ],
)
def test_the_422_is_recognized_by_its_code_or_by_the_word_idempotency(fx, status_message, body):
    first = up(fx, spec_of())
    fx.fail_create_with = (422, status_message)
    fx.fail_create_body = body

    again = up(fx, spec_of(), client=HidesCubes(fx, hide=1))

    assert again.cube_id == first.cube_id and again.created is False


def test_a_422_that_is_about_something_else_is_raised(fx):
    up(fx, spec_of())
    fx.fail_create_with = (422, "The name is not valid")

    with pytest.raises(KrovaError) as caught:
        up(fx, spec_of(), client=HidesCubes(fx, hide=1))

    assert caught.value.status == 422 and len(posts(fx)) == 2


def test_a_422_for_a_key_the_caller_gave_is_raised_and_never_replaced(fx):
    up(fx, spec_of(), idempotency_key="my-own-key-1234567890")

    with pytest.raises(KrovaError) as caught:
        up(
            fx,
            spec_of(),
            client=HidesCubes(fx, hide=1),
            idempotency_key="my-own-key-1234567890",
        )

    assert caught.value.status == 422 and caught.value.body["code"] == "idempotency_key_reused"
    assert len(posts(fx)) == 2 and len(fx.cubes) == 1
    assert len(fx.method_requests("GET", "/cubes")) == 1  # no list after the 422 (the first find)


def test_a_422_with_no_live_cube_asks_once_more_under_a_new_key(fx):
    first = up(fx, spec_of())
    sandbox_down(fx.client, "demo", private_key=fx.private_key)

    again = up(fx, spec_of())

    keys = [p.headers["idempotency-key"] for p in posts(fx)]
    assert again.created is True and again.cube_id != first.cube_id and len(keys) == 3
    assert keys[1] == keys[0] and keys[2].startswith(keys[0] + "-") and keys[2] != keys[0]


def test_a_422_with_more_than_one_live_cube_is_refused_and_nothing_is_made(fx):
    up(fx, spec_of())
    fx.add_own_cube("demo-2", sandbox="demo")

    with pytest.raises(SpecError, match="2 Cubes carry the label"):
        up(fx, spec_of(), client=HidesCubes(fx, hide=1))

    assert len(posts(fx)) == 2 and not fx.method_requests("DELETE")


def test_a_422_with_a_cube_that_is_still_being_bound_waits_for_it_then_adopts_it(fx):
    first = up(fx, spec_of())
    # The first run's Cube is as it is between its create and its bind: a run label, no id.
    fx.cubes[first.cube_id]["labels"] = {"sandbox": "demo", "sandbox-run": "another-run"}
    count = bind_after(fx, 3)

    again = up(fx, spec_of(), client=HidesCubes(fx, hide=1), ownership_wait=5.0)

    assert again.created is False and again.cube_id == first.cube_id
    assert count["n"] >= 3 and not fx.method_requests("DELETE")


def test_a_422_with_a_cube_that_is_never_bound_is_refused_and_nothing_is_sent(fx):
    first = up(fx, spec_of(secrets=["TOKEN"]), secret_values={"TOKEN": "tok-value-1234"})
    fx.cubes[first.cube_id]["labels"] = {"sandbox": "demo", "sandbox-run": "another-run"}
    commands_before = len(fx.commands)

    with pytest.raises(SandboxUpError, match="sandbox-id") as caught:
        up(
            fx,
            spec_of(secrets=["TOKEN"]),
            client=HidesCubes(fx, hide=1),
            secret_values={"TOKEN": "tok-value-1234"},
            ownership_wait=0.1,
        )

    assert caught.value.deleted is False and len(fx.commands) == commands_before
    assert not fx.method_requests("DELETE")


def test_a_409_while_the_first_request_is_processed_is_raised(fx):
    fx.in_flight_keys.add("*")

    with pytest.raises(KrovaError) as caught:
        up(fx, spec_of())

    assert caught.value.status == 409
    assert len(posts(fx)) == 1 and not fx.method_requests("DELETE")


# 2. status logs in only to a Cube this key made -------------------------------------------------


def ssh_gets(fx):
    return [r.url.split("?")[0].rsplit("/", 2)[-2] for r in fx.requests if r.url.endswith("/ssh")]


def test_status_logs_in_to_the_cube_this_key_made_and_not_to_the_first_one_listed(fx):
    fx.add_cube("decoy", labels={"sandbox": "demo"})  # cube_1: listed first, not ours
    fx.add_own_cube("demo")  # cube_2

    status = sandbox_status(fx.client, "demo", private_key=fx.private_key, spec=spec_of(ports=[1]))

    assert status.checks == "done" and ssh_gets(fx) == ["cube_2"]
    assert "only at one that this SSH key made" in " ".join(status.notes)


def test_status_logs_in_to_nothing_when_no_cube_proves_to_be_this_keys(fx):
    fx.add_cube("decoy", labels={"sandbox": "demo"})

    status = sandbox_status(
        fx.client, "demo", private_key=fx.private_key, spec=spec_of(ready="touch x")
    )

    assert status.found is True and status.checks == "skipped" and status.ready is None
    assert ssh_gets(fx) == [] and fx.commands == []
    assert "nothing was logged in to" in " ".join(status.notes)


# 3. A failed read-back, and the leftover of an up that never bound its Cube ---------------------


def test_a_failed_read_back_after_the_create_deletes_the_cube_this_run_made(fx):
    fx.fail_get_with = (403, "not allowed")

    with pytest.raises(SandboxUpError, match="could not be read back") as caught:
        up(fx, spec_of(secrets=["TOKEN"]), secret_values={"TOKEN": "tok-value-1234"})

    assert caught.value.phase == "create-cube" and caught.value.deleted is True
    assert caught.value.cube_id == "cube_1" and len(fx.method_requests("DELETE")) == 1
    assert fx.commands == [] and not fx.method_requests("PATCH")


def test_a_failed_read_back_and_a_failed_delete_say_the_cube_is_kept_and_how_it_goes(fx):
    fx.fail_get_with = (403, "not allowed")
    fx.fail_delete_with = (403, "no")

    with pytest.raises(SandboxUpError, match="15 minutes") as caught:
        up(fx, spec_of())

    assert caught.value.deleted is False and caught.value.cube_id == "cube_1"


def minutes_ago(minutes: float) -> str:
    return (datetime.now(UTC) - timedelta(minutes=minutes)).isoformat().replace("+00:00", "Z")


def test_down_with_the_key_also_removes_an_unbound_leftover_older_than_15_minutes(fx):
    old = fx.add_cube(
        "demo", labels={"sandbox": "demo", "sandbox-run": "dead-run"}, createdAt=minutes_ago(16)
    )

    result = sandbox_down(fx.client, "demo", private_key=fx.private_key)

    assert [(a.id, a.action) for a in result.cubes] == [(old["id"], "delete")]
    assert len(fx.method_requests("DELETE")) == 1


def test_down_leaves_an_unbound_cube_younger_than_15_minutes_alone(fx):
    fx.add_cube(
        "demo", labels={"sandbox": "demo", "sandbox-run": "live-run"}, createdAt=minutes_ago(5)
    )

    with pytest.raises(Exception, match="sandbox-id") as caught:
        sandbox_down(fx.client, "demo", private_key=fx.private_key)

    assert getattr(caught.value, "reason", None) == "not-owned"
    assert not fx.method_requests("DELETE")


def test_down_leaves_an_old_cube_with_no_run_label_and_no_id_alone(fx):
    fx.add_cube("demo", labels={"sandbox": "demo"}, createdAt=minutes_ago(120))

    with pytest.raises(Exception, match="sandbox-id"):
        sandbox_down(fx.client, "demo", private_key=fx.private_key)

    assert not fx.method_requests("DELETE")


def test_down_leaves_an_old_run_labeled_cube_alone_when_its_id_is_another_keys(fx):
    cube = fx.add_cube(
        "demo", labels={"sandbox": "demo", "sandbox-run": "x"}, createdAt=minutes_ago(60)
    )
    cube["labels"]["sandbox-id"] = sandbox_owner_id(
        fx.client.space_id, "demo", "other key", cube["id"]
    )

    with pytest.raises(Exception, match="sandbox-id"):
        sandbox_down(fx.client, "demo", private_key=fx.private_key)

    assert not fx.method_requests("DELETE")


def test_down_never_deletes_a_protected_leftover(fx):
    fx.add_cube(
        "demo",
        labels={"sandbox": "demo", "sandbox-run": "dead-run"},
        createdAt=minutes_ago(60),
        terminationProtection=True,
    )

    with pytest.raises(Exception, match="termination protection"):
        sandbox_down(fx.client, "demo", private_key=fx.private_key)

    assert not fx.method_requests("DELETE")


def test_the_refusal_of_up_for_an_unbound_cube_says_down_removes_it_after_15_minutes(fx):
    fx.add_cube("demo", labels={"sandbox": "demo", "sandbox-run": "dead-run"})

    with pytest.raises(SandboxUpError, match="15 minutes old"):
        up(fx, spec_of(), ownership_wait=0.05)


# 4. The bind keeps the labels other tools added -------------------------------------------------


def test_the_bind_reads_the_labels_first_and_keeps_those_another_tool_added(fx):
    def another_tool(cube):
        cube["labels"] = {**cube["labels"], "cost-center": "ml-42"}

    fx.on_create = another_tool

    result = up(fx, spec_of(labels={"team": "ml"}))

    labels = fx.cubes[result.cube_id]["labels"]
    assert labels == {
        "team": "ml",
        "cost-center": "ml-42",
        "sandbox": "demo",
        "sandbox-id": fx.owner_id("demo", result.cube_id),
    }
    relevant = [r for r in fx.requests if r.method in ("GET", "PATCH") and "/cubes/cube_1" in r.url]
    kinds = [(r.method, r.url.endswith("/cubes/cube_1")) for r in relevant]
    assert kinds[0] == ("GET", True)  # the read-back
    assert ("PATCH", True) in kinds
    patch_at = kinds.index(("PATCH", True))
    assert ("GET", True) in kinds[1:patch_at]  # the labels are read again just before the write
    sent = json.loads(relevant[patch_at].body)
    assert "sandbox-run" not in sent["labels"] and sent["labels"] == labels


# 5. The key is normalized before the HMAC -------------------------------------------------------

PEM = "-----BEGIN OPENSSH PRIVATE KEY-----\nAAAA\nBBBB\n-----END OPENSSH PRIVATE KEY-----"


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        (PEM + "\n", PEM),
        (PEM.replace("\n", "\r\n") + "\r\n", PEM),
        (PEM.replace("\n", "\r") + "\r", PEM),
        ("\n\n  \t" + PEM + "\n\n\n", PEM),
        (PEM.replace("\n", " \t\x0c\x0b\n"), PEM),
        (
            "\n  \t-----BEGIN KEY-----\nx\n-----END KEY-----",
            "-----BEGIN KEY-----\nx\n-----END KEY-----",
        ),
        # Interior blank lines and leading space on later lines stay.
        (
            "-----BEGIN KEY-----\n\n  x\n-----END KEY-----\n",
            "-----BEGIN KEY-----\n\n  x\n-----END KEY-----",
        ),
    ],
)
def test_a_pem_key_is_normalized_before_the_hmac(given, expected):
    assert owner_key_bytes(given) == expected.encode()
    assert owner_key_bytes(given.encode()) == expected.encode()
    assert sandbox_owner_id("s", "n", given, "c") == sandbox_owner_id("s", "n", expected, "c")


@pytest.mark.parametrize(
    "given",
    [
        "some other key\n",
        "  plain text  \r\n",
        "x -----BEGIN KEY-----\n",
        "-----BEGIN",  # no space after BEGIN
        b"\xff\xfe raw bytes \r\n",
    ],
)
def test_anything_that_is_not_pem_is_used_as_its_bytes(given):
    expected = given if isinstance(given, bytes) else given.encode()
    assert owner_key_bytes(given) == expected


def test_a_key_that_differs_inside_a_line_gets_another_id():
    changed = PEM.replace("AAAA", "AAAB")

    assert sandbox_owner_id("s", "n", PEM, "c") != sandbox_owner_id("s", "n", changed, "c")


# 6. Names shown for approval lose format characters too ----------------------------------------


def test_bidi_and_zero_width_characters_become_question_marks_like_controls():
    # U+202E right-to-left override, U+200B zero-width space, U+2066 isolate, U+00AD soft hyphen,
    # U+FEFF: all category Cf.
    marks = [0x202E, 0x200B, 0x2066, 0x00AD, 0xFEFF]
    sample = (
        "".join(f"{letter}{chr(mark)}" for letter, mark in zip("abcde", marks, strict=True)) + "f"
    )
    assert plain(sample) == "a?b?c?d?e?f"
    assert plain("tab\there\x1b") == "tab?here?"
    assert plain("ordinary ünïcode 日本 text") == "ordinary ünïcode 日本 text"


# 7. The round 3 review findings (Node b061578) --------------------------------------------------


def test_down_stop_refuses_a_cube_that_deletes_itself_when_stopped(fx):
    fx.add_own_cube("demo", deleteWhenStopped=True)

    with pytest.raises(SandboxDownError, match="delete_when_stopped") as caught:
        sandbox_down(fx.client, "demo", stop=True, private_key=fx.private_key)

    assert caught.value.reason == "delete-when-stopped"
    assert not fx.method_requests("POST") and not fx.method_requests("DELETE")


def test_down_stop_reports_a_stopped_cube_as_already_stopped(fx):
    fx.add_own_cube("demo", state="stopped")

    result = sandbox_down(fx.client, "demo", stop=True, private_key=fx.private_key)

    assert [(a.id, a.action) for a in result.cubes] == [("cube_1", "already-stopped")]
    assert not fx.method_requests("POST") and not fx.method_requests("DELETE")


def test_down_stop_powers_a_running_cube_off(fx):
    fx.add_own_cube("demo")

    result = sandbox_down(fx.client, "demo", stop=True, private_key=fx.private_key)

    assert [(a.id, a.action) for a in result.cubes] == [("cube_1", "stop")]
    assert len(fx.method_requests("POST", "/power-off")) == 1


def test_a_timeouts_duration_too_large_for_the_timer_is_refused():
    with pytest.raises(SpecError) as caught:
        validate_spec({"version": 1, "name": "a", "timeouts": {"ready": "200000000d"}})

    assert caught.value.issues[0].path == "/timeouts/ready"
    # The largest value that still has a millisecond value is accepted.
    validate_spec({"version": 1, "name": "a", "timeouts": {"ready": "104249991d"}})
