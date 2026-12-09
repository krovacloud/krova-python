"""The template build cache of ``sandbox_up``, and ``sandbox_prune``.

A spec's setup (its ``setup`` command, ``setupEnv`` and baked files) is run once on a builder
Cube, and the builder's disk is kept as a template. The next ``up`` with the same setup forks
that template instead of running setup again. The key is the spec hash (``spec-hash=<h1-...>``).

The cache is only ever a shortcut. A lookup, a build or a label that the API refuses never stops
``up``: it carries on without the cache and says why. A setup command that fails does stop
``up``, because it would fail on the sandbox too.

Trust: a template is a snapshot of a Cube, and anyone who can manage one Cube can label its
snapshot ``spec-hash=<h>`` and mark it a template. So a template is used only when its source
Cube (the builder) carries ``sandbox-builder=<h>`` and a ``sandbox-builder-id`` that only the
owner of the SSH key can work out for that Cube. Any other template with the label is never
forked.

A port of krova-node's ``packages/sdk/src/spec/template-cache.ts`` and ``prune.ts``.
"""

from __future__ import annotations

import math
import time
import uuid
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any, Literal

from ..errors import HostKeyMismatchError, KrovaError
from .builder import (
    BUILDER_ID_LABEL,
    BUILDER_LABEL,
    DEFAULT_MAX_TEMPLATE_AGE_DAYS,
    SPEC_HASH_LABEL,
    builder_owner_id,
    is_owned_builder,
    owned_builder_hash,
)
from .dockerfile import looks_like_secret_name
from .errors import SandboxError
from .find import is_gone
from .hash import utf8_bytes
from .remote import (
    PREPARE_SCRIPT,
    RemoteCommandError,
    run_script,
    write_file_script,
    write_marker,
)
from .secret import SecretMasker
from .types import Command, SandboxSpec, SpecError, SpecFile, SpecIssue

# Templates older than this are not used: the image may have changed under an unchanged hash.
DEFAULT_MAX_TEMPLATE_AGE = DEFAULT_MAX_TEMPLATE_AGE_DAYS * 24 * 60 * 60
# The builder's own deadline is the build timeout plus this, so a crashed run cleans up.
_BUILDER_GRACE = 15 * 60
_MAX_DELETE_AFTER_MINUTES = 43_200
_QUICK = 60.0


class BuildFatal(Exception):
    """A step failed in a way that must stop ``up``: the setup is wrong, the host is not
    trusted, or the run was interrupted."""


class _CacheUnavailable(Exception):
    """The API cannot do what the cache needs. ``up`` goes on without the cache."""


@dataclass(frozen=True)
class TemplateOutcome:
    """What the template cache did: ``hit`` (forked a template, so setup was skipped), ``built``
    (built one, then forked it) or ``uncached`` (not used; ``reason`` says why)."""

    hash: str
    outcome: Literal["hit", "built", "uncached"]
    snapshot_id: str | None = None
    builder_cube_id: str | None = None
    reason: str | None = None


@dataclass(frozen=True)
class PrunedBuilder:
    """A builder deleted by ``sandbox_prune`` (or that it would delete with ``dry_run``)."""

    id: str
    hash: str
    reason: Literal["no-template", "over-keep", "expired"]
    created_at: str


@dataclass(frozen=True)
class KeptBuilder:
    id: str
    hash: str
    created_at: str


@dataclass(frozen=True)
class SkippedBuilder:
    id: str
    reason: Literal["not-owned", "in-progress", "delete-failed"]
    detail: str | None = None


@dataclass(frozen=True)
class SandboxPruneResult:
    dry_run: bool
    deleted: list[PrunedBuilder] = field(default_factory=list)
    kept: list[KeptBuilder] = field(default_factory=list)
    skipped: list[SkippedBuilder] = field(default_factory=list)


def _describe(error: BaseException) -> str:
    return str(error) or type(error).__name__


def _labels_of(snapshot: Any) -> dict[str, str] | None:
    """The labels of a snapshot, or ``None`` when the answer carries none (an API without
    snapshot labels)."""
    labels = getattr(snapshot, "labels", None)
    properties = getattr(labels, "additional_properties", None)
    return dict(properties) if isinstance(properties, dict) else None


def _has_labels(snapshot: Any) -> bool:
    return _labels_of(snapshot) is not None


def _template_time(snapshot: Any) -> float:
    when = getattr(snapshot, "completed_at", None) or snapshot.created_at
    return when.timestamp() if hasattr(when, "timestamp") else 0.0


def _created_at(cube: Any) -> float:
    when = cube.data.created_at
    return when.timestamp() if hasattr(when, "timestamp") else 0.0


def _read_cube(client: Any, cube_id: str) -> Any | None:
    """The Cube as the API shows it now, or ``None`` when it is gone or on its way out."""
    try:
        cube = client.cubes.get(cube_id)
    except KrovaError as error:
        if error.status == 404:
            return None
        raise
    return None if is_gone(cube) else cube


def delete_cube_with_retry(
    client: Any,
    cube_id: str,
    *,
    retry: float = 5.0,
    timeout: float = 600.0,
) -> None:
    """Delete a Cube, trying again while the API says a snapshot of it is in flight (409). A Cube
    that is already gone counts as deleted."""
    deadline = time.monotonic() + timeout
    while True:
        try:
            client.cubes.delete(cube_id)
            return
        except KrovaError as error:
            if error.status == 404:
                return
            retryable = error.status == 409 and error.code != "termination_protected"
            if not retryable or time.monotonic() + retry > deadline:
                raise
            time.sleep(retry)


@dataclass
class _Context:
    client: Any
    spec: SandboxSpec
    hash: str
    ssh_public_key: str
    private_key: str | bytes
    passphrase: str | None
    read_file: Callable[[SpecFile], bytes]
    mask: SecretMasker
    warnings: list[str]
    fresh: bool = False
    max_template_age: float | None = None
    build_timeout: float | None = None
    delete_retry: float = 5.0
    delete_timeout: float = 600.0
    poll_interval: float = 2.0
    boot_timeout: float = 300.0
    ssh_timeout: float = 180.0
    ssh_retry: float = 2.0
    on_event: Callable[[str, str, str | None], None] = lambda phase, status, detail: None
    on_output: Callable[[str, str], None] | None = None

    @property
    def space_id(self) -> str:
        return self.client.space_id

    def max_age(self) -> float:
        return DEFAULT_MAX_TEMPLATE_AGE if self.max_template_age is None else self.max_template_age


def _emit(ctx: _Context, status: str, detail: str | None = None) -> None:
    ctx.on_event("template", status, detail)


def _forward(ctx: _Context) -> Callable[[str, str], None] | None:
    if ctx.on_output is None:
        return None
    return lambda stream, text: ctx.on_output(text, stream)


def _connect(ctx: _Context, cube_id: str) -> Any:
    from .up import _connect_with_retry  # up imports this module: import it only when needed

    return _connect_with_retry(
        ctx.client,
        cube_id,
        private_key=ctx.private_key,
        passphrase=ctx.passphrase,
        timeout=ctx.ssh_timeout,
        retry=ctx.ssh_retry,
    )


def _wait_running(ctx: _Context, cube: Any) -> Any:
    from .up import _wait_running as wait

    return wait(
        ctx.client, cube, poll_interval=ctx.poll_interval, timeout=ctx.boot_timeout
    )


def _run_items(ctx: _Context, shell: Any, command: Command, timeout: float) -> None:
    from .up import _run_items as run_items

    run_items(
        shell,
        command,
        ctx.spec.workdir,
        load_env=False,
        timeout=timeout,
        mask=ctx.mask,
        on_output=_forward(ctx),
        env=ctx.spec.setup_env,
    )


def _run_setup(ctx: _Context, builder: Any, deadline: float) -> None:
    """Run the setup on the builder: baked files, then the setup command with ``setupEnv`` only,
    then a marker and ``sync``."""
    shell = _connect(ctx, builder.id)
    try:

        def left(timeout: float) -> float:
            return max(1.0, min(timeout, deadline - time.monotonic()))

        def run(
            script: str,
            timeout: float = _QUICK,
            stdin: bytes | None = None,
            env: Mapping[str, str] | None = None,
        ) -> str:
            return run_script(
                shell,
                script,
                timeout=left(timeout),
                mask=ctx.mask,
                stdin=stdin,
                env=env,
                on_output=_forward(ctx),
            )

        run(PREPARE_SCRIPT)
        for file in (f for f in ctx.spec.files if f.phase == "setup"):
            data = file.content.encode("utf-8") if file.content is not None else ctx.read_file(file)
            run(write_file_script(file.path, file.mode), stdin=data)
        if ctx.spec.setup is not None:
            _run_items(ctx, shell, ctx.spec.setup, left(ctx.spec.timeouts["setup"]))
        # The marker makes a Cube forked from this disk skip setup, and a changed hash show a
        # stale one.
        run(write_marker("setup.done", ctx.hash))
        run("sync")
    finally:
        try:
            shell.close()
        except Exception:  # noqa: BLE001 - closing must not hide the real error
            pass


def _wait_stopped(ctx: _Context, cube_id: str, deadline: float) -> None:
    while True:
        cube = _read_cube(ctx.client, cube_id)
        if cube is None:
            raise SandboxError("The builder Cube went away before it was powered off.")
        if cube.state == "stopped":
            return
        if cube.state == "error":
            last_error = cube.data.last_error
            why = f" ({last_error.message})" if last_error is not None else ""
            raise SandboxError(f"The builder Cube is in the error state{why}.")
        if time.monotonic() > deadline:
            raise SandboxError(
                f"The builder Cube was not stopped within the build timeout "
                f"(last state: {cube.state})."
            )
        time.sleep(ctx.poll_interval)


def _wait_snapshot(ctx: _Context, cube_id: str, snapshot_id: str, deadline: float) -> Any:
    while True:
        snapshots = ctx.client.snapshots.list(cube_id)
        found = next((s for s in snapshots if s.id == snapshot_id), None)
        if found is not None and found.status == "complete":
            return found
        if found is None or found.status == "failed":
            raise SandboxError(
                f"The snapshot of the builder {'disappeared' if found is None else 'failed'}."
            )
        if time.monotonic() > deadline:
            raise SandboxError(
                f"The snapshot was not complete within the build timeout "
                f"(last status: {found.status})."
            )
        time.sleep(ctx.poll_interval)


def _remove_builder(ctx: _Context, builder_id: str) -> None:
    try:
        delete_cube_with_retry(
            ctx.client,
            builder_id,
            retry=ctx.delete_retry,
            timeout=ctx.delete_timeout,
        )
    except Exception as error:  # noqa: BLE001 - a builder left behind is a warning
        ctx.warnings.append(
            f"The template builder Cube {builder_id} could not be deleted "
            f"({_describe(error)}). It deletes itself when its deadline passes if it still has "
            "one; otherwise delete it with sandbox prune or by id."
        )


def _builder_body(ctx: _Context, ttl_minutes: int) -> dict[str, Any]:
    body: dict[str, Any] = {
        "name": f"sbx-builder-{ctx.hash[3:15]}",
        "image": ctx.spec.image,
        "vcpu": ctx.spec.resources.vcpu,
        "ram_gb": ctx.spec.resources.ram_gb,
        "disk_gb": ctx.spec.resources.disk_gb,
        "ssh_public_key": ctx.ssh_public_key,
        "labels": {BUILDER_LABEL: ctx.hash, SPEC_HASH_LABEL: ctx.hash},
        # The Cube deletes itself unless the build finishes. No backup on that delete, and no
        # automatic snapshots meanwhile.
        "delete_after": ttl_minutes,
        "backup_on_delete": False,
        "auto_snapshots": False,
    }
    if ctx.spec.region is not None:
        body["region"] = ctx.spec.region
    return body


def _build_template(ctx: _Context) -> tuple[Any, Any]:
    """Build a template on a new builder Cube. On any failure the builder is deleted."""
    build_timeout = (
        ctx.build_timeout
        if ctx.build_timeout is not None
        else ctx.spec.timeouts["setup"] + _BUILDER_GRACE
    )
    deadline = time.monotonic() + build_timeout
    ttl_minutes = min(
        _MAX_DELETE_AFTER_MINUTES, max(5, math.ceil((build_timeout + _BUILDER_GRACE) / 60))
    )
    builder_id: str | None = None
    try:
        made = ctx.client.cubes.create(
            **_builder_body(ctx, ttl_minutes),
            idempotency_key=f"sandbox-builder-{uuid.uuid4()}",
        )
        builder_id = made.id
        # Bind the builder to this key and to this one Cube, before anything is built on it.
        builder = ctx.client.cubes.set_labels(
            made.id,
            {
                BUILDER_LABEL: ctx.hash,
                SPEC_HASH_LABEL: ctx.hash,
                BUILDER_ID_LABEL: builder_owner_id(
                    ctx.space_id, ctx.hash, ctx.private_key, made.id
                ),
            },
        )
        builder = _wait_running(ctx, builder)
        _run_setup(ctx, builder, deadline)
        ctx.client.cubes.power_off(made.id)
        _wait_stopped(ctx, made.id, deadline)
        snap = ctx.client.snapshots.create(
            made.id,
            name=f"template-{ctx.hash}",
            idempotency_key=f"sandbox-template-{uuid.uuid4()}",
        )
        if not _has_labels(snap):
            raise _CacheUnavailable(
                "this Krova API does not have snapshot labels yet, so the template could not "
                "be found again"
            )
        _wait_snapshot(ctx, made.id, snap.id, deadline)
        # The template mark and its label in one call. Only after that is the builder kept for
        # good: a crash before this point leaves a builder that deletes itself, template and all.
        marked = ctx.client.snapshots.set_template(
            made.id, snap.id, True, labels={SPEC_HASH_LABEL: ctx.hash}
        )
        if marked.is_template is not True or (_labels_of(marked) or {}).get(
            SPEC_HASH_LABEL
        ) != ctx.hash:
            raise _CacheUnavailable(
                "the API did not save the template label (it may not support snapshot labels yet)"
            )
        kept = ctx.client.cubes.set_delete_after(made.id, None)
        if kept.delete_at is not None:
            raise SandboxError(
                "The API did not clear the builder's deadline, so the template would be "
                "deleted with it."
            )
        return marked, kept
    except BaseException as error:
        if builder_id is not None:
            _remove_builder(ctx, builder_id)
        if isinstance(error, (RemoteCommandError, SpecError)):
            raise BuildFatal(
                f"the setup failed on the template builder: {_describe(error)}"
                if isinstance(error, RemoteCommandError)
                else _describe(error)
            ) from error
        if isinstance(error, (HostKeyMismatchError, KeyboardInterrupt)):
            raise
        raise


def _finished_builders(ctx: _Context) -> list[Any]:
    cubes = ctx.client.cubes.list(labels={BUILDER_LABEL: ctx.hash})
    return [
        cube
        for cube in cubes
        if not is_gone(cube)
        and cube.delete_at is None
        and is_owned_builder(cube, ctx.space_id, ctx.hash, ctx.private_key)
    ]


def _remove_older_builders(ctx: _Context, keep: Any) -> None:
    """Delete this hash's older finished builders after a new template is in place: the ones
    past the max age, or with ``fresh`` every one made before the new builder."""
    try:
        mine = _created_at(keep)
        for old in _finished_builders(ctx):
            if old.id == keep.id:
                continue
            created = _created_at(old)
            expired = time.time() - created > ctx.max_age()
            older_than_mine = mine > 0 and created < mine
            if expired or (ctx.fresh and older_than_mine):
                _remove_builder(ctx, old.id)
    except Exception as error:  # noqa: BLE001 - cleanup is a warning, never an error
        ctx.warnings.append(
            f"Older template builders were not cleaned up ({_describe(error)}). "
            "Run sandbox prune."
        )


def _plan_reason(client: Any) -> str | None:
    """A reason to skip the cache before any Cube is made: the plan has no manual snapshots.
    Best effort; anything unclear returns ``None``."""
    try:
        space = client.get_space()
        plan = getattr(space, "plan", None)
        slug = getattr(plan, "slug", None) or space.tier
        pricing = client.catalog.pricing()
        plan_info = next((p for p in pricing.plans if p.slug == slug), None)
        if plan_info is not None and plan_info.limits.max_manual_snapshots_per_cube == 0:
            return (
                f"the {plan_info.name} plan has no manual snapshots, which a template needs "
                "(a paid plan has them)"
            )
    except Exception:  # noqa: BLE001 - a shortcut; the build's own refusal speaks if it fails
        pass
    return None


def _find_template(ctx: _Context) -> tuple[Any, Any] | None:
    """The newest template for the hash that is complete, young enough and whose builder this
    key made."""
    listed = ctx.client.templates.list(labels={SPEC_HASH_LABEL: ctx.hash})
    if any(not _has_labels(t) for t in listed):
        raise _CacheUnavailable(
            "this Krova API does not have snapshot labels yet, so templates cannot be found "
            "by their setup hash"
        )
    max_age = ctx.max_age()
    candidates = [
        template
        for template in listed
        if (_labels_of(template) or {}).get(SPEC_HASH_LABEL) == ctx.hash
        and template.status == "complete"
        and template.is_template is not False
        and time.time() - _template_time(template) <= max_age
    ]
    candidates.sort(key=_template_time, reverse=True)
    unowned = 0
    for template in candidates:
        builder = _read_cube(ctx.client, template.source_cube_id)
        if builder is not None and is_owned_builder(
            builder, ctx.space_id, ctx.hash, ctx.private_key
        ):
            return template, builder
        unowned += 1
    if unowned > 0:
        ctx.warnings.append(
            f"{'A template' if unowned == 1 else f'{unowned} templates'} with this setup hash "
            f"exist{'s' if unowned == 1 else ''} but {'was' if unowned == 1 else 'were'} not "
            f"built with this SSH key, so {'it was' if unowned == 1 else 'they were'} not used."
        )
    if not listed:
        # An empty answer cannot tell "no template" from "the filter was ignored".
        everything = ctx.client.templates.list()
        if any(not _has_labels(t) for t in everything):
            raise _CacheUnavailable(
                "this Krova API does not have snapshot labels yet, so templates cannot be "
                "found by their setup hash"
            )
    return None


def prepare_template(
    client: Any,
    spec: SandboxSpec,
    hash: str,
    *,
    ssh_public_key: str,
    private_key: str | bytes,
    passphrase: str | None = None,
    read_file: Callable[[SpecFile], bytes],
    mask: SecretMasker,
    warnings: list[str],
    fresh: bool = False,
    max_template_age: float | None = None,
    build_timeout: float | None = None,
    delete_retry: float = 5.0,
    delete_timeout: float = 600.0,
    poll_interval: float = 2.0,
    boot_timeout: float = 300.0,
    ssh_timeout: float = 180.0,
    ssh_retry: float = 2.0,
    on_event: Callable[[str, str, str | None], None] | None = None,
    on_output: Callable[[str, str], None] | None = None,
) -> TemplateOutcome:
    """Find or build the template for a spec's setup.

    Returns what to do next: fork ``snapshot_id``, or carry on without the cache
    (``uncached``, with the reason, also pushed to ``warnings``). It raises only for a setup
    that failed (``BuildFatal``), an untrusted host or an interrupt.
    """
    ctx = _Context(
        client=client,
        spec=spec,
        hash=hash,
        ssh_public_key=ssh_public_key,
        private_key=private_key,
        passphrase=passphrase,
        read_file=read_file,
        mask=mask,
        warnings=warnings,
        fresh=fresh,
        max_template_age=max_template_age,
        build_timeout=build_timeout,
        delete_retry=delete_retry,
        delete_timeout=delete_timeout,
        poll_interval=poll_interval,
        boot_timeout=boot_timeout,
        ssh_timeout=ssh_timeout,
        ssh_retry=ssh_retry,
        on_event=on_event or (lambda phase, status, detail: None),
        on_output=on_output,
    )
    _emit(ctx, "start", f"setup hash {hash}")

    def uncached(reason: str) -> TemplateOutcome:
        ctx.warnings.append(
            f"The template cache was not used: {reason}. Setup runs on the sandbox Cube instead."
        )
        _emit(ctx, "skipped", reason)
        return TemplateOutcome(hash=hash, outcome="uncached", reason=reason)

    def unavailable(error: BaseException) -> TemplateOutcome:
        if isinstance(error, KeyboardInterrupt):
            raise error
        if isinstance(error, _CacheUnavailable):
            return uncached(str(error))
        return uncached(_describe(error))

    if not fresh:
        try:
            found = _find_template(ctx)
        except Exception as error:  # noqa: BLE001 - the cache is a shortcut
            return unavailable(error)
        if found is not None:
            template, builder = found
            _emit(ctx, "done", f"forking the template {template.id}, so setup is skipped")
            return TemplateOutcome(
                hash=hash,
                outcome="hit",
                snapshot_id=template.id,
                builder_cube_id=builder.id,
            )
    reason = _plan_reason(client)
    if reason is not None:
        return uncached(reason)
    try:
        _emit(
            ctx,
            "start",
            "building a new template (fresh)" if fresh else "no usable template: building one",
        )
        template, builder = _build_template(ctx)
        _remove_older_builders(ctx, builder)
        _emit(ctx, "done", f"built the template {template.id}")
        return TemplateOutcome(
            hash=hash,
            outcome="built",
            snapshot_id=template.id,
            builder_cube_id=builder.id,
        )
    except BuildFatal:
        raise
    except KeyboardInterrupt:
        raise
    except Exception as error:  # noqa: BLE001 - the cache is a shortcut
        return unavailable(error)


def _command_strings(command: Command) -> list[str]:
    if isinstance(command, str):
        return [command]
    if isinstance(command, list):
        return command
    return [
        part
        for value in command.values()
        for part in ([value] if isinstance(value, str) else value)
    ]


def assert_no_secrets_in_setup(
    spec: SandboxSpec,
    secret_values: Mapping[str, str],
    read_file: Callable[[SpecFile], bytes],
) -> None:
    """Refuse a spec whose setup holds a secret.

    A template keeps everything setup wrote, and anyone who can fork it can read the disk, so a
    secret in a setup command, a ``setupEnv`` value or a baked file would be handed to them. A
    ``setupEnv`` name that looks like a secret is refused too. Secrets belong in ``secrets``,
    which reach only the sandbox Cube and never a template.
    """
    issues: list[SpecIssue] = []
    for name in spec.setup_env:
        if looks_like_secret_name(name):
            issues.append(
                SpecIssue(
                    f"/setupEnv/{name}",
                    "the name looks like a secret. setupEnv is baked into a template that "
                    "anyone who can fork it can read. Pass it as a secret instead, which "
                    "reaches the sandbox Cube only.",
                )
            )
    places: list[tuple[str, str]] = []
    if spec.setup is not None:
        places.extend(("/setup", text) for text in _command_strings(spec.setup))
    places.extend((f"/setupEnv/{key}", value) for key, value in spec.setup_env.items())
    for index, file in enumerate(spec.files):
        if file.phase == "setup":
            text = (
                file.content
                if file.content is not None
                else read_file(file).decode("latin-1")
            )
            places.append((f"/files/{index}", text))
    for name, value in secret_values.items():
        for path, text in places:
            if value != "" and (value in text or utf8_bytes(value).decode("latin-1") in text):
                issues.append(
                    SpecIssue(
                        path,
                        f"holds the value of the secret {name}. A secret in setup would be "
                        "baked into the template. Remove it; the secret is written to the "
                        "sandbox Cube after setup.",
                    )
                )
                break
    if issues:
        raise SpecError(issues)


def sandbox_prune(
    client: Any,
    *,
    private_key: str | bytes,
    keep: int = 1,
    max_age: float | None = None,
    dry_run: bool = False,
    delete_retry: float = 5.0,
    delete_timeout: float = 600.0,
) -> SandboxPruneResult:
    """Delete the template builders that are no longer wanted.

    A template lives in the disk of its builder Cube, which rents its disk until it is deleted,
    so pruning a template means deleting its builder. Only builders that this SSH key made are
    touched (a Cube with the label ``sandbox-builder`` set by someone else is reported as
    ``not-owned`` and left alone), and a builder that is still being built (it has a deadline)
    is left to finish. For each setup hash the newest ``keep`` finished builders stay; a
    finished builder whose template is gone, or that is older than ``max_age`` seconds, goes.
    """
    if not isinstance(keep, int) or isinstance(keep, bool) or keep < 0:
        raise TypeError("keep must be a whole number of builders, 0 or more")
    result = SandboxPruneResult(dry_run=dry_run)
    builders = [
        cube
        for cube in client.cubes.list()
        if BUILDER_LABEL in cube.labels and not is_gone(cube)
    ]
    finished: dict[str, list[Any]] = {}
    plan: list[tuple[Any, str, str]] = []
    for cube in builders:
        hash = owned_builder_hash(cube, client.space_id, private_key)
        if hash is None:
            result.skipped.append(SkippedBuilder(id=cube.id, reason="not-owned"))
            continue
        if cube.delete_at is not None:
            result.skipped.append(SkippedBuilder(id=cube.id, reason="in-progress"))
            continue
        snapshots = client.snapshots.list(cube.id)
        has_template = any(
            snapshot.status == "complete"
            and snapshot.is_template
            and (_labels_of(snapshot) or {}).get(SPEC_HASH_LABEL) == hash
            for snapshot in snapshots
        )
        if not has_template:
            plan.append((cube, hash, "no-template"))
        else:
            finished.setdefault(hash, []).append(cube)
    for hash, cubes in finished.items():
        cubes.sort(key=_created_at, reverse=True)
        for index, cube in enumerate(cubes):
            expired = max_age is not None and time.time() - _created_at(cube) > max_age
            created = cube.data.created_at.isoformat()
            if expired:
                plan.append((cube, hash, "expired"))
            elif index >= keep:
                plan.append((cube, hash, "over-keep"))
            else:
                result.kept.append(KeptBuilder(id=cube.id, hash=hash, created_at=created))
    for cube, hash, reason in plan:
        entry = PrunedBuilder(
            id=cube.id, hash=hash, reason=reason, created_at=cube.data.created_at.isoformat()
        )
        if dry_run:
            result.deleted.append(entry)
            continue
        try:
            delete_cube_with_retry(
                client, cube.id, retry=delete_retry, timeout=delete_timeout
            )
            result.deleted.append(entry)
        except Exception as error:  # noqa: BLE001 - reported per builder
            result.skipped.append(
                SkippedBuilder(id=cube.id, reason="delete-failed", detail=_describe(error))
            )
    return result
