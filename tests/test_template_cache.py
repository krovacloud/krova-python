"""The template build cache and prune, against the fake Krova API and a real loopback sshd."""

from __future__ import annotations

import json

import pytest
from sandbox_fixture import SandboxFixture, start_sandbox_fixture
from sshd_helper import tools_missing

from krova import KrovaError, NoPoolError, sandbox_up
from krova.sandbox import (
    BUILDER_ID_LABEL,
    BUILDER_LABEL,
    SPEC_HASH_LABEL,
    builder_owner_id,
    read_baked_file,
    sandbox_prune,
    spec_hash,
    validate_spec,
)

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


def up(fx: SandboxFixture, spec, **options):
    defaults = {"private_key": fx.private_key, "poll_interval": 0.005, "ssh_retry": 0.02}
    return sandbox_up(fx.client, spec, **{**defaults, **options})


def read(fx: SandboxFixture, rel: str) -> str:
    return (fx.home / rel).read_text()


def builders(fx: SandboxFixture) -> list[dict]:
    return [cube for cube in fx.cubes.values() if BUILDER_LABEL in cube["labels"]]


def make_builder(
    fx: SandboxFixture,
    hash: str = "h1-x",
    created: str = "2026-12-01T00:00:00.000Z",
    template: bool = True,
    owned: bool = True,
) -> dict:
    cube = fx.add_cube("builder", createdAt=created)
    owner = (
        builder_owner_id("spc_1", hash, fx.private_key, cube["id"]) if owned else "0" * 32
    )
    cube["labels"] = {
        BUILDER_LABEL: hash,
        SPEC_HASH_LABEL: hash,
        BUILDER_ID_LABEL: owner,
    }
    if template:
        fx.add_snapshot(cube["id"], isTemplate=True, labels={SPEC_HASH_LABEL: hash})
    return cube


def test_a_setup_is_built_once_on_a_builder_and_the_cube_forks_the_template(fx):
    result = up(fx, spec_of(setup="echo built >> $HOME/setup.log"))

    assert result.template is not None and result.template.outcome == "built"
    builder = fx.cubes[result.template.builder_cube_id]
    assert builder["labels"][BUILDER_LABEL] == result.template.hash
    assert builder["labels"][SPEC_HASH_LABEL] == result.template.hash
    assert builder["labels"][BUILDER_ID_LABEL] == builder_owner_id(
        "spc_1", result.template.hash, fx.private_key, builder["id"]
    )
    # The template is kept for good: the builder's deadline was cleared.
    assert builder["deleteAt"] is None
    assert read(fx, "setup.log") == "built\n"
    # The sandbox Cube was made from the template, not from the image.
    body = json.loads(fx.method_requests("POST", "/cubes")[-1].body)
    assert body["snapshotId"] == result.template.snapshot_id and "image" not in body


def test_a_second_up_with_the_same_setup_forks_the_template_without_running_setup(fx):
    spec = spec_of(setup="echo built >> $HOME/setup.log")
    first = up(fx, spec)
    fx.cubes[first.cube_id]["state"] = "deleted"

    second = up(fx, spec)

    assert second.template is not None and second.template.outcome == "hit"
    assert second.template.snapshot_id == first.template.snapshot_id
    assert read(fx, "setup.log") == "built\n"
    assert len(builders(fx)) == 1


def test_a_template_lookup_that_fails_falls_back_to_running_setup_on_the_cube(fx, monkeypatch):
    def boom(**kwargs):
        raise KrovaError("templates are down")

    monkeypatch.setattr(fx.client.templates, "list", boom)

    result = up(fx, spec_of(setup="echo ran > $HOME/ran"))

    assert result.template is not None and result.template.outcome == "uncached"
    assert any("template cache was not used" in warning for warning in result.warnings)
    assert read(fx, "ran") == "ran\n"
    assert builders(fx) == []


def test_fresh_builds_a_new_template_and_removes_the_older_builder(fx):
    spec = spec_of(setup="echo built >> $HOME/setup.log")
    first = up(fx, spec)
    fx.cubes[first.cube_id]["state"] = "deleted"
    # The fixture makes every Cube at the same moment; make the first builder older.
    fx.cubes[first.template.builder_cube_id]["createdAt"] = "2026-12-01T00:00:00.000Z"

    second = up(fx, spec, fresh=True)

    assert second.template is not None and second.template.outcome == "built"
    assert second.template.builder_cube_id != first.template.builder_cube_id
    live = [b["id"] for b in builders(fx) if b.get("operation") != "deleting"]
    assert live == [second.template.builder_cube_id]
    assert fx.cubes[first.template.builder_cube_id]["operation"] == "deleting"


def test_a_template_from_another_key_is_not_used(fx):
    spec = spec_of(setup="echo built >> $HOME/setup.log")
    hash = spec_hash(spec, read_baked_file)
    foreign = make_builder(fx, hash=hash, owned=False)
    fx.add_snapshot(foreign["id"], isTemplate=True, labels={SPEC_HASH_LABEL: hash})

    result = up(fx, spec)

    assert result.template is not None and result.template.outcome == "built"
    assert any("not built with this SSH key" in warning for warning in result.warnings)
    assert len(builders(fx)) == 2  # the foreign one was left alone


def test_a_plan_without_manual_snapshots_is_named_as_the_reason(fx, monkeypatch):
    from types import SimpleNamespace

    space = SimpleNamespace(plan=SimpleNamespace(slug="cube_free"), tier="cube_free")
    pricing = SimpleNamespace(
        plans=[
            SimpleNamespace(
                slug="cube_free",
                name="Free",
                limits=SimpleNamespace(max_manual_snapshots_per_cube=0),
            )
        ]
    )
    monkeypatch.setattr(fx.client, "get_space", lambda: space)
    monkeypatch.setattr(fx.client.catalog, "pricing", lambda: pricing)

    result = up(fx, spec_of(setup="echo ran > $HOME/ran"))

    assert result.template is not None and result.template.outcome == "uncached"
    assert "Free plan has no manual snapshots" in result.template.reason
    assert read(fx, "ran") == "ran\n"


def test_a_template_create_that_fails_falls_back_to_the_image(fx, monkeypatch):
    real_create = fx.client.cubes.create

    def create(**kwargs):
        if "snapshot_id" in kwargs:
            raise KrovaError("snapshot is gone", status=404)
        return real_create(**kwargs)

    monkeypatch.setattr(fx.client.cubes, "create", create)

    result = up(fx, spec_of(setup="echo ran > $HOME/ran"))

    assert result.template is not None and result.template.outcome == "uncached"
    assert any("could not be used" in warning for warning in result.warnings)
    body = json.loads(fx.method_requests("POST", "/cubes")[-1].body)
    assert body["image"] == "ubuntu-24.04" and "snapshotId" not in body
    assert read(fx, "ran") == "ran\n"


def test_a_billing_refusal_of_the_template_create_is_raised_and_not_tried_again_from_the_image(
    fx, monkeypatch
):
    real_create = fx.client.cubes.create
    refused: list[dict] = []
    from_image: list[dict] = []

    def create(**kwargs):
        if "snapshot_id" in kwargs:
            refused.append(kwargs)
            raise NoPoolError("no pool", status=409, code="no_pool")
        if kwargs["name"] == "demo":
            from_image.append(kwargs)
        return real_create(**kwargs)

    monkeypatch.setattr(fx.client.cubes, "create", create)

    with pytest.raises(NoPoolError):
        up(fx, spec_of(setup="echo ran > $HOME/ran"))

    assert len(refused) == 1 and from_image == []


def test_prune_removes_expired_over_keep_and_template_less_builders_and_keeps_newest(fx):
    newest = make_builder(fx, created="2026-12-08T00:00:00.000Z")
    older = make_builder(fx, created="2026-12-01T00:00:00.000Z")
    no_template = make_builder(fx, created="2026-12-08T00:00:00.000Z", template=False)
    foreign = make_builder(fx, created="2026-12-08T00:00:00.000Z", owned=False)

    result = sandbox_prune(fx.client, private_key=fx.private_key)

    assert [item.id for item in result.deleted] == [no_template["id"], older["id"]]
    assert {item.reason for item in result.deleted} == {"no-template", "over-keep"}
    assert [item.id for item in result.kept] == [newest["id"]]
    assert [(item.id, item.reason) for item in result.skipped] == [
        (foreign["id"], "not-owned")
    ]
    assert fx.cubes[older["id"]]["operation"] == "deleting"
    assert fx.cubes[newest["id"]]["operation"] is None


def test_prune_max_age_deletes_a_kept_builder_and_dry_run_deletes_nothing(fx):
    old = make_builder(fx, created="2026-11-01T00:00:00.000Z")

    dry = sandbox_prune(fx.client, private_key=fx.private_key, max_age=7 * 86400, dry_run=True)

    assert dry.dry_run is True
    assert [(item.id, item.reason) for item in dry.deleted] == [(old["id"], "expired")]
    assert fx.cubes[old["id"]]["operation"] is None

    real = sandbox_prune(fx.client, private_key=fx.private_key, max_age=7 * 86400)
    assert [item.id for item in real.deleted] == [old["id"]]
    assert fx.cubes[old["id"]]["operation"] == "deleting"
