"""App-platform resources: apps, deployments, projects, templates, schedules, databases,
previews, backups, usage and the extended space/pricing fields."""

from __future__ import annotations

import json

import pytest
from test_cubes import json_response, make_client

from krova import (
    AccessToken,
    App,
    AppBackupDownload,
    AppBackupLog,
    AppMount,
    AppPage,
    AppPreviewCreated,
    BackupDestination,
    BackupPolicy,
    BuildEstimate,
    BuildLogs,
    DatabaseCredentials,
    KrovaError,
    Project,
    Schedule,
    SpaceEnvResponse,
    SpendCap,
    Template,
    Usage,
)

API = "/api/v1/spaces/spc_1"


def app_json(app_id: str = "app_1", **overrides: object) -> dict:
    return {
        "id": app_id,
        "name": "api",
        "kind": "app",
        "status": "running",
        "health": None,
        "revision": 3,
        "projectId": "prj_1",
        "projectName": "Default",
        "projectSlug": "default",
        "defaultUrl": "https://api.a01.2sc.dev",
        "hostnames": ["api.a01.2sc.dev"],
        "sourceSummary": "github:acme/api",
        "source": {
            "type": "git",
            "provider": "github",
            "owner": "acme",
            "repo": "api",
            "ref": "main",
        },
        "updatedAt": "2026-12-29T10:00:00.000Z",
        "createdAt": "2026-12-29T09:00:00.000Z",
        "currentRelease": {
            "id": "rl_1",
            "number": 2,
            "imageDigest": "sha256:abc",
            "createdAt": "2026-12-29T09:30:00.000Z",
        },
        "lastDeployment": {"id": "dp_1", "result": "succeeded"},
        "port": None,
        "limits": {"vcpu": 1, "ramMb": 512},
        "healthCheck": None,
        "restartPolicy": "on-failure",
        "envKeys": [
            {"key": "DATABASE_URL", "secret": True, "updatedAt": "2026-12-29T09:00:00.000Z"}
        ],
        "domains": [],
        "labels": {},
        "volumes": [],
        "inFlightDeployment": None,
        "passwordEnabled": False,
        "allowTerminal": True,
        **overrides,
    }


def deployment_json(deployment_id: str = "dp_1", **overrides: object) -> dict:
    return {
        "id": deployment_id,
        "appId": "app_1",
        "appName": "api",
        "status": "succeeded",
        "phase": "verifying",
        "source": {"type": "git"},
        "message": "Deploy 9f2c1a7",
        "timings": {
            "queuedAt": "2026-12-29T09:00:00.000Z",
            "startedAt": "2026-12-29T09:00:05.000Z",
            "finishedAt": "2026-12-29T09:02:00.000Z",
        },
        "durationMs": 117000,
        "steps": [
            {"key": "build", "label": "Build", "state": "done"},
            {"key": "verify", "label": "Verify", "state": "done"},
        ],
        "currentStep": None,
        "failedStep": None,
        "trigger": {"kind": "git", "branch": "main", "commit": "c41f2ab"},
        "actor": {"kind": "user", "name": "Rohit"},
        "sourceDetail": {"kind": "git", "repository": "acme/api", "branch": "main"},
        "release": {"id": "rl_1", "number": 4821, "shortDigest": "9c27f8d1e4a5"},
        "releaseNumber": 4821,
        "rollbackOf": None,
        "attempt": 1,
        "error": None,
        "errorCode": None,
        "errorMessage": None,
        "releaseId": "rl_1",
        "servedProbeAt": None,
        "startedAt": "2026-12-29T09:00:05.000Z",
        "finishedAt": "2026-12-29T09:02:00.000Z",
        "verify": {"state": "passed", "hostname": "api.example.com", "via": "edge"},
        "verifyState": "passed",
        "verifyHostname": "api.example.com",
        "verifyVia": "edge",
        "verifyAttempts": 1,
        "verifyLastHttpStatus": 200,
        "verifyLastErrorCode": None,
        "createdAt": "2026-12-29T09:00:00.000Z",
        **overrides,
    }


def project_json(project_id: str = "prj_1", **overrides: object) -> dict:
    return {
        "id": project_id,
        "name": "Default",
        "slug": "default",
        "description": None,
        "isDefault": True,
        "counts": {"apps": 1, "databases": 0, "compose": 0, "services": 1},
        "createdAt": "2026-12-29T09:00:00.000Z",
        "updatedAt": "2026-12-29T09:00:00.000Z",
        **overrides,
    }


def test_apps_list_page_maps_filters_and_reads_the_cursor():
    body = {"items": [app_json("a"), app_json("b")], "nextCursor": "cur_2"}
    client, rec = make_client(json_response(200, body))

    page = client.apps.list_page(
        limit=10, cursor="cur_1", kind="app", status="running", project_id="prj_1", name="api"
    )

    assert isinstance(page, AppPage)
    assert [a.id for a in page.items] == ["a", "b"]
    assert [a.id for a in page.apps] == ["a", "b"]
    assert page.next_cursor == "cur_2"
    request = rec.requests[0]
    assert (request.method, request.url.path) == ("GET", f"{API}/apps")
    assert dict(request.url.params) == {
        "limit": "10",
        "cursor": "cur_1",
        "kind": "app",
        "status": "running",
        "projectId": "prj_1",
        "name": "api",
    }
    assert isinstance(page.items[0], App)
    assert page.items[0].current_release.number == 2
    assert page.items[0].env_keys[0].key == "DATABASE_URL"


def test_apps_list_walks_cursor_pages_and_dedupes_ids():
    client, rec = make_client(
        json_response(200, {"items": [app_json("a"), app_json("b")], "nextCursor": "c2"}),
        json_response(200, {"items": [app_json("b"), app_json("c")], "nextCursor": None}),
    )

    apps = client.apps.list(project_id="prj_1")

    assert [a.id for a in apps] == ["a", "b", "c"]
    assert rec.requests[0].url.params["limit"] == "100"
    assert "cursor" not in rec.requests[0].url.params
    assert rec.requests[1].url.params["cursor"] == "c2"


def test_apps_create_sends_the_body_and_idempotency_key():
    client, rec = make_client(json_response(201, app_json()))

    app = client.apps.create(
        name="api",
        source={"type": "git", "provider": "github", "owner": "acme", "repo": "api", "ref": "main"},
        project_id="prj_1",
        limits={"vcpu": 1, "ramMb": 512},
        labels={"team": "core"},
        env_keys=[{"key": "TOKEN", "secret": True}],
        idempotency_key="once",
    )

    request = rec.requests[0]
    assert (request.method, request.url.path) == ("POST", f"{API}/apps")
    assert request.headers["idempotency-key"] == "once"
    assert json.loads(request.content) == {
        "name": "api",
        "source": {
            "type": "git",
            "provider": "github",
            "owner": "acme",
            "repo": "api",
            "ref": "main",
        },
        "projectId": "prj_1",
        "limits": {"vcpu": 1, "ramMb": 512},
        "labels": {"team": "core"},
        "envKeys": [{"key": "TOKEN", "secret": True}],
    }
    assert app.id == "app_1" and app.default_url == "https://api.a01.2sc.dev"


def test_apps_get_update_delete_and_power_calls():
    client, rec = make_client(
        json_response(200, app_json()),
        json_response(
            200,
            app_json(revision=4, applied=False, note="Changes take effect on the next deployment."),
        ),
        json_response(200, {"deleted": True, "id": "app_1", "backupsKept": 2}),
        json_response(202, {"appId": "app_1", "state": "starting"}),
        json_response(202, {"appId": "app_1", "state": "stopping"}),
        json_response(202, {"appId": "app_1", "state": "restarting", "jobId": "job_1"}),
    )

    app = client.apps.get("app_1")
    updated = client.apps.update(
        "app_1", revision=3, name="api2", health_check=None, idempotency_key="u1"
    )
    deleted = client.apps.delete("app_1", confirm="api", force=True, idempotency_key="d1")
    started = client.apps.start("app_1", idempotency_key="s1")
    stopped = client.apps.stop("app_1", confirm=True)
    restarted = client.apps.restart("app_1")

    assert app.id == "app_1" and updated.revision == 4
    assert deleted.deleted is True and deleted.backups_kept == 2
    assert (started.state, stopped.state, restarted.job_id) == ("starting", "stopping", "job_1")
    assert rec.requests[0].url.path == f"{API}/apps/app_1"
    patch = rec.requests[1]
    assert patch.method == "PATCH" and patch.headers["idempotency-key"] == "u1"
    assert json.loads(patch.content) == {"revision": 3, "name": "api2", "healthCheck": None}
    delete = rec.requests[2]
    assert delete.method == "DELETE"
    assert delete.url.params["force"] == "true"
    assert json.loads(delete.content) == {"confirm": "api"}
    assert json.loads(rec.requests[4].content) == {"confirm": True}


def test_apps_deploy_rollback_and_deployments_endpoints():
    queued = {
        "deploymentId": "dp_2",
        "appId": "app_1",
        "status": "queued",
        "phase": "queued",
        "source": {"type": "image", "image": "nginx:1"},
        "createdAt": "2026-12-29T10:00:00.000Z",
    }
    rollback = {**queued, "rollbackOf": {"deploymentId": "dp_1", "releaseId": "rl_1"}}
    client, rec = make_client(
        json_response(202, queued),
        json_response(202, rollback),
        json_response(200, {"items": [deployment_json()], "nextCursor": None}),
    )

    deployed = client.apps.deploy(
        "app_1", source={"image": "nginx:1"}, message="Deploy", idempotency_key="dep1"
    )
    rolled_back = client.apps.rollback("app_1", deployment_id="dp_1", confirm=True)
    page = client.apps.list_deployments("app_1", limit=5)

    assert deployed.deployment_id == "dp_2"
    assert rolled_back.rollback_of == {"deploymentId": "dp_1", "releaseId": "rl_1"}
    assert page.items[0].id == "dp_1"
    assert rec.requests[0].url.path == f"{API}/apps/app_1/deployments"
    assert json.loads(rec.requests[0].content) == {
        "source": {"image": "nginx:1"},
        "message": "Deploy",
    }
    assert json.loads(rec.requests[1].content) == {"deploymentId": "dp_1", "confirm": True}
    assert rec.requests[2].url.path == f"{API}/apps/app_1/deployments"


def test_deployments_list_logs_and_cancel():
    logs = {
        "deploymentId": "dp_1",
        "lines": [
            {
                "line": 1,
                "at": "2026-12-29T09:00:00.000Z",
                "stream": "stdout",
                "text": "built",
                "stage": "build",
            }
        ],
        "nextLine": 2,
        "oldestLine": 1,
        "newestLine": 1,
        "maxLine": 1,
        "reset": False,
        "truncated": False,
        "done": True,
        "retentionHours": 24,
    }
    client, rec = make_client(
        json_response(200, deployment_json()),
        json_response(200, {"items": [deployment_json()], "nextCursor": "c2"}),
        json_response(200, logs),
        json_response(202, {"deploymentId": "dp_1", "status": "cancelling"}),
    )

    detail = client.deployments.get("dp_1")
    page = client.deployments.list_page(app="app_1", status="succeeded", limit=20)
    log = client.deployments.logs("dp_1", limit=50, after_line=0)
    cancelled = client.deployments.cancel("dp_1", idempotency_key="cancel")

    assert detail.phase == "verifying"
    assert detail.duration_ms == 117000
    assert [step.state for step in detail.steps] == ["done", "done"]
    assert detail.trigger["branch"] == "main" and detail.actor["name"] == "Rohit"
    assert detail.release_number == 4821 and detail.attempt == 1
    assert detail.verify_state == "passed" and detail.verify_last_http_status == 200
    assert detail.started_at is not None and detail.finished_at is not None
    assert page.next_cursor == "c2"
    assert log.lines[0].text == "built" and log.lines[0].stage == "build"
    assert log.next_line == 2 and log.done is True
    assert cancelled.status == "cancelling"
    assert dict(rec.requests[1].url.params) == {
        "app": "app_1",
        "status": "succeeded",
        "limit": "20",
    }
    assert dict(rec.requests[2].url.params) == {"limit": "50", "afterLine": "0"}
    assert rec.requests[3].url.path == f"{API}/deployments/dp_1/cancel"
    assert rec.requests[3].headers["idempotency-key"] == "cancel"


def test_deployments_logs_accepts_all_filters():
    page = {
        "deploymentId": "dp_1",
        "lines": [],
        "nextLine": 0,
        "oldestLine": 0,
        "newestLine": 0,
        "maxLine": 0,
        "reset": False,
        "truncated": False,
        "done": False,
        "retentionHours": None,
    }
    client, rec = make_client(json_response(200, page))

    client.deployments.logs(
        "dp_1",
        tail=100,
        before_line=50,
        max_chars=5000,
        since="1h",
        until="2026-12-29T10:00:00Z",
    )

    assert dict(rec.requests[0].url.params) == {
        "tail": "100",
        "beforeLine": "50",
        "maxChars": "5000",
        "since": "1h",
        "until": "2026-12-29T10:00:00Z",
    }


def test_apps_env_domains_and_usage():
    env_body = {
        "appId": "app_1",
        "revision": 3,
        "keys": [
            {
                "key": "DATABASE_URL",
                "secret": True,
                "scope": "runtime",
                "updatedAt": "2026-12-29T09:00:00.000Z",
            }
        ],
        "redeployRequired": True,
    }
    update_body = {
        "appId": "app_1",
        "applied": {"set": ["API_KEY"], "unset": ["OLD"]},
        "keys": env_body["keys"],
        "redeployRequired": True,
    }
    domain = {
        "id": "dom_1",
        "hostname": "api.example.com",
        "appId": "app_1",
        "kind": "custom",
        "isPrimary": False,
        "status": "pending",
        "url": "https://api.example.com",
        "port": None,
        "renameCount": 0,
        "renamedAt": None,
        "createdAt": "2026-12-29T09:00:00.000Z",
    }
    usage = {
        "period": "2026-12",
        "month": "2026-12",
        "sold": {"vcpus": 2, "ramMb": 4096, "diskGb": 40},
    }
    client, rec = make_client(
        json_response(200, env_body),
        json_response(200, update_body),
        json_response(200, update_body),
        json_response(200, {"items": [domain], "nextCursor": None}),
        json_response(201, {"domain": domain}),
        json_response(200, {"deleted": True, "id": "dom_1"}),
        json_response(202, {"domainId": "dom_1", "status": "pending"}),
        json_response(200, usage),
    )

    env = client.apps.env("app_1")
    changed = client.apps.set_env(
        "app_1",
        set={"API_KEY": "x"},
        unset=["OLD"],
        secret=True,
        secret_flags={"OLD": False},
        scope="both",
        scope_flags={"DATABASE_URL": "build"},
        idempotency_key="e1",
    )
    unset = client.apps.unset_env("app_1", "OLD")
    domains = client.apps.list_domains("app_1")
    added = client.apps.add_domain("app_1", hostname="api.example.com", idempotency_key="d1")
    removed = client.apps.remove_domain("app_1", "dom_1")
    verified = client.apps.verify_domain("app_1", "dom_1")
    app_usage = client.apps.usage("app_1", month="2026-12")

    assert env.keys[0].key == "DATABASE_URL" and env.keys[0].scope == "runtime"
    assert env.redeploy_required is True
    assert changed.redeploy_required is True and unset.applied == update_body["applied"]
    assert domains[0].hostname == "api.example.com" and added.kind == "custom"
    assert removed.id == "dom_1" and verified.status == "pending"
    assert app_usage.period == "2026-12"
    assert json.loads(rec.requests[1].content) == {
        "set": {"API_KEY": "x"},
        "unset": ["OLD"],
        "secret": True,
        "secretFlags": {"OLD": False},
        "scope": "both",
        "scopeFlags": {"DATABASE_URL": "build"},
    }
    assert json.loads(rec.requests[2].content) == {"unset": ["OLD"]}
    assert rec.requests[1].url.path == f"{API}/apps/app_1/env"
    assert rec.requests[3].url.path == f"{API}/apps/app_1/domains"
    assert rec.requests[5].url.path == f"{API}/apps/app_1/domains/dom_1"
    assert rec.requests[6].url.path == f"{API}/apps/app_1/domains/dom_1/verify"
    assert rec.requests[7].url.params["month"] == "2026-12"


def test_projects_crud_apps_databases_and_template_deploy():
    client, rec = make_client(
        json_response(200, {"items": [project_json()], "nextCursor": "c2"}),
        json_response(
            201, {"project": project_json("prj_2", name="Shop", slug="shop", isDefault=False)}
        ),
        json_response(200, project_json("prj_1")),
        json_response(200, project_json("prj_1", description="Main")),
        json_response(200, {"deleted": True, "id": "prj_1"}),
        json_response(200, {"items": [app_json()], "nextCursor": None}),
        json_response(200, {"items": [app_json("db_1", kind="database")], "nextCursor": None}),
        json_response(202, {"templateRunId": "run_1", "projectId": "prj_1", "state": "queued"}),
        json_response(
            200,
            {
                "id": "run_1",
                "projectId": "prj_1",
                "templateSlug": "n8n",
                "state": "succeeded",
                "templateVersion": "1",
            },
        ),
    )

    page = client.projects.list_page(q="shop", limit=10)
    created = client.projects.create(
        name="Shop", description="Store", slug="shop", idempotency_key="p1"
    )
    got = client.projects.get("prj_1")
    updated = client.projects.update("prj_1", description="Main")
    deleted = client.projects.delete("prj_1", confirm="Default")
    apps = client.projects.list_apps("prj_1", kind="app")
    dbs = client.projects.list_databases("prj_1")
    queued = client.projects.deploy_template("prj_1", "n8n", inputs={"host": "x"})
    run = client.projects.template_run("run_1")

    assert page.next_cursor == "c2" and isinstance(created, Project)
    assert got.slug == "default" and updated.description == "Main"
    assert deleted.deleted is True
    assert [a.id for a in apps] == ["app_1"] and [d.id for d in dbs] == ["db_1"]
    assert queued.template_run_id == "run_1" and run.state == "succeeded"
    assert dict(rec.requests[0].url.params) == {"q": "shop", "limit": "10"}
    assert rec.requests[1].url.path == f"{API}/projects"
    assert json.loads(rec.requests[1].content) == {
        "name": "Shop",
        "description": "Store",
        "slug": "shop",
    }
    assert json.loads(rec.requests[4].content) == {"confirm": "Default"}
    assert rec.requests[7].url.path == f"{API}/projects/prj_1/templates/n8n/deploy"
    assert json.loads(rec.requests[7].content) == {"inputs": {"host": "x"}}


def test_templates_catalog_detail_and_runs():
    tpl = {
        "slug": "n8n",
        "name": "n8n",
        "version": 3,
        "category": "automation",
        "summary": "Workflow automation",
        "icon": "n8n",
        "tags": ["automation"],
        "requires": {"vcpu": 2, "ramMb": 2048, "diskGb": 10},
        "heavy": False,
        "cube": {"vcpus": 1, "ramMb": 1024, "diskGb": 10},
        "fitsCurrentCube": False,
        "shortfall": {"vcpu": 1, "ramMb": 1024, "diskGb": 0},
        "kind": "services",
        "serviceCount": 1,
        "services": [{"key": "n8n", "kind": "app"}],
        "inputs": [
            {"key": "host", "label": "Host", "required": True, "secret": False,
             "generated": False},
            {"key": "db_password", "label": "Password", "required": True, "secret": True,
             "generated": True},
        ],
    }
    detail = {**tpl, "description": "Long", "stack": {"serviceCount": 1}}
    client, rec = make_client(
        json_response(200, {"items": [tpl], "nextCursor": None}),
        json_response(200, detail),
        json_response(
            202, {"templateRunId": "run_1", "projectId": "prj_1", "state": "queued"}
        ),
        json_response(202, {"templateRunId": "run_1", "state": "deploying", "attempt": 2}),
        json_response(202, {"templateRunId": "run_1", "state": "cancelled"}),
    )

    catalog = client.templates.catalog(category="automation", q="n8n", limit=20)
    template = client.templates.get("n8n", version=3)
    queued = client.templates.deploy(
        "prj_1", "n8n", inputs={"host": "db"}, database_only=True, confirm_requires=True
    )
    retried = client.templates.retry_run("run_1")
    cancelled = client.templates.cancel_run("run_1", confirm=True, idempotency_key="c1")

    assert isinstance(catalog[0], Template) and catalog[0].slug == "n8n"
    assert catalog[0].requires["vcpu"] == 2 and catalog[0].heavy is False
    assert catalog[0].cube["vcpus"] == 1 and catalog[0].shortfall["ramMb"] == 1024
    assert catalog[0].fits_current_cube is False and catalog[0].kind == "services"
    assert catalog[0].inputs[1].key == "db_password"
    assert catalog[0].inputs[1].generated is True
    assert template.description == "Long" and template.stack["serviceCount"] == 1
    assert queued.template_run_id == "run_1" and retried.attempt == 2
    assert cancelled.template_run_id == "run_1" and cancelled.state == "cancelled"
    assert dict(rec.requests[0].url.params) == {
        "category": "automation",
        "q": "n8n",
        "limit": "20",
    }
    assert rec.requests[1].url.path == f"{API}/templates/n8n"
    assert rec.requests[1].url.params["version"] == "3"
    assert rec.requests[2].url.path == f"{API}/projects/prj_1/templates/n8n/deploy"
    assert json.loads(rec.requests[2].content) == {
        "inputs": {"host": "db"},
        "databaseOnly": True,
        "confirmRequires": True,
    }
    assert rec.requests[3].url.path == f"{API}/template-runs/run_1/retry"
    assert rec.requests[4].url.path == f"{API}/template-runs/run_1/cancel"
    assert rec.requests[4].headers["idempotency-key"] == "c1"
    assert json.loads(rec.requests[4].content) == {"confirm": True}


def test_projects_deploy_template_options_and_run_cancel():
    client, rec = make_client(
        json_response(
            202, {"templateRunId": "run_2", "projectId": "prj_1", "state": "queued"}
        ),
        json_response(202, {"templateRunId": "run_2", "state": "cancelled"}),
        json_response(
            200,
            {
                "id": "run_2",
                "projectId": "prj_1",
                "templateSlug": "supabase",
                "state": "succeeded",
                "inputs": ["anon_key", "service_key"],
                "services": [],
            },
        ),
    )

    queued = client.projects.deploy_template(
        "prj_1", "supabase", database_only=True, confirm_requires=True
    )
    cancelled = client.projects.cancel_template_run("run_2", confirm=True)
    run = client.projects.template_run("run_2")

    assert queued.template_run_id == "run_2" and cancelled.state == "cancelled"
    assert run.inputs == ["anon_key", "service_key"]
    assert rec.requests[0].url.path == f"{API}/projects/prj_1/templates/supabase/deploy"
    assert json.loads(rec.requests[0].content) == {
        "databaseOnly": True,
        "confirmRequires": True,
    }
    assert rec.requests[1].url.path == f"{API}/template-runs/run_2/cancel"
    assert json.loads(rec.requests[1].content) == {"confirm": True}


def test_schedules_crud_run_and_runs():
    sched = {
        "id": "sch_1",
        "appId": "app_1",
        "name": "nightly",
        "command": "backup.sh",
        "cron": "0 2 * * *",
        "timezone": "UTC",
        "enabled": True,
        "shell": "sh",
        "timeoutSeconds": 300,
        "nextRunAt": None,
        "lastRunAt": None,
        "lastStatus": None,
        "createdAt": "2026-12-29T09:00:00.000Z",
        "updatedAt": "2026-12-29T09:00:00.000Z",
    }
    client, rec = make_client(
        json_response(200, {"items": [sched], "nextCursor": None}),
        json_response(201, {"schedule": sched}),
        json_response(200, {"schedule": {**sched, "enabled": False}}),
        json_response(202, {"runId": "run_1"}),
        json_response(
            200,
            {"items": [{"id": "run_1", "status": "succeeded", "exitCode": 0}], "nextCursor": None},
        ),
        json_response(200, {"deleted": True, "id": "sch_1"}),
    )

    listed = client.schedules.list("app_1")
    created = client.schedules.create(
        "app_1", name="nightly", command="backup.sh", cron="0 2 * * *", timezone="UTC"
    )
    updated = client.schedules.update("app_1", "sch_1", enabled=False)
    ran = client.schedules.run("app_1", "sch_1")
    runs = client.schedules.runs("app_1", "sch_1")
    deleted = client.schedules.delete("app_1", "sch_1")

    assert isinstance(listed[0], Schedule) and isinstance(created, Schedule)
    assert updated.enabled is False and ran.run_id == "run_1"
    assert runs[0].exit_code == 0 and deleted.id == "sch_1"
    assert rec.requests[1].url.path == f"{API}/apps/app_1/schedules"
    assert json.loads(rec.requests[1].content) == {
        "name": "nightly",
        "command": "backup.sh",
        "cron": "0 2 * * *",
        "timezone": "UTC",
    }
    assert rec.requests[3].url.path == f"{API}/apps/app_1/schedules/sch_1/run"
    assert rec.requests[4].url.path == f"{API}/apps/app_1/schedules/sch_1/runs"
    assert rec.requests[5].method == "DELETE"


def test_usage_capacity_history_and_spend_cap():
    cap = {
        "usageBasedScalingEnabled": True,
        "spendCapUsd": 25,
        "usageUsedUsd": 3.5,
        "usedPct": 14,
        "state": "ok",
        "alertsPct": [],
        "carryForwardUsd": 0.5,
    }
    page1 = {
        "items": [
            {
                "id": "c1",
                "at": "2026-12-29T09:00:00.000Z",
                "resource": "vcpu",
                "from": 1,
                "to": 2,
                "reason": "cpu",
                "status": "applied",
            }
        ],
        "nextCursor": "n2",
    }
    page2 = {"items": [{"id": "c2", "from": 2, "to": 4, "resource": "ram"}], "nextCursor": None}
    client, rec = make_client(
        json_response(
            200, {"current": {"vcpus": 2}, "included": {"vcpus": 1}, "autoScale": {"enabled": True}}
        ),
        json_response(200, page1),
        json_response(200, page2),
        json_response(200, cap),
        json_response(200, {**cap, "spendCapUsd": 50}),
        json_response(200, {**cap, "usageBasedScalingEnabled": False}),
        json_response(200, {"period": "2026-12"}),
        json_response(200, {"period": "2026-12", "sold": {"vcpus": 2}}),
    )

    capacity = client.usage.capacity()
    history = client.usage.capacity_history()
    spend_cap = client.usage.spend_cap()
    updated_cap = client.usage.set_spend_cap(spend_cap_usd=50, idempotency_key="cap1")
    scaling = client.usage.set_usage_scaling(enabled=False)
    usage = client.billing.get(month="2026-12")
    app_usage = client.usage.for_app("app_1")

    assert capacity.current["vcpus"] == 2
    assert [c.id for c in history] == ["c1", "c2"]
    assert history[0].from_value == 1 and history[0].to == 2
    assert isinstance(spend_cap, SpendCap) and spend_cap.spend_cap_usd == 25
    assert updated_cap.spend_cap_usd == 50 and scaling.usage_based_scaling_enabled is False
    assert usage.period == "2026-12" and app_usage.sold["vcpus"] == 2
    assert isinstance(client.usage, Usage)
    assert rec.requests[0].url.path == f"{API}/cube/capacity"
    assert rec.requests[1].url.params["limit"] == "200"
    assert rec.requests[2].url.params["cursor"] == "n2"
    assert json.loads(rec.requests[4].content) == {"spendCapUsd": 50}
    assert json.loads(rec.requests[5].content) == {"usageBasedScalingEnabled": False}
    assert rec.requests[6].url.path == f"{API}/apps/usage"
    assert rec.requests[7].url.path == f"{API}/apps/app_1/usage"


def test_app_backups_and_backup_destinations_and_policies():
    backup = {
        "id": "bak_1",
        "appId": "app_1",
        "appName": "api",
        "status": "succeeded",
        "targetKind": "db_dump",
        "policyId": None,
        "destinationId": "dst_1",
        "sizeBytes": 100,
        "createdAt": "2026-12-29T09:00:00.000Z",
        "startedAt": None,
        "finishedAt": None,
        "expiresAt": None,
        "error": None,
    }
    destination = {
        "id": "dst_1",
        "name": "Backups",
        "provider": "s3",
        "bucket": "bkt",
        "region": "us-east-1",
        "endpoint": None,
        "pathPrefix": "krova",
        "encryption": "none",
        "status": "unverified",
        "lastCheckedAt": None,
        "createdAt": "2026-12-29T09:00:00.000Z",
    }
    policy = {
        "id": "pol_1",
        "appId": "app_1",
        "destinationId": "dst_1",
        "targetKind": "db_dump",
        "cron": "0 3 * * *",
        "enabled": True,
    }
    client, rec = make_client(
        json_response(200, {"items": [backup], "nextCursor": None}),
        json_response(202, {"backupId": "bak_2", "status": "queued"}),
        json_response(200, backup),
        json_response(202, {"restoreId": "rs_1", "status": "queued"}),
        json_response(200, {"deleted": True, "id": "bak_1"}),
        json_response(200, {"items": [destination], "nextCursor": None}),
        json_response(201, {"destination": destination}),
        json_response(200, {"destination": {**destination, "name": "Renamed"}}),
        json_response(
            200,
            {
                "ok": True,
                "status": "ready",
                "lastCheckedAt": "2026-12-29T10:00:00.000Z",
                "error": None,
            },
        ),
        json_response(200, {"deleted": True, "id": "dst_1"}),
        json_response(200, {"items": [policy], "nextCursor": None}),
        json_response(201, {"policy": policy}),
        json_response(200, {"policy": {**policy, "enabled": False}}),
        json_response(200, {"deleted": True, "id": "pol_1"}),
    )

    listed = client.backups.list_for_app("app_1")
    created = client.backups.create_for_app(
        "app_1",
        destination_id="dst_1",
        target_kind="db_dump",
        db_service="web",
        idempotency_key="b1",
    )
    got = client.backups.get_for_app("app_1", "bak_1")
    restored = client.backups.restore_for_app("app_1", "bak_1", confirm=True)
    removed = client.backups.delete_for_app("app_1", "bak_1", confirm=True)
    destinations = client.backup_destinations.list()
    made = client.backup_destinations.create(
        name="Backups",
        provider="s3",
        bucket="bkt",
        region="us-east-1",
        access_key_id="id",
        secret_access_key="secret",
    )
    renamed = client.backup_destinations.update("dst_1", name="Renamed")
    tested = client.backup_destinations.test("dst_1")
    gone = client.backup_destinations.delete("dst_1")
    policies = client.apps.list_backup_policies("app_1")
    policy_created = client.apps.create_backup_policy(
        "app_1", destination_id="dst_1", target_kind="db_dump", cron="0 3 * * *"
    )
    policy_updated = client.apps.update_backup_policy("app_1", "pol_1", enabled=False)
    policy_deleted = client.apps.delete_backup_policy("app_1", "pol_1")

    assert listed[0].id == "bak_1" and created.backup_id == "bak_2"
    assert got.status == "succeeded" and restored.restore_id == "rs_1" and removed.deleted
    assert isinstance(destinations[0], BackupDestination) and made.bucket == "bkt"
    assert renamed.name == "Renamed" and tested.ok is True and gone.id == "dst_1"
    assert isinstance(policies[0], BackupPolicy) and isinstance(policy_created, BackupPolicy)
    assert policy_updated.enabled is False and policy_deleted.id == "pol_1"
    assert rec.requests[1].url.path == f"{API}/apps/app_1/backups"
    assert json.loads(rec.requests[1].content) == {
        "destinationId": "dst_1",
        "targetKind": "db_dump",
        "target": {"dbService": "web"},
    }
    assert json.loads(rec.requests[3].content) == {"confirm": "restore"}
    assert rec.requests[5].url.path == f"{API}/backup-destinations"
    assert rec.requests[8].url.path == f"{API}/backup-destinations/dst_1/test"
    assert rec.requests[10].url.path == f"{API}/apps/app_1/backup-policies"


def test_apps_runtime_logs_ports_and_restores():
    logs = {
        "appId": "app_1",
        "lines": [
            {
                "line": 12,
                "at": "2026-12-29T09:00:00.000Z",
                "stream": "stdout",
                "service": "web",
                "text": "listening on :3000",
            }
        ],
        "nextLine": 13,
        "oldestLine": 12,
        "newestLine": 12,
        "maxLine": 12,
        "reset": False,
        "truncated": False,
        "done": True,
        "retentionHours": 1,
    }
    port = {
        "id": "port_1",
        "containerPort": 3000,
        "service": "web",
        "primary": True,
        "protocol": "tcp",
        "expose": True,
    }
    restore = {
        "id": "rst_1",
        "appId": "app_1",
        "appName": "api",
        "backupId": "bak_1",
        "safetyBackupId": "bak_2",
        "targetKind": "db_dump",
        "status": "running",
        "currentStep": "download",
        "error": None,
        "errorCode": None,
        "createdAt": "2026-12-29T09:00:00.000Z",
    }
    client, rec = make_client(
        json_response(200, logs),
        json_response(200, logs),
        json_response(200, {"items": [port], "nextCursor": None}),
        json_response(200, {"items": [restore], "nextCursor": None}),
        json_response(200, {"restore": restore}),
    )

    page = client.apps.logs(
        "app_1",
        tail=100,
        after_line=2,
        max_chars=1000,
        since="15m",
        until="2026-12-29T10:00:00Z",
        service="web",
    )
    earlier = client.apps.get_logs("app_1", before_line=5)
    ports = client.apps.ports("app_1")
    restores = client.apps.list_restores("app_1")
    one_restore = client.apps.get_restore("app_1", "rst_1")

    assert page.app_id == "app_1" and page.next_line == 13
    assert page.lines[0].line == 12 and page.lines[0].stream == "stdout"
    assert page.lines[0].service == "web" and page.lines[0].text == "listening on :3000"
    assert page.oldest_line == 12 and page.newest_line == 12 and page.max_line == 12
    assert page.reset is False and page.truncated is False and page.done is True
    assert page.retention_hours == 1 and earlier.app_id == "app_1"
    assert ports[0].id == "port_1" and ports[0].container_port == 3000
    assert ports[0].primary is True and ports[0].service == "web"
    assert restores[0].id == "rst_1" and restores[0].current_step == "download"
    assert one_restore.backup_id == "bak_1" and one_restore.status == "running"
    assert dict(rec.requests[0].url.params) == {
        "tail": "100",
        "afterLine": "2",
        "maxChars": "1000",
        "since": "15m",
        "until": "2026-12-29T10:00:00Z",
        "service": "web",
    }
    assert dict(rec.requests[1].url.params) == {"beforeLine": "5"}
    assert rec.requests[2].url.path == f"{API}/apps/app_1/ports"
    assert rec.requests[3].url.path == f"{API}/apps/app_1/restores"
    assert rec.requests[4].url.path == f"{API}/apps/app_1/restores/rst_1"


def test_apps_quick_tunnel_lifecycle():
    tunnel = {
        "id": "qt_1",
        "appId": "app_1",
        "state": "running",
        "port": 8080,
        "appPortId": "port_1",
        "url": "https://example.trycloudflare.com",
        "startedAt": "2026-12-29T09:00:00.000Z",
        "expiresAt": "2026-12-29T10:00:00.000Z",
        "stoppedAt": None,
        "lastError": None,
        "createdAt": "2026-12-29T09:00:00.000Z",
        "updatedAt": "2026-12-29T09:00:00.000Z",
    }
    port = {
        "id": "port_1",
        "port": 8080,
        "protocol": "tcp",
        "isPrimary": True,
        "name": "web",
        "service": "web",
    }
    client, rec = make_client(
        json_response(200, {"quickTunnel": tunnel, "ports": [port]}),
        json_response(202, {"quickTunnel": tunnel}),
        json_response(200, {"stopped": True, "quickTunnel": {**tunnel, "state": "stopped"}}),
        json_response(
            202, {"quickTunnel": {**tunnel, "id": "qt_2"}, "alreadyActive": False}
        ),
    )

    current = client.apps.get_quick_tunnel("app_1")
    started = client.apps.start_quick_tunnel(
        "app_1", ttl_seconds=3600, port=8080, idempotency_key="q1"
    )
    stopped = client.apps.stop_quick_tunnel("app_1", idempotency_key="q2")
    restarted = client.apps.restart_quick_tunnel("app_1", app_port_id="port_1")

    assert current.quick_tunnel.id == "qt_1"
    assert current.quick_tunnel.url == "https://example.trycloudflare.com"
    assert current.ports[0].port == 8080 and current.ports[0].is_primary is True
    assert started.quick_tunnel.state == "running"
    assert stopped.stopped is True and stopped.quick_tunnel.state == "stopped"
    assert restarted.quick_tunnel.id == "qt_2" and restarted.already_active is False
    assert rec.requests[1].url.path == f"{API}/apps/app_1/quick-tunnel"
    assert rec.requests[1].method == "POST"
    assert rec.requests[1].headers["idempotency-key"] == "q1"
    assert json.loads(rec.requests[1].content) == {"ttlSeconds": 3600, "port": 8080}
    assert rec.requests[2].method == "DELETE"
    assert rec.requests[2].headers["idempotency-key"] == "q2"
    assert rec.requests[3].url.path == f"{API}/apps/app_1/quick-tunnel/restart"
    assert json.loads(rec.requests[3].content) == {"appPortId": "port_1"}


def test_apps_update_extended_fields_and_domain_port():
    updated = app_json(
        revision=4,
        command="/app",
        args=["--port", "3000"],
        pidsLimit=256,
        stopGraceSeconds=15,
        logMaxSizeMb=10,
        logMaxFiles=3,
        autoDeploy=True,
        triggerTags=["v*"],
    )
    domain = {
        "id": "dom_1",
        "hostname": "api.example.com",
        "appId": "app_1",
        "kind": "custom",
        "isPrimary": False,
        "status": "pending",
        "url": "https://api.example.com",
        "port": 3000,
        "containerPort": 3000,
        "appPortId": "port_1",
        "service": "web",
        "renameCount": 0,
        "renamedAt": None,
        "createdAt": "2026-12-29T09:00:00.000Z",
    }
    client, rec = make_client(
        json_response(200, updated), json_response(201, {"domain": domain})
    )

    got = client.apps.update(
        "app_1",
        revision=3,
        command="/app",
        args=["--port", "3000"],
        pids_limit=256,
        stop_grace_seconds=15,
        log_max_size_mb=10,
        log_max_files=3,
        auto_deploy=True,
        trigger_tags=["v*"],
    )
    added = client.apps.add_domain(
        "app_1", hostname="api.example.com", port=3000, app_port_id="port_1", idempotency_key="d1"
    )

    assert got.command == "/app" and got.args == ["--port", "3000"]
    assert got.pids_limit == 256 and got.stop_grace_seconds == 15
    assert got.log_max_size_mb == 10 and got.log_max_files == 3
    assert got.auto_deploy is True and got.trigger_tags == ["v*"]
    assert added.container_port == 3000 and added.app_port_id == "port_1"
    assert added.service == "web"
    assert json.loads(rec.requests[0].content) == {
        "revision": 3,
        "command": "/app",
        "args": ["--port", "3000"],
        "pidsLimit": 256,
        "stopGraceSeconds": 15,
        "logMaxSizeMb": 10,
        "logMaxFiles": 3,
        "autoDeploy": True,
        "triggerTags": ["v*"],
    }
    assert rec.requests[1].url.path == f"{API}/apps/app_1/domains"
    assert rec.requests[1].headers["idempotency-key"] == "d1"
    assert json.loads(rec.requests[1].content) == {
        "hostname": "api.example.com",
        "port": 3000,
        "appPortId": "port_1",
    }


def test_app_preview_wrappers_and_get_preview():
    preview = {
        "id": "prv_1",
        "baseAppId": "app_1",
        "ref": "main",
        "refType": "branch",
        "status": "ready",
        "hostname": "main.prv.example.com",
        "expiresAt": "2026-12-30T09:00:00.000Z",
        "createdAt": "2026-12-29T09:00:00.000Z",
    }
    link = "https://main.prv.example.com/?krova_token=secret"
    client, rec = make_client(
        json_response(200, {"items": [preview], "nextCursor": None}),
        json_response(201, {"preview": preview, "link": link}),
        json_response(200, {"preview": preview}),
        json_response(200, {"deleted": True, "id": "prv_1"}),
    )

    listed = client.apps.list_previews("app_1")
    created = client.apps.create_preview(
        "app_1", ref="main", port=3000, ttl_seconds=3600, idempotency_key="ap1"
    )
    got = client.apps.get_preview("prv_1")
    deleted = client.apps.delete_preview("prv_1", confirm=True)

    assert listed[0].id == "prv_1" and created.preview.id == "prv_1"
    assert created.link == link and link not in repr(created)
    assert got.hostname == "main.prv.example.com" and deleted.id == "prv_1"
    assert rec.requests[1].url.path == f"{API}/apps/app_1/previews"
    assert json.loads(rec.requests[1].content) == {
        "ref": "main",
        "port": 3000,
        "ttlSeconds": 3600,
    }
    assert rec.requests[2].url.path == f"{API}/apps/previews/prv_1"
    assert rec.requests[3].url.path == f"{API}/apps/previews/prv_1"
    assert rec.requests[3].url.params["confirm"] == "true"


def test_app_previews_and_secret_repr_hiding():
    preview = {
        "id": "prv_1",
        "baseAppId": "app_1",
        "ref": "main",
        "refType": "branch",
        "status": "ready",
        "hostname": "main.prv.example.com",
        "link": {"id": "lnk_1", "state": "ready", "expiresAt": "2026-12-30T09:00:00.000Z"},
        "expiresAt": "2026-12-30T09:00:00.000Z",
        "createdAt": "2026-12-29T09:00:00.000Z",
    }
    link = "https://main.prv.example.com/?krova_token=secret"
    client, rec = make_client(
        json_response(200, {"items": [preview], "nextCursor": None}),
        json_response(201, {"preview": preview, "link": link}),
        json_response(200, {"preview": preview}),
        json_response(200, {"link": link, "hostname": "main.prv.example.com"}),
        json_response(202, {"link": None, "revoking": True}),
        json_response(200, {"deleted": True, "id": "prv_1"}),
    )

    listed = client.previews.list_app("app_1")
    created = client.previews.create_app(
        "app_1", ref="main", ref_type="branch", ttl_seconds=3600, idempotency_key="pv1"
    )
    got = client.previews.get_app("prv_1")
    rotated = client.previews.rotate_app_link("prv_1")
    revoked = client.previews.revoke_app_link("prv_1")
    deleted = client.previews.delete_app("prv_1", confirm=True)

    assert listed[0].id == "prv_1" and listed[0].link.state == "ready"
    assert isinstance(created, AppPreviewCreated) and created.link == link
    assert link not in repr(created) and link not in repr(rotated)
    assert got.hostname == "main.prv.example.com"
    assert rotated.hostname == "main.prv.example.com" and revoked.revoking is True
    assert deleted.deleted is True
    assert rec.requests[1].url.path == f"{API}/apps/app_1/previews"
    assert json.loads(rec.requests[1].content) == {
        "ref": "main",
        "refType": "branch",
        "ttlSeconds": 3600,
    }
    assert rec.requests[5].url.params["confirm"] == "true"


def test_database_credentials_rotate_external_access_and_links():
    creds = {
        "engine": "postgres",
        "engineVersion": "17",
        "credentialVersion": 1,
        "password": "s3cret-password",
        "url": "postgresql://u:s3cret-password@host:5432/db",
        "connectionString": "postgresql://u:s3cret-password@host:5432/db",
        "internal": {"host": "host", "port": 5432, "database": "db", "user": "u"},
        "external": {"enabled": False, "allowlist": []},
    }
    link = {
        "id": "lnk_1",
        "databaseAppId": "db_1",
        "targetAppId": "app_1",
        "targetAppName": "api",
        "envKey": "DATABASE_URL",
        "credentialVersion": 1,
        "createdAt": "2026-12-29T09:00:00.000Z",
        "updatedAt": "2026-12-29T09:00:00.000Z",
    }
    client, rec = make_client(
        json_response(200, creds),
        json_response(202, {"jobId": "dp_1", "credentialVersion": 2, "linkedAppsUpdated": 1}),
        json_response(
            202, {"enabled": True, "allowlist": ["203.0.113.0/24"], "external": {"enabled": True}}
        ),
        json_response(200, {"enabled": False, "allowlist": []}),
        json_response(200, {"items": [link], "nextCursor": None}),
        json_response(201, {"link": link, "appliesOn": "next_deploy", "redeployJobId": None}),
        json_response(200, {"deleted": True, "id": "lnk_1"}),
    )

    revealed = client.databases.credentials("db_1")
    rotated = client.databases.rotate_password("db_1", confirm=True, idempotency_key="r1")
    enabled = client.databases.enable_external_access(
        "db_1", allowlist=["203.0.113.0/24"], confirm="db"
    )
    disabled = client.databases.disable_external_access("db_1", confirm=True)
    links = client.databases.list_links("db_1")
    created = client.databases.create_link("db_1", target_app_id="app_1", env_key="DATABASE_URL")
    removed = client.databases.delete_link("db_1", "lnk_1")

    assert isinstance(revealed, DatabaseCredentials) and revealed.engine == "postgres"
    assert "s3cret-password" not in repr(revealed)
    assert rotated.credential_version == 2 and enabled.enabled is True
    assert disabled.enabled is False and links[0].env_key == "DATABASE_URL"
    assert created.applies_on == "next_deploy" and removed.id == "lnk_1"
    assert rec.requests[0].url.path == f"{API}/apps/db_1/credentials"
    assert json.loads(rec.requests[1].content) == {"confirm": True}
    assert json.loads(rec.requests[2].content) == {
        "enabled": True,
        "allowlist": ["203.0.113.0/24"],
        "confirm": "db",
    }
    assert json.loads(rec.requests[3].content) == {"confirm": True}
    assert rec.requests[2].method == "POST" and rec.requests[3].method == "DELETE"
    assert json.loads(rec.requests[5].content) == {"targetAppId": "app_1", "envKey": "DATABASE_URL"}


def test_access_token_maps_body_and_hides_token_in_repr():
    body = {
        "token": "eyJ.secret",
        "url": "https://gw.example.com/files",
        "expiresAt": "2026-12-29T10:05:00.000Z",
        "jti": "jti_1",
    }
    client, rec = make_client(json_response(201, body))

    token = client.apps.access_token(
        "app_1",
        ops=["files.read"],
        service="web",
        shell="bash",
        purpose="inspect logs",
        idempotency_key="tok1",
    )

    assert isinstance(token, AccessToken) and token.token == "eyJ.secret"
    assert "eyJ.secret" not in repr(token)
    assert rec.requests[0].url.path == f"{API}/apps/app_1/access-token"
    assert rec.requests[0].headers["idempotency-key"] == "tok1"
    assert json.loads(rec.requests[0].content) == {
        "ops": ["files.read"],
        "service": "web",
        "shell": "bash",
        "purpose": "inspect logs",
    }


def test_error_mapping_keeps_code_and_status():
    client, _ = make_client(
        json_response(
            403,
            {
                "error": "Key scope too narrow.",
                "code": "forbidden_key_scope",
                "requiredScope": "apps:write",
            },
        )
    )

    with pytest.raises(KrovaError) as caught:
        client.apps.create(name="api")

    assert caught.value.status == 403
    assert caught.value.code == "forbidden_key_scope"
    assert caught.value.body["requiredScope"] == "apps:write"


def test_apps_export_env_returns_a_names_only_template():
    exported = {
        "appId": "app_1",
        "format": "json",
        "content": '{\n  "API_TOKEN": ""\n}\n',
        "keys": [
            {
                "key": "API_TOKEN",
                "secret": True,
                "scope": "runtime",
                "updatedAt": "2026-12-29T09:00:00.000Z",
            }
        ],
    }
    client, rec = make_client(json_response(200, exported))

    result = client.apps.export_env("app_1", format="json")

    assert result.app_id == "app_1" and result.format == "json"
    assert result.keys[0].key == "API_TOKEN" and result.keys[0].secret is True
    assert result.content == exported["content"]
    assert rec.requests[0].url.path == f"{API}/apps/app_1/env/export"
    assert rec.requests[0].url.params["format"] == "json"


def test_app_preview_create_sends_commit_sha_and_env_overrides():
    preview = {
        "id": "prv_1",
        "baseAppId": "app_1",
        "ref": "42",
        "refType": "pr",
        "status": "ready",
        "hostname": "pr-42.example.com",
        "commitSha": "b" * 40,
        "pullRequestNumber": 42,
        "pullRequestUrl": "https://github.com/acme/app/pull/42",
        "title": "Add checkout",
    }
    client, rec = make_client(
        json_response(
            200,
            {
                "preview": preview,
                "link": "https://pr-42.example.com/?krova_token=x",
                "updated": True,
                "deploymentId": "dep_2",
            },
        ),
        json_response(
            200, {"items": [preview], "nextCursor": None, "limits": {"perApp": 3, "perSpace": 5}}
        ),
    )

    created = client.apps.create_preview(
        "app_1",
        ref="42",
        ref_type="pr",
        commit_sha="b" * 40,
        env={"set": {"FEATURE": "on"}, "secretFlags": {"FEATURE": False}},
    )
    listed = client.previews.list_app("app_1")

    assert created.updated is True and created.deployment_id == "dep_2"
    assert json.loads(rec.requests[0].content) == {
        "ref": "42",
        "refType": "pr",
        "commitSha": "b" * 40,
        "env": {"set": {"FEATURE": "on"}, "secretFlags": {"FEATURE": False}},
    }
    assert listed[0].pull_request_number == 42 and listed[0].title == "Add checkout"


def test_space_and_pricing_expose_the_documented_app_platform_fields():
    space = {
        "id": "spc_1",
        "name": "Apps",
        "tier": None,
        "createdAt": "2026-12-29T09:00:00.000Z",
        "plan": None,
        "apiKey": {"name": "ci", "expiresAt": None},
        "productMode": "app_platform",
        "cube": {
            "id": "cub_1",
            "state": "running",
            "sold": {"vcpus": 2, "ramMb": 4096, "diskGb": 40},
        },
    }
    pricing = {
        "currency": "USD",
        "rates": {"vcpuPerHour": 0.01, "ramGbPerHour": 0.002, "diskGbPerHour": 0.0002},
        "tiers": [],
        "plans": [],
        "pool": None,
        "cubeSizes": [],
        "note": "App platform",
        "appPlatform": {
            "plan": {
                "baseUsdMonth": 5,
                "included": {"vcpu": 1, "ramGb": 2, "diskGb": 10},
                "running": "24/7",
                "alwaysOn": True,
                "features": "all",
                "noFreePlan": True,
            },
            "overage": {
                "usageBasedScalingDefault": False,
                "vcpuPerHour": 0.0043,
                "ramGbPerHour": 0.0017,
                "diskGbPerHour": 0.0002,
                "carryForwardUsd": 0.5,
            },
            "formula": "$5 + ...",
            "prepay": {"months12": {}, "months24": {}},
            "promo": {
                "active": True,
                "cardRequired": True,
                "firstMonthOnly": True,
                "firstMonthUsd": 1,
                "onePerCustomer": True,
                "priceShownAtCheckout": True,
                "thenUsdMonth": 5,
            },
            "saveOffers": [],
            "ceilings": {"vcpu": 32, "ramGb": 128, "diskGb": 16384},
            "included": {"buildMinutes": 15, "buildsPerApp": 1, "buildsPerWorkspace": 3},
            "spendCap": {
                "defaultOverageUsd": 25,
                "minUsd": 0,
                "maxUsd": 1000,
                "alertsPct": [50, 80, 100],
                "stopNoticeHours": 24,
            },
            "autoScaling": {
                "bootCeilingVcpus": 16,
                "customerControl": "usage_based_scaling_switch_and_spend_cap_only",
                "diskShrinkEnabled": False,
                "diskShrinkNote": "disk only grows",
                "enabledByDefault": False,
                "noManualResize": True,
                "ramShrinkEnabled": False,
                "ramShrinkNote": "RAM does not shrink",
                "restartCopy": "automatic",
                "steps": {},
            },
            "ratesVersion": "v2",
        },
    }
    client, rec = make_client(json_response(200, space), json_response(200, pricing))

    got = client.get_space()
    card = client.catalog.pricing()

    assert got.product_mode.value == "app_platform"
    assert got.cube.id == "cub_1" and got.cube.sold.ram_mb == 4096
    assert card.app_platform.plan.base_usd_month == 5
    assert card.app_platform.overage.vcpu_per_hour == 0.0043
    assert card.app_platform.spend_cap.alerts_pct == [50, 80, 100]
    assert rec.requests[0].url.path == "/api/v1/space"
    assert rec.requests[1].url.path == "/api/v1/pricing"


def test_models_keep_unknown_fields_readable():
    raw = {**app_json(), "futureField": {"nested": 1}, "future_flag": True}
    client, _ = make_client(json_response(200, raw))

    app = client.apps.get("app_1")

    assert app.additional_properties["futureField"] == {"nested": 1}
    assert app.future_flag is True


def test_app_mounts_volumes_build_estimate_and_cache_purge():
    mount = {
        "id": "mnt_1",
        "appId": "app_1",
        "kind": "volume",
        "name": "data",
        "mountPath": "/data",
        "hostPath": None,
        "content": None,
        "readOnly": False,
        "sizeLimitMb": 1024,
        "backup": {"enabled": True, "lastRunAt": None, "policyId": "pol_1"},
        "createdAt": "2026-12-29T09:00:00.000Z",
        "updatedAt": "2026-12-29T09:00:00.000Z",
    }
    estimate = {
        "availableMb": 6144,
        "buildLease": {"vcpu": 4, "ramMb": 8192, "diskGb": 40},
        "detected": {"builder": "railpack", "framework": "node", "lockfileMb": 0.5},
        "estimateMb": 1800,
        "note": "Estimated from the lockfile.",
        "source": "table",
        "version": 1,
        "capState": {
            "appActive": 0,
            "workspaceActive": 1,
            "appLimit": 1,
            "workspaceLimit": 3,
            "cacheAvailable": True,
        },
    }
    client, rec = make_client(
        json_response(200, {"items": [mount], "nextCursor": None}),
        json_response(201, {"mount": mount}),
        json_response(200, {"mount": {**mount, "readOnly": True}}),
        json_response(200, {"deleted": True, "id": "mnt_1"}),
        json_response(200, {"items": [mount], "nextCursor": None}),
        json_response(200, estimate),
        json_response(202, {"appId": "app_1", "state": "purging", "jobId": "job_1"}),
        json_response(200, {"purged": False, "reason": "no_cache"}),
    )

    mounts = client.apps.list_mounts("app_1")
    added = client.apps.add_mount(
        "app_1",
        kind="volume",
        mount_path="/data",
        name="data",
        size_limit_mb=1024,
        revision=3,
        idempotency_key="m1",
    )
    updated = client.apps.update_mount("app_1", "mnt_1", read_only=True, idempotency_key="m2")
    removed = client.apps.delete_mount("app_1", "mnt_1", confirm=True, revision=4)
    volumes = client.apps.list_volumes("app_1")
    got_estimate = client.apps.build_estimate("app_1")
    purged = client.apps.purge_build_cache("app_1", idempotency_key="c1")
    no_cache = client.apps.purge_build_cache("app_1")

    assert isinstance(mounts[0], AppMount) and mounts[0].mount_path == "/data"
    assert mounts[0].backup.policy_id == "pol_1"
    assert added.id == "mnt_1" and updated.read_only is True
    assert removed.deleted is True and removed.id == "mnt_1"
    assert volumes[0].name == "data" and volumes[0].size_limit_mb == 1024
    assert isinstance(got_estimate, BuildEstimate)
    assert got_estimate.estimate_mb == 1800 and got_estimate.cap_state["cacheAvailable"] is True
    assert purged.state == "purging" and purged.job_id == "job_1"
    assert no_cache.purged is False and no_cache.reason == "no_cache"
    assert rec.requests[1].url.path == f"{API}/apps/app_1/mounts"
    assert rec.requests[1].headers["idempotency-key"] == "m1"
    assert json.loads(rec.requests[1].content) == {
        "kind": "volume",
        "mountPath": "/data",
        "name": "data",
        "sizeLimitMb": 1024,
        "revision": 3,
    }
    assert rec.requests[2].method == "PATCH"
    assert rec.requests[2].url.path == f"{API}/apps/app_1/mounts/mnt_1"
    assert json.loads(rec.requests[2].content) == {"readOnly": True}
    assert rec.requests[3].method == "DELETE"
    assert json.loads(rec.requests[3].content) == {"confirm": True, "revision": 4}
    assert rec.requests[4].url.path == f"{API}/apps/app_1/volumes"
    assert rec.requests[5].url.path == f"{API}/apps/app_1/build-estimate"
    assert rec.requests[6].url.path == f"{API}/apps/app_1/build-cache/purge"
    assert rec.requests[6].headers["idempotency-key"] == "c1"


def test_deployments_build_logs_page():
    page = {
        "deploymentId": "dp_1",
        "buildId": "bld_1",
        "stream": "build",
        "lines": [
            {"line": 1, "at": "2026-12-29T09:00:05.000Z", "text": "step 1/4"},
            {"line": 2, "at": "2026-12-29T09:00:06.000Z", "text": "done"},
        ],
        "truncated": False,
        "nextAfterLine": 2,
        "totalBytes": 14,
        "complete": True,
        "retentionHours": 720,
    }
    client, rec = make_client(json_response(200, page))

    logs = client.deployments.build_logs("dp_1", tail=50, after_line=1)

    assert isinstance(logs, BuildLogs) and logs.build_id == "bld_1"
    assert [line.text for line in logs.lines] == ["step 1/4", "done"]
    assert logs.next_after_line == 2 and logs.retention_hours == 720
    assert rec.requests[0].url.path == f"{API}/deployments/dp_1/build-logs"
    assert dict(rec.requests[0].url.params) == {"tail": "50", "afterLine": "1"}


def test_shared_space_env_get_set_and_unset():
    key = {
        "key": "SHARED",
        "scope": "both",
        "secret": True,
        "description": "Used by every app",
        "updatedAt": "2026-12-29T09:00:00.000Z",
    }
    env_body = {"spaceId": "spc_1", "keys": [key], "redeployRequired": True}
    update_body = {
        "spaceId": "spc_1",
        "applied": {"set": ["SHARED"], "unset": ["OLD"]},
        "keys": [key],
        "redeployRequired": True,
    }
    client, rec = make_client(
        json_response(200, env_body),
        json_response(200, update_body),
        json_response(200, update_body),
    )

    got = client.space_env.get()
    changed = client.space_env.set(
        set={"SHARED": "value"},
        unset=["OLD"],
        secret=True,
        secret_flags={"SHARED": False},
        scope="both",
        scope_flags={"SHARED": "build"},
        descriptions={"SHARED": "Used by every app"},
        idempotency_key="se1",
    )
    unset = client.space_env.unset("OLD")

    assert isinstance(got, SpaceEnvResponse) and got.space_id == "spc_1"
    assert got.keys[0].scope == "both" and got.keys[0].description == "Used by every app"
    assert got.redeploy_required is True
    assert changed.applied == {"set": ["SHARED"], "unset": ["OLD"]}
    assert unset.redeploy_required is True
    assert rec.requests[0].url.path == f"{API}/env"
    assert rec.requests[1].method == "PUT" and rec.requests[1].url.path == f"{API}/env"
    assert rec.requests[1].headers["idempotency-key"] == "se1"
    assert json.loads(rec.requests[1].content) == {
        "set": {"SHARED": "value"},
        "unset": ["OLD"],
        "secret": True,
        "secretFlags": {"SHARED": False},
        "scope": "both",
        "scopeFlags": {"SHARED": "build"},
        "descriptions": {"SHARED": "Used by every app"},
    }
    assert json.loads(rec.requests[2].content) == {"unset": ["OLD"]}


def test_app_backup_download_log_and_policy_run():
    download = {
        "url": "https://storage.example.com/backup?sig=1",
        "expiresAt": "2026-12-29T10:00:00.000Z",
        "filename": "api-20261229.tar.gz",
        "sizeBytes": 4096,
        "destinationKind": "platform",
    }
    log = {
        "backupId": "bak_1",
        "lines": [
            {
                "sequence": 1,
                "level": "info",
                "message": "Backup completed",
                "createdAt": "2026-12-29T09:00:05.000Z",
            }
        ],
    }
    queued = {"backupId": "bak_2", "id": "bak_2", "status": "queued"}
    client, rec = make_client(
        json_response(200, download),
        json_response(200, log),
        json_response(202, queued),
    )

    link = client.backups.download_for_app("app_1", "bak_1")
    lines = client.backups.log_for_app("app_1", "bak_1")
    run = client.apps.run_backup_policy("app_1", "pol_1", idempotency_key="rp1")

    assert isinstance(link, AppBackupDownload)
    assert link.filename == "api-20261229.tar.gz" and link.size_bytes == 4096
    assert isinstance(lines, AppBackupLog) and lines.lines[0].message == "Backup completed"
    assert run.id == "bak_2" and run.backup_id == "bak_2" and run.status == "queued"
    assert rec.requests[0].url.path == f"{API}/apps/app_1/backups/bak_1/download"
    assert rec.requests[1].url.path == f"{API}/apps/app_1/backups/bak_1/log"
    assert rec.requests[2].method == "POST"
    assert rec.requests[2].url.path == f"{API}/apps/app_1/backup-policies/pol_1/run"
    assert rec.requests[2].headers["idempotency-key"] == "rp1"
