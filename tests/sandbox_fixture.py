"""A fake Krova API and a fake Cube's sshd in one, for the sandbox tests.

The API is an ``httpx.MockTransport`` handler behind a real ``Krova`` client: Cube list (with the
label filter), create, get, delete, wake, power-off and SSH info, all recording what they were
sent. The sshd is ``exec_server.ExecServer``, a real SSH protocol server that runs every command
with the local ``/bin/sh`` and ``HOME`` set to a temp folder, so a test can look at the files
``sandbox_up`` leaves there. Nothing here talks to the network beyond loopback.
"""

from __future__ import annotations

import base64
import json
import re
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import httpx
import paramiko
from exec_server import ExecServer
from test_cubes import cube_json

from krova import Krova

SPACE = "spc_1"
BASE = f"/api/v1/spaces/{SPACE}"

# When the fixture's Cubes and snapshots were made: one day before the test run starts, the same
# moment for all of them. It is relative to now because the template cache ignores a template
# older than its maximum age (14 days by default), so a fixed date would expire with time.
MADE_AT = (datetime.now(UTC) - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


@dataclass
class RecordedRequest:
    method: str
    url: str
    headers: dict[str, str]
    body: str


@dataclass
class SandboxFixture:
    client: Krova
    requests: list[RecordedRequest]
    cubes: dict[str, dict[str, Any]]
    server: ExecServer | None
    private_key: str
    public_key: str
    home: Path
    # How many GETs a new Cube answers "pending" for before it reports "running".
    boot_polls: int = 1
    # When set, the next create answers this status instead of making a Cube.
    fail_create_with: tuple[int, str] | None = None
    # The JSON body of that answer, when it is not just {"error": message}.
    fail_create_body: dict[str, Any] | None = None
    # What GET .../ssh answers: set by the real-sshd tests.
    ssh_answer: dict[str, Any] = field(default_factory=dict)
    # How many GET .../ssh calls answer an empty hostKeys list (keys not captured yet).
    ssh_empty_polls: int = 0
    # When set, every DELETE answers this status.
    fail_delete_with: tuple[int, str] | None = None
    # Called on every DELETE.
    on_delete: Callable[[], None] | None = None
    # Changes merged into the Cube the next create makes (a protected one, other labels).
    create_patch: dict[str, Any] = field(default_factory=dict)
    # Called with the Cube dict right after a create made it.
    on_create: Callable[[dict[str, Any]], None] | None = None
    # When set, the next create answers with the first response of this Cube's create and the
    # header Idempotency-Replayed, as the API does for a key it has seen.
    replay_next: str | None = None
    # When set, the answer to the next create made here carries Idempotency-Replayed, as the
    # answer to a retry of the same request does.
    mark_first_answer_replayed: bool = False
    # As the real API does (krova-cloud lib/api/idempotency.ts): a key is bound to the body of its
    # first request, and a second body under the same key is answered 422 with the code
    # idempotency_key_reused instead of being replayed. Switch it off to see a replay.
    fingerprint_keys: bool = True
    # Keys whose first request is still being processed: a create under one answers 409.
    in_flight_keys: set[str] = field(default_factory=set)
    # When set, every GET of one Cube answers this status.
    resume_refusal: tuple[int, dict[str, Any]] | None = None
    resume_ends: str = "running"
    fail_get_with: tuple[int, str] | None = None
    # When set, every PATCH (label update) answers this status.
    fail_patch_with: tuple[int, str] | None = None
    # Called with the Cube dict on every GET of one Cube.
    on_get: Callable[[dict[str, Any]], None] | None = None
    _snapshots: dict[str, dict[str, Any]] = field(default_factory=dict)
    # Snapshots per Cube, as the snapshot routes return them.
    snapshots_by_cube: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    _counter: int = 0
    _polls: dict[str, int] = field(default_factory=dict)
    _lock: threading.RLock = field(default_factory=threading.RLock)
    # Idempotency-Key to the first request it got: (Cube id, the body of the answer, the request
    # body). The API keeps it for 24 hours, even after the Cube is deleted, and answers with this
    # old snapshot.
    _replays: dict[str, tuple[str, dict[str, Any], dict[str, Any]]] = field(default_factory=dict)

    def owner_id(self, name: str, cube_id: str) -> str:
        """The sandbox-id label value ``sandbox_up`` gives this Cube, with this key."""
        from krova.sandbox.up import sandbox_owner_id

        return sandbox_owner_id(SPACE, name, self.private_key, cube_id)

    def add_own_cube(self, name: str, sandbox: str | None = None, **patch: Any) -> dict[str, Any]:
        """A Cube as ``sandbox_up`` leaves it: the labels sandbox and sandbox-id (bound to its
        id). ``sandbox`` is the sandbox name when it is not the Cube's name."""
        label_name = sandbox or name
        cube = self.add_cube(name, **patch)
        cube["labels"] = {
            "sandbox": label_name,
            "sandbox-id": self.owner_id(label_name, cube["id"]),
            **patch.get("labels", {}),
        }
        return cube

    @property
    def commands(self) -> list[str]:
        """Every exec command line the fake sshd received, in order."""
        return [] if self.server is None else self.server.interface.commands

    def refuse_ssh(self) -> None:
        """Make the fake sshd refuse every login."""
        assert self.server is not None
        self.server.interface.check_auth_publickey = lambda username, key: paramiko.AUTH_FAILED

    def add_cube(self, name: str, **patch: Any) -> dict[str, Any]:
        self._counter += 1
        cube = {
            "id": f"cube_{self._counter}",
            "name": name,
            "state": "running",
            "operation": None,
            "labels": {},
            "image": "ubuntu-24.04",
            "resources": {"vcpu": 2, "ramGb": 4, "diskGb": 20},
            "sshUser": "ubuntu",
            "lastError": None,
            "deleteAt": None,
            "terminationProtection": False,
            **patch,
        }
        self.cubes[cube["id"]] = cube
        return cube

    def add_snapshot(self, cube_id: str, **patch: Any) -> dict[str, Any]:
        """A completed snapshot of ``cube_id``, as the snapshot routes return it."""
        snapshots = self.snapshots_by_cube.setdefault(cube_id, [])
        snap = {
            "id": f"snap_{len(snapshots) + 1}",
            "cubeId": cube_id,
            "sourceCubeId": cube_id,
            "spaceId": SPACE,
            "name": "snap",
            "sizeBytes": 1024,
            "status": "complete",
            "kind": "manual",
            "isTemplate": False,
            "labels": {},
            "completedAt": MADE_AT,
            "createdAt": MADE_AT,
            **patch,
        }
        snapshots.append(snap)
        return snap

    def method_requests(self, method: str, suffix: str = "") -> list[RecordedRequest]:
        return [
            r for r in self.requests if r.method == method and urlparse(r.url).path.endswith(suffix)
        ]

    def close(self) -> None:
        self.client.close()
        if self.server is not None:
            self.server.close()


def _wire(cube: dict[str, Any]) -> dict[str, Any]:
    wire = {**cube_json(cube["state"], cube["id"]), **cube}
    wire["createdAt"] = cube.get("createdAt", MADE_AT)
    wire["updatedAt"] = wire["createdAt"]
    return wire


def start_sandbox_fixture(home: Path, *, real: dict[str, Any] | None = None) -> SandboxFixture:
    """Start the fixture. ``home`` is where the fake sshd keeps its HOME. With ``real`` (the
    answer a real sshd test gives for GET .../ssh and its keys) no fake sshd is started."""
    server = None
    if real is None:
        server = ExecServer(home)
        host_key = server.host_key
        ssh_answer = {
            "host": "127.0.0.1",
            "port": server.port,
            "user": "ubuntu",
            "hostKeys": [
                {"type": host_key.get_name(), "key": base64.b64encode(host_key.asbytes()).decode()}
            ],
        }
        private_key = server.client_text
    else:
        ssh_answer = real["ssh"]
        private_key = real["private_key"]
    public_key = ""
    fx = SandboxFixture(
        client=None,  # type: ignore[arg-type]
        requests=[],
        cubes={},
        server=server,
        private_key=private_key,
        public_key=public_key,
        home=home,
        ssh_answer=ssh_answer,
    )

    def send(status: int, payload: Any) -> httpx.Response:
        return httpx.Response(status, json=payload)

    def handler(request: httpx.Request) -> httpx.Response:
        fx.requests.append(
            RecordedRequest(
                method=request.method,
                url=str(request.url),
                headers=dict(request.headers),
                body=request.content.decode("utf-8", "replace"),
            )
        )
        url = urlparse(str(request.url))
        path = url.path
        if request.method == "GET" and path == f"{BASE}/cubes":
            wanted = [tuple(term.split("=", 1)) for term in parse_qs(url.query).get("label", [])]
            live = [c for c in fx.cubes.values() if all(c["labels"].get(k) == v for k, v in wanted)]
            return send(
                200,
                {
                    "cubes": [_wire(c) for c in live],
                    "pagination": {"page": 1, "limit": 100, "total": len(live), "totalPages": 1},
                },
            )
        if request.method == "POST" and path == f"{BASE}/cubes":
            if fx.fail_create_with is not None:
                status, message = fx.fail_create_with
                return send(status, fx.fail_create_body or {"error": message})
            body = json.loads(request.content)
            key = request.headers.get("idempotency-key")
            replay = fx._replays.get(key) if key is not None else None
            if key is not None and (key in fx.in_flight_keys or "*" in fx.in_flight_keys):
                return httpx.Response(
                    409,
                    json={
                        "error": "A request with this Idempotency-Key is already being processed."
                    },
                    headers={"Idempotency-Status": "in-progress"},
                )
            if replay is not None and fx.fingerprint_keys and replay[2] != body:
                return send(
                    422,
                    {
                        "error": "Idempotency-Key was already used for a different request",
                        "code": "idempotency_key_reused",
                    },
                )
            if fx.replay_next is not None:
                snapshot = fx._snapshots.get(fx.replay_next)
                replay = (fx.replay_next, snapshot or _wire(fx.cubes[fx.replay_next]), body)
                fx.replay_next = None
            if replay is not None:
                # The API replays the first response for the same key, even for a Cube that has
                # been deleted since (the key lives 24 hours): an old snapshot, not the Cube now.
                return httpx.Response(
                    201, json={"cube": replay[1]}, headers={"Idempotency-Replayed": "true"}
                )
            made = {
                "state": "pending",
                "labels": body.get("labels", {}),
                "image": body.get("image", "snapshot-image"),
                "resources": {"vcpu": 2, "ramGb": 4, "diskGb": 20, **body.get("resources", {})},
                **fx.create_patch,
            }
            cube = fx.add_cube(body["name"], **made)
            first = _wire(cube)
            fx._snapshots[cube["id"]] = first
            if key is not None:
                fx._replays[key] = (cube["id"], first, body)
            if fx.on_create is not None:
                fx.on_create(cube)
            if fx.mark_first_answer_replayed:
                fx.mark_first_answer_replayed = False
                return httpx.Response(
                    201, json={"cube": first}, headers={"Idempotency-Replayed": "true"}
                )
            return send(201, {"cube": first})
        if request.method == "GET" and path == f"{BASE}/templates":
            wanted = [tuple(term.split("=", 1)) for term in parse_qs(url.query).get("label", [])]
            found = [
                snap
                for group in fx.snapshots_by_cube.values()
                for snap in group
                if snap.get("isTemplate")
                and all(snap.get("labels", {}).get(k) == v for k, v in wanted)
            ]
            return send(
                200,
                {
                    "templates": found,
                    "pagination": {
                        "page": 1,
                        "limit": 100,
                        "total": len(found),
                        "totalPages": 1,
                    },
                },
            )
        snap_match = re.fullmatch(rf"{re.escape(BASE)}/cubes/([^/]+)/snapshots", path)
        if snap_match:
            cube_id = snap_match.group(1)
            if request.method == "POST":
                body = json.loads(request.content or b"{}")
                return send(201, {"snapshot": fx.add_snapshot(cube_id, name=body.get("name", ""))})
            if request.method == "GET":
                listed = fx.snapshots_by_cube.get(cube_id, [])
                return send(
                    200,
                    {
                        "snapshots": listed,
                        "pagination": {
                            "page": 1,
                            "limit": 100,
                            "total": len(listed),
                            "totalPages": 1,
                        },
                    },
                )
        snap_match = re.fullmatch(rf"{re.escape(BASE)}/cubes/([^/]+)/snapshots/([^/]+)", path)
        if snap_match and request.method == "PATCH":
            cube_id, snap_id = snap_match.groups()
            body = json.loads(request.content)
            snap = next(s for s in fx.snapshots_by_cube[cube_id] if s["id"] == snap_id)
            if "isTemplate" in body:
                snap["isTemplate"] = body["isTemplate"]
            if "labels" in body:
                snap["labels"] = body["labels"]
            return send(200, {"snapshot": snap})
        match = re.fullmatch(rf"{re.escape(BASE)}/cubes/([^/]+)(/[a-z-]+)?", path)
        cube = fx.cubes.get(match.group(1)) if match else None
        if match is None or cube is None:
            return send(404, {"error": "Cube not found"})
        sub = match.group(2)
        if request.method == "PATCH" and sub is None:
            if fx.fail_patch_with is not None:
                status, message = fx.fail_patch_with
                return send(status, {"error": message})
            patch = json.loads(request.content)
            if "labels" in patch:
                cube["labels"] = dict(patch["labels"])  # labels are replaced, not merged
            if "deleteAfter" in patch:
                minutes = patch["deleteAfter"]
                cube["deleteAt"] = None if minutes is None else "2026-12-07T00:00:00.000Z"
            return send(200, {"cube": _wire(cube)})
        if request.method == "GET" and sub is None:
            if fx.fail_get_with is not None:
                status, message = fx.fail_get_with
                return send(status, {"error": message})
            if cube["state"] == "pending":
                fx._polls[cube["id"]] = fx._polls.get(cube["id"], 0) + 1
                if fx._polls[cube["id"]] > fx.boot_polls:
                    cube["state"] = "running"
            if fx.on_get is not None:
                fx.on_get(cube)
            return send(200, {"cube": _wire(cube)})
        if request.method == "GET" and sub == "/ssh":
            answer = {**fx.ssh_answer, "user": fx.ssh_answer.get("user", cube["sshUser"])}
            if fx.ssh_empty_polls > 0:
                fx.ssh_empty_polls -= 1
                answer["hostKeys"] = []
            return send(200, answer)
        if request.method == "DELETE" and sub is None:
            if fx.on_delete is not None:
                fx.on_delete()
            if fx.fail_delete_with is not None:
                status, message = fx.fail_delete_with
                return send(status, {"error": message})
            cube["operation"] = "deleting"
            return send(200, {"success": True, "cube": _wire(cube)})
        if request.method == "POST" and sub == "/resume":
            if fx.resume_refusal is not None:
                status, payload = fx.resume_refusal
                return send(status, payload)
            # The API claims the Cube before it answers; the worker then ends it as resume_ends.
            cube["state"] = fx.resume_ends
            return send(200, {"success": True})
        if request.method == "POST" and sub == "/wake":
            cube["state"] = "running"
            return send(200, {"success": True})
        if request.method == "POST" and sub == "/power-off":
            cube["state"] = "stopped"
            return send(200, {"success": True})
        return send(404, {"error": "not found"})

    def locked(request: httpx.Request) -> httpx.Response:
        with fx._lock:  # tests may run two sandbox_up calls at once
            return handler(request)

    fx.client = Krova(api_key="kro_test_key", space_id=SPACE, transport=httpx.MockTransport(locked))
    return fx
