# krova-python

The Python SDK for [Krova Cloud](https://krova.cloud). Create and manage Cubes, run commands in them and move files, from your own code or from an AI agent.

- Every public REST operation and option: Cubes, domains, TCP mappings, snapshots, backups and backup shares, webhooks, Cube imports, the catalog and your Space. A test keeps it that way.
- Cubes: create, get, list, update, rename, resize, set idle auto-stop, delete, power off, wake, restart, restore, set the SSH port, read SSH details and wait until running.
- Sandboxes: Cubes that delete themselves after a deadline, when stopped or when idle, with labels to find them again.
- Templates: keep a snapshot as a template and create new Cubes from it.
- Run commands and move files over the Cube's own SSH, with host keys checked on every connection. Watch output live, and start background processes that keep running after you disconnect.
- Tools for LangChain, CrewAI and the OpenAI Agents SDK, so an agent gets a Linux machine to work in.

Also in Node: [`@krovacloud/sdk`](https://www.npmjs.com/package/@krovacloud/sdk), [`@krovacloud/cli`](https://www.npmjs.com/package/@krovacloud/cli) and [`@krovacloud/mcp`](https://www.npmjs.com/package/@krovacloud/mcp). The REST API is documented at [krova.cloud/docs/api](https://krova.cloud/docs/api).

## Install

Python 3.11 or newer. The current release is `v0.3.1`.

```bash
pip install "krova @ git+https://github.com/krovacloud/krova-python@v0.3.1"
```

Or install the wheel attached to the release:

```bash
pip install "https://github.com/krovacloud/krova-python/releases/download/v0.3.1/krova-0.3.1-py3-none-any.whl"
```

Every release lists the SHA256 of its wheel and sdist in `SHA256SUMS`. The agent framework extras are in [Agent framework tools](#agent-framework-tools).

## Quickstart

Create an API key in your Space and export it with the Space id.

```bash
export KROVA_API_KEY=kro_...
export KROVA_SPACE_ID=...
```

```python
from krova import Krova

with Krova() as krova:
    cube = krova.cubes.create(
        name="agent-box",
        image="ubuntu-24.04",
        vcpu=2,
        ram_gb=4,
        disk_gb=40,
        ssh_public_key=open("id_ed25519.pub").read().strip(),
    )
    cube.wait_until_running(timeout=300)

    ssh = cube.ssh()
    print(f"ssh {ssh.user}@{ssh.host} -p {ssh.port}")

    cube.delete()
```

`Krova(api_key=None, space_id=None, base_url=None)` falls back to `KROVA_API_KEY` and `KROVA_SPACE_ID`. `base_url` is optional: it falls back to `KROVA_BASE_URL`, then to `https://krova.cloud`, and the resolved value is `krova.base_url`.

`image` is an id from the images catalog (`GET /api/v1/images`), for example `ubuntu-24.04` or `ubuntu-24.04-docker`. Pass exactly one of `image` and `snapshot_id`: see [Templates](#templates). `create` also takes `region`, `user_data` (a cloud-init script), `termination_protection`, `idle_timeout_minutes`, the [sandbox options](#sandboxes) and `idempotency_key`.

## Cubes

| Call | What it does |
| --- | --- |
| `krova.cubes.create(...)` | Create a Cube; it starts out `pending`. |
| `krova.cubes.get(id)` | Get one Cube. |
| `krova.cubes.list(labels=None)` | List every Cube in the Space, reading each page; `labels={"team": "ml"}` keeps only the Cubes that carry every pair. |
| `krova.cubes.list_page(page=None, limit=None, labels=None)` | One page (the API returns 10 by default, at most 100), as a `CubePage` with `cubes`, `page`, `limit`, `total` and `total_pages`. |
| `krova.cubes.update(id, **fields)` | Change any of `name`, `termination_protection`, `idle_timeout_minutes`, `delete_after`, `sandbox`, `labels`, `delete_when_stopped`, `idle_action`, `auto_snapshots` and `backup_on_delete`; only what you pass is sent, and `None` clears the nullable ones. |
| `krova.cubes.rename(id, name)` | Rename the Cube and return it. |
| `krova.cubes.resize(id, vcpu=..., ram_gb=..., disk_gb=...)` | Queue a resize of the sizes you pass. Returns the queued job: `job_id`, `is_live`, `requires_restart`, `previous` and `requested`. |
| `krova.cubes.set_idle_timeout(id, minutes)` | Set the idle auto-stop timeout (10 to 10080 minutes), or pass `None` to turn it off. |
| `krova.cubes.set_delete_after(id, minutes)` | Set the deletion deadline (5 to 43200 minutes from now), or pass `None` to remove it. Calling it again is the keep-alive. |
| `krova.cubes.set_sandbox(id, on)` | Turn the sandbox shortcut on or off. |
| `krova.cubes.set_labels(id, labels)` | Replace the Cube's labels; `{}` clears them. |
| `krova.cubes.set_termination_protection(id, on)` | Turn termination protection on or off. While it is on, deleting the Cube raises status 409. |
| `krova.cubes.ssh(id)` | Read the Cube's SSH host, port, user and host keys. |
| `krova.cubes.set_ssh_port(id, cube_port)` | Set the port inside the Cube that SSH forwards to (default 22). This is not the host port you connect to. |
| `krova.cubes.connect(id, private_key=...)` | Open an SSH connection to run commands and move files. |
| `krova.cubes.power_off(id)` | Power the Cube off. |
| `krova.cubes.wake(id)` | Start a stopped Cube. |
| `krova.cubes.restart(id)` | Cold-restart a running Cube, which also picks up the host's current kernel. Returns the job id. |
| `krova.cubes.restore(id, snapshot_id)` | Restore the Cube from one of its snapshots. |
| `krova.cubes.delete(id)` | Delete the Cube. |

A `Cube` has `id`, `name`, `state`, `public_ipv4`, `ssh_user`, `idle_timeout_minutes`, `last_active_at` and the sandbox fields `sandbox`, `delete_after`, `delete_at`, `delete_when_stopped`, `idle_action`, `auto_snapshots`, `backup_on_delete` and `labels`, and the same actions as methods: `cube.refresh()`, `cube.update(...)`, `cube.rename(name)`, `cube.resize(...)`, `cube.set_idle_timeout(minutes)`, `cube.set_delete_after(minutes)`, `cube.set_sandbox(on)`, `cube.set_labels(labels)`, `cube.set_termination_protection(on)`, `cube.ssh()`, `cube.set_ssh_port(port)`, `cube.connect(...)`, `cube.power_off()`, `cube.wake()`, `cube.restart()`, `cube.restore(snapshot_id)`, `cube.delete()` and `cube.wait_until_running(timeout=300)`.

The SDK covers every public operation of the [REST API](https://krova.cloud/docs/api), with every option as a keyword argument, and the SSH session into Cubes and the agent tools built on it. `tests/test_parity.py` checks `openapi.json` against `parity.json`, which maps each operation and each field to a Python method and keyword, so a new API option cannot ship without one. The one part of the API the SDK leaves out is the device login flow behind `krova login`, because you already hold an API key. The models the calls return are importable from `krova.models`.

| Resource | Calls |
| --- | --- |
| `krova.domains` | `list`, `create`, `update`, `records`, `delete` |
| `krova.tcp_mappings` | `list`, `create`, `delete` |
| `krova.snapshots` | `list`, `create`, `set_template`, `delete`, `restore` |
| `krova.templates` | `list`, `delete` |
| `krova.backups` | `list`, `get`, `download`, `share` |
| `krova.backup_shares` | `list`, `accept`, `decline`, `cancel` |
| `krova.imports` | `check_config`, `initiate`, `upload_parts`, `complete`, `get`, `cancel` |
| `krova.webhooks` | `list`, `get`, `create`, `delete`, `deliveries` |
| `krova.catalog` | `regions`, `images`, `pricing` |
| `krova.get_space()` | The Space your API key belongs to |

Every call that creates something takes an `idempotency_key` where the API supports one (Cubes, resizes, domains, TCP mappings, snapshots and backup shares), so a retry returns the original instead of making a second one.

Idle auto-stop powers a Cube off after the number of idle minutes you set, and keeps its disk. Set it when you create the Cube (`idle_timeout_minutes=30`) or any time after with `set_idle_timeout`. A resize only changes the sizes you pass; the Cube keeps its current size until the queued job finishes, and disk can only grow.

## Sandboxes

A sandbox is a Cube that deletes itself, for a CI run, a code-execution step or an agent's scratch machine. Pass `sandbox=True` and the Cube deletes itself after 24 hours, with automatic snapshots and the backup kept on delete off.

```python
cube = krova.cubes.create(
    name="ci-run-42",
    image="ubuntu-24.04",
    vcpu=2,
    ram_gb=4,
    disk_gb=20,
    ssh_public_key=public_key,
    sandbox=True,
    delete_after=120,  # whole minutes, 5 to 43200: replaces the 24-hour default
    labels={"team": "ml", "ci": "run-42"},
)
print(cube.delete_at)  # when Krova deletes it

cube.set_delete_after(120)  # keep it alive: a new deadline 120 minutes from now
cube.set_delete_after(None)  # remove the deadline
cube.set_sandbox(False)  # make it permanent, with snapshots and the delete backup back on

for box in krova.cubes.list(labels={"ci": "run-42"}):
    box.delete()
```

The options on `create`. Each one you leave out takes the API's default.

| Option | What it does |
| --- | --- |
| `sandbox` | The shortcut above. Anything else you pass wins over it, but a sandbox must still delete itself: keep the 24-hour deadline, or pass `delete_when_stopped=True` or `idle_action="delete"` in its place. |
| `delete_after` | Delete the Cube this many whole minutes from now, 5 to 43200 (30 days). The response carries the deadline as `cube.delete_at`. |
| `delete_when_stopped` | Delete the Cube when it stops, instead of keeping it stopped. |
| `idle_action` | `"stop"` (the default) or `"delete"` when the Cube has been idle for `idle_timeout_minutes`. `"delete"` needs `idle_timeout_minutes`. |
| `auto_snapshots` | Automatic snapshots on your plan's schedule. Defaults to true. |
| `backup_on_delete` | Keep a backup of the Cube when Krova deletes it for you. Defaults to true. Backups are billed by stored size. |
| `labels` | Key/value pairs, up to 32 per Cube. Keys use lowercase letters, digits, dots, underscores and hyphens, up to 63 characters, and can't start with `krova.`. |

`cube.sandbox` is true when the Cube will delete itself in any of these ways, so it says nothing about snapshots or the delete backup: read `auto_snapshots` and `backup_on_delete`. `delete_after` is the number of minutes the deadline was set to and does not count down; `delete_at` is the deadline. A Cube that is resizing, moving or taking a snapshot at the deadline is deleted once it finishes.

A Cube with `termination_protection` can't have an auto-delete: the API answers 400, and a PATCH that sets a deadline on a protected Cube fails the same way. `set_sandbox(True)` and a repeated `set_delete_after` move the deadline every time, and `set_sandbox(True)` also turns snapshots and the delete backup off again. `set_labels` replaces every label, so send the pairs you want to keep. A sandbox option on a Cube that is already being deleted raises status 409. `list(labels=...)` raises status 503 while Krova is still applying an update that adds labels; it never returns the unfiltered list, so try again in a minute.

After create, `cubes.update(id, ...)` changes any of these, and `set_delete_after`, `set_sandbox` and `set_labels` are shortcuts for the common ones. For example, `krova.cubes.update(cube.id, delete_when_stopped=True, backup_on_delete=False)`.

## Templates

A template is a snapshot you keep to start new Cubes from. Mark a snapshot as one, then create Cubes from it with `snapshot_id` in place of `image`.

```python
snapshot = krova.snapshots.create(cube.id, name="golden")
# wait until its status is "completed"
krova.snapshots.set_template(cube.id, snapshot.id, True)  # False clears the mark

fork = krova.cubes.create(
    name="worker-1",
    snapshot_id=snapshot.id,  # the new Cube takes the snapshot's image
    vcpu=2,
    ram_gb=4,
    disk_gb=40,  # optional here: it defaults to the source Cube's disk, and can't be smaller
    ssh_public_key=public_key,
)

for template in krova.templates.list():
    print(template.id, template.name, template.source_cube_id)
krova.templates.delete(template)  # or delete(snapshot.id, source_cube_id=cube.id)
```

A template is a snapshot with `is_template` true, so retention and automatic pruning never remove it. Deleting the source Cube deletes its templates. The snapshot must be `completed` and in the same Space. Creating from one needs the same permission as any create, plus access to the snapshot's source Cube. `image` and `snapshot_id` together raise `ValueError` before anything is sent, and so does passing neither, or leaving out `disk_gb` without a `snapshot_id`; `idempotency_key` works as on any create. There is no template-only delete route: `templates.delete` calls the snapshot delete (`DELETE /cubes/{cubeId}/snapshots/{snapshotId}`), so it needs the template's `source_cube_id`, which a template from `templates.list()` carries. `templates.list()` returns every template in the Space, newest first, and the API does not page it.

## Domains, ports, snapshots and the rest

Everything below takes the Cube id first where it belongs to a Cube. A failed call raises `KrovaError`, see [Errors](#errors).

Domains. `create` returns the domain and the DNS records you must publish. Every setting is optional and is a keyword on both `create` and `update`: `security_headers_mode`, `response_header_timeout_secs`, `response_header_overrides`, `request_header_overrides`, `max_request_body_mb`, `cors_config`, `origin_scheme`, `proxy_protocol`, `confirm_mixed_proxy_protocol`, `response_compression`, `ip_allow_list`, `ip_deny_list`, `basic_auth_user` and `basic_auth_password`. `None` clears the nullable ones.

```python
created = krova.domains.create(cube.id, domain="app.example.com", port=3000, response_compression=True)
for record in created.records:
    print(record.type_.value, record.host, record.value)

krova.domains.update(
    cube.id,
    created.domain.id,
    ip_allow_list=["203.0.113.0/24"],
    cors_config={"allowedOrigins": ["https://example.com"]},
)
print(krova.domains.records(cube.id, created.domain.id).summary.complete)  # is the DNS published?
krova.domains.delete(cube.id, created.domain.id)
```

TCP mappings and snapshots:

```python
mapping = krova.tcp_mappings.create(cube.id, cube_port=5432, label="db", whitelisted_ips=["203.0.113.7"])
print(mapping.host_port)  # the port Krova allocated on the host

snapshot = krova.snapshots.create(cube.id, name="before-upgrade", idempotency_key="upgrade-1")
krova.snapshots.restore(cube.id, snapshot.id)  # or cube.restore(snapshot.id)
```

Backups, and copies of them in other Spaces. Backup calls need the Backups permissions on the API key's member.

```python
for backup in krova.backups.list():
    print(backup.id, backup.original_cube_name, backup.status.value)

download = krova.backups.download(backup.id)  # a short-lived URL: fetch it without your API key
share = krova.backups.share(backup.id, destination_space_id="spc_other")  # the other Space accepts it
incoming = krova.backup_shares.list().incoming  # in the other Space: krova.backup_shares.accept(id)
```

Webhooks. The signing secret comes back once, on create.

```python
created = krova.webhooks.create(
    url="https://example.com/hooks/krova",
    events=["cube.running", "cube.deleted"],
    description="CI",
)
print(created.secret)  # store it now: it is not returned again
for delivery in krova.webhooks.deliveries(created.webhook.id, limit=20):
    print(delivery.event, delivery.status.value, delivery.response_status)
```

Importing a `.cube` archive. `check_config` checks the size and image against what the API accepts, before you upload. `upload_parts` sends the file to the upload URLs, four parts at a time and without your API key, and `complete` takes the size and image the archive's manifest holds. The upload URLs expire after an hour, and a failed upload cancels the import so nothing half-uploaded stays behind. A refused `complete` does not: the import stays open for you to fix the cause and call `complete` again, and the server clears stale imports.

```python
import os

krova.imports.check_config(vcpus=2, ram_mb=2048, disk_limit_gb=20, image_id="ubuntu-24.04")
started = krova.imports.initiate(
    name="legacy-box",
    file_size_bytes=os.path.getsize("legacy.cube"),
    ssh_public_key=public_key,
)
parts = krova.imports.upload_parts(started, "legacy.cube")
done = krova.imports.complete(
    started.import_id,
    parts=parts,
    vcpus=2,
    ram_mb=2048,
    disk_limit_gb=20,
    image_id="ubuntu-24.04",
)
print(krova.imports.get(started.import_id).status.value, done.cube_id)
```

Catalog and Space:

```python
print([region.slug for region in krova.catalog.regions()])
print([image.id for image in krova.catalog.images()])
print(krova.catalog.pricing().rates.vcpu_per_hour)
print(krova.get_space().name)
```

## Run commands and move files

Commands and files go over the Cube's own SSH, with the private key that matches the `ssh_public_key` you gave the Cube.

```python
with krova.cubes.connect(cube.id, private_key=open("id_ed25519").read()) as shell:
    result = shell.run(["git", "status"], cwd="/srv/app", env={"CI": "1"}, timeout=60)
    print(result.exit_code, result.stdout, result.stderr)

    shell.files.write("/srv/app/.env", "MODE=prod\n")
    data = shell.files.read("/srv/app/.env")
    shell.files.upload("build.tar.gz", "/tmp/build.tar.gz")
    shell.files.download("/var/log/app.log", "app.log")
```

`cube.connect(...)` does the same. `private_key` is an OpenSSH or PEM string (Ed25519, ECDSA or RSA) or a `paramiko.PKey`; add `passphrase=` for an encrypted key. Your SSH agent and `~/.ssh` are not used.

`run` takes a string, which the remote shell runs as written, or a list, where each item is quoted as one argument. `cwd` and `env` values are quoted for you, and env names must match `[A-Za-z_][A-Za-z0-9_]*`. A non-zero exit code comes back in `RunResult.exit_code` and does not raise; `RunTimeoutError` is raised when `timeout` runs out. File paths go to SFTP as written, with no `~` expansion.

The Cube's host keys come from the API and are checked on every connection. If the server presents any other key, or the API has no keys for the Cube yet because it is still booting, `HostKeyMismatchError` is raised and nothing is sent. Pass `host_keys=[...]` to use keys you already hold.

### Live output

`run` takes `on_stdout` and `on_stderr`. Each gets the output as `str` pieces while the command runs, and `run` still returns everything at the end. The callbacks run on a reader thread, one per stream, so keep them short and thread-safe. A character split across two pieces is held back until it is whole. If a callback raises, the command is cut off and the exception comes out of `run`.

```python
result = shell.run("make -j4", cwd="/srv/app", on_stdout=print, on_stderr=print)
```

`spawn` starts a command and returns at once with a handle. It takes the same `command`, `cwd` and `env` as `run`. Unlike `run`, stdin stays open until you close it.

```python
proc = shell.spawn(["python", "-u", "train.py"], cwd="/srv/app")
for line in proc.stdout:  # str pieces as they arrive; proc.stderr works the same
    print(line, end="")
proc.write("stop\n")  # to stdin; a str is sent as UTF-8
proc.close_stdin()
proc.kill()  # "TERM" by default; "KILL", "INT" and so on by name
status = proc.wait(timeout=30)  # ExitStatus(exit_code=..., signal=...)
```

Read `stdout` and `stderr` from separate threads when you need both live; output you do not read waits in memory. `proc.stdout.iter_bytes()` gives raw `bytes` for output that is not text. `wait` raises `RunTimeoutError` after `timeout` and the process keeps running. `signal` is the name of the signal that ended the process (`"TERM"`), and `exit_code` is -1 then. `kill` takes the signal names the SSH protocol defines (ABRT, ALRM, FPE, HUP, ILL, INT, KILL, PIPE, QUIT, SEGV, TERM, USR1 and USR2) and sends the SSH `signal` request, which OpenSSH 7.9 and newer honors for a limited set of signals (the OpenSSH 7.9 release notes), and not for a session that runs a forced command; it reaches the shell that started the command, so use `shell.processes` for something you need to stop with everything it started. A spawned process lives only as long as the SSH connection, and `proc.close()` (or leaving a `with` block) cuts it off.

### Background processes

`shell.processes` starts commands that keep running after your connection ends, so a long job survives a dropped network or a restarted script. Each runs under `setsid nohup`, in its own process group, with its output in files under `~/.krova/proc/<id>/` on the Cube (a directory only your user can open): `out`, `err`, `pid` and `exit`, plus `name`, `signal` and the exit webhook's `hook`, `hook.url` and `hook.log` when you use them.

```python
job = shell.processes.start(["./nightly.sh"], name="nightly", cwd="/srv/app", env={"MODE": "full"})
print(job.id, job.pid)

# later, from this connection or a new one
for p in shell.processes.list():  # id, name, pid, running, exit_code, started_at (UTC)
    print(p.id, p.name, p.running, p.exit_code)

chunk = shell.processes.logs(job.id)  # stream="err" for stderr
print(chunk.text)
more = shell.processes.logs(job.id, offset=chunk.offset)  # only what is new since then
for piece in shell.processes.logs(job.id, offset=more.offset, follow=True):
    print(piece.text, end="")  # until the process ends

shell.processes.wait(job.id, timeout=600)  # ProcessInfo with exit_code
shell.processes.kill(job.id, "TERM")  # the whole process group; exit code 143
shell.processes.remove(job.id)  # deletes the logs; refused while it runs
```

The SDK makes the id, `p` and 12 hex digits: any other id raises `ValueError` before a command is sent. Every argument reaches the Cube's shell quoted. A saved pid is not trusted: after a Cube restart the number can belong to another process, so a process counts as running only when the pid is a whole number above 1 and `/proc/<pid>/cmdline` holds the process's own directory; otherwise it reads as ended and `kill` signals nothing. The SDK also refuses to follow `~/.krova`, `~/.krova/proc` or a process directory that is a symlink. The command runs under the umask your login gave it. `logs` reads by byte offset, so a client that dropped resumes from the last `LogChunk.offset`; `follow=True` polls the Cube four times a second and stops once the process has ended and its output is read. `kill` with `TERM`, `ABRT`, `ALRM`, `FPE`, `ILL`, `PIPE`, `SEGV`, `USR1` or `USR2` signals the process group while the wrapper that records the exit ignores that signal, so only your command ends: the exit code is 128 plus the signal number (143 for `TERM`) and the webhook names the signal. A command that handles the signal keeps running, stays `running`, and sends no webhook. This holds for shell scripts too: the shell that runs your command is told to survive `USR1`, `USR2`, `ALRM`, `PIPE`, `ABRT`, `FPE`, `ILL` and `SEGV` (a program with its own handler still gets the signal), and `TERM` and `INT` make it exit once the program it is waiting for has ended. So a shell script stops after its current step on `TERM` (exit code 143, the remaining steps do not run), a program that handles `TERM` gracefully is waited for and its own exit code is reported, and one that ignores `TERM` keeps running and keeps being tracked until you `kill` it with `KILL` (137). Only `KILL` ends the wrapper as well, so that call writes the exit code 137 and sends the webhook itself. A process killed from outside the SDK with `KILL` leaves no exit code (`exit_code` is `None`, `running` is false). A background process gets no stdin and ignores `HUP`, `INT` and `QUIT`; stop it with `kill`. While a process runs, `logs` holds back a UTF-8 character cut off at the end of the output, so `text` never splits one (a truncated character is returned once the process has ended). `wait(timeout=)` also limits each call it makes to the Cube. A process directory with no pid file yet and under 60 seconds old is a process that is still starting: `list` and `get` show it as running with `pid` set to `None`, `remove` refuses it, and `kill` raises `ProcessError` until the pid appears. After 60 seconds without a pid it reads as ended and can be removed. A call on an id that is gone raises `ProcessError`, as does `remove` on a running process. This needs `setsid`, `nohup`, `base64` and `stat` in the Cube; Ubuntu and Debian include them. It was tested against OpenSSH and `sh` in a Debian container, not yet against a live Krova Cube.

### Exit webhook and waiting for a port

`start(on_exit=ExitHook(url, secret=None))` makes the Cube send one HTTPS POST when the process exits, so you do not have to poll. `start(wait_for_port=PortWait(port))` returns only once something listens on a port inside the Cube.

```python
from krova import ExitHook, PortWait, PortWaitTimeout

job = shell.processes.start(
    ["./nightly.sh"],
    name="nightly",
    on_exit=ExitHook(url="https://example.com/hooks/proc", secret="whsec_..."),
)
print(shell.processes.get(job.id).hook)  # HookState(delivered=True, status=200, attempts=1), or None

try:
    server = shell.processes.start(
        ["python3", "-m", "http.server", "8000"],
        wait_for_port=PortWait(port=8000, timeout=30),  # or just wait_for_port=8000
    )
except PortWaitTimeout as error:
    print(error.exited, error.exit_code, error.stderr)  # why, and the last 4 KB of stderr

shell.processes.wait_for_port(5432, timeout=60)  # for a process started elsewhere
```

The webhook body is JSON: `{"type": "process.exited", "processId", "name", "exitCode", "signal", "startedAt", "exitedAt", "cubeHostname"}`, with `startedAt` and `exitedAt` as UTC `YYYY-MM-DDTHH:MM:SSZ`, `name` and `signal` `null` when there are none, and `signal` set to the signal `processes.kill` was asked to send (the one requested, not proof that it ended the process: a command that handles it and exits later by itself gets `null`). It is sent after `exit` is written. The headers are `Content-Type: application/json`, `X-Krova-Event: process.exited` and `X-Krova-Delivery: <process id>`. With a `secret` the request is signed exactly like Krova's own webhooks, so the [`@krovacloud/webhook`](https://www.npmjs.com/package/@krovacloud/webhook) verifier accepts it: `X-Krova-Signature: t=<unix seconds>,v1=<hex>`, where `v1` is the lowercase hex of `HMAC_SHA256(secret, "<t>." + body)`, and a receiver should reject a `t` more than 300 seconds old. The signature uses the Cube's clock, so keep it within 5 minutes of the receiver's, or the receiver will reject a correct signature as too old.

The Cube does the sending, from the wrapper that records the exit. It uses `curl` (run with `-q -g`, so no `~/.curlrc` and no URL globbing), else GNU `wget` (a `wget` whose `--version` does not say GNU Wget, such as BusyBox's, is skipped), else `python3`, and it signs with `sha256sum` and `od`, so nothing is installed. It makes up to 3 attempts, waiting 1 s then 5 s, with a 10 s timeout each (`wget` and `python3` also run under `timeout 12` when the Cube has `timeout`), treats anything but a 2xx as a failure, never follows a redirect, then gives up. With a `secret` and no `od`, `sha256sum` or `date` on the Cube it sends nothing and logs `attempt=1 tool=none status=- at=<epoch> reason=missing_<tool>` and then `gave_up`, which `hook` reads as `HookState(delivered=False, status=None, attempts=1)`. Only `https://` URLs are accepted, plus `http://` for `localhost` and `127.0.0.1`. The URL is read the way Node's `new URL` reads it and stored in that form, so `http://127.1/` is accepted as `http://127.0.0.1/`, exactly as in the Node SDK (a host with a percent escape or non-ASCII characters is refused here, where Node would decode it). The secret and the URL go in over stdin into mode 600 files (`hook` and `hook.url` in the process directory) and are never in a command line or in `ps`. When the sender is done, delivered or not, it deletes `hook` (the secret) and `hook.url`; `hook.log` stays. Every attempt is logged to `hook.log` as `attempt=<n> tool=<curl|wget|python3|none> status=<code or -> at=<epoch>` and a final `gave_up at=<epoch>`; `get` and `list` read it into `ProcessInfo.hook`, a `HookState(delivered, status, attempts)`, which is `None` for a process with no webhook. A URL that carries credentials (`https://user:pass@host/...`) raises `ValueError` before anything is sent, because `curl` would show them in `ps`; put a token in the path or query, or use the `secret`. `remove` raises `ProcessError` (the same type as for a running process; there is no separate `ProcessRunning`) while the webhook is still being delivered: the process has exited, `hook.log` shows neither a 2xx nor `gave_up`, and the exit is under two minutes old. After that, a delivery whose sender died no longer blocks it.

`wait_for_port` reads `/proc/net/tcp` and `/proc/net/tcp6` for a LISTEN entry every 250 ms inside one script on the Cube, so a wait is a single round trip however long it takes. `host` is `127.0.0.1` (also `localhost`) or another IPv4 address: a listener on all addresses counts for any host, and one bound to a different address does not. For `127.0.0.1` (and `localhost`) a listener bound to `::1` only also counts. Each part of `host` is a number from 0 to 255 without a leading zero. `PortWaitTimeout` has `port`, `timeout`, `process_id`, `exited`, `exit_code` and `stderr`. When `start` raises it for a timeout the process is still running, so `kill` it by `error.process_id`.

## Agent framework tools

Give an agent three tools bound to one open `CubeShell`: `krova_run(command, cwd=None, timeout=None)`, `krova_read_file(path)` and `krova_write_file(path, content)`. Commands run in the Cube, a Linux VM, over SSH, as the user you connected with, so give each agent a Cube of its own. Each tool returns text. `krova_run` returns the exit code, stdout and stderr, and an error comes back as text starting with `Error:` so the model can react. Stdout, stderr and a file read are each cut at 32 KB, and the result says when they were; pass `max_output_bytes=` to `krova_tools` to change it. You close the shell.

Each framework is an optional extra. `krova[crewai]` and `krova[openai-agents]` need different `openai` majors, so install only one of those two in an environment.

LangChain (`pip install "krova[langchain] @ git+https://github.com/krovacloud/krova-python@v0.3.1"`):

```python
from krova.integrations.langchain import krova_tools

with krova.cubes.connect(cube.id, private_key=key) as shell:
    tools = krova_tools(shell)  # list of BaseTool, for example model.bind_tools(tools)
```

CrewAI (`pip install "krova[crewai] @ git+https://github.com/krovacloud/krova-python@v0.3.1"`):

```python
from crewai import Agent
from krova.integrations.crewai import krova_tools

with krova.cubes.connect(cube.id, private_key=key) as shell:
    coder = Agent(role="Engineer", goal="Fix the build", backstory="...", tools=krova_tools(shell))
```

OpenAI Agents SDK (`pip install "krova[openai-agents] @ git+https://github.com/krovacloud/krova-python@v0.3.1"`):

```python
from agents import Agent, Runner
from krova.integrations.openai_agents import krova_tools

with krova.cubes.connect(cube.id, private_key=key) as shell:
    agent = Agent(name="Engineer", instructions="Fix the build.", tools=krova_tools(shell))
    result = Runner.run_sync(agent, "Run the tests in /srv/app")
```

## Errors

A failed call raises `krova.KrovaError` with `status`, `code`, `message`, `request_id` and `body` (the parsed JSON response, or `None`). `code` is set only when the API sends one, in an `X-Error-Code` header or in an `{"error": {"code": ...}}` body; most errors have no code. `request_id` is read from an `X-Request-Id` response header. The Krova API does not send that header today, so `request_id` is `None`. When you contact [support](https://krova.cloud/contact), give the `message`, `status`, the Cube id and the time of the call. Deleting a Cube with termination protection raises the error with status 409 and code `termination_protected`. An API key limited to one Cube gets 403 with code `forbidden_cube_scoped_key` on Space-wide calls such as `templates.list` and `snapshots.set_template`, and may still read its Space (`get_space`) and call the hosted MCP.

Status 429 means you hit a limit. Each API key may make 600 requests per minute. Each Space also has limits set by its plan, counted per Space and not per API key or per address. Starting and stopping Cubes share one per-minute limit of 10, 10, 30, 150 and 500 for the Free, Lite, Hobby, Scale and Fleet plans, and other changes (snapshots, resizing, domains, backups, webhooks and the like) have a separate per-minute limit of the same size. Creating a Cube, including importing, cloning and redeploying one, has a per-minute limit of 5, 10, 60, 300 and 600 for those plans and a per-month limit of 100 on Free, 1,000 on Lite, and no cap on Hobby, Scale and Fleet. Deleted Cubes count toward the create limits, so deleting a Cube does not free a slot.

Every 429 carries a `Retry-After` header with the seconds to wait, but `KrovaError` does not keep response headers. For a create over its limit, `message` names the plan and the allowance. On a plan that allows no new Cubes the header is left out, because waiting does not help. The SDK does not retry for you, so back off before you call again.

`wait_until_running` raises `WaitTimeoutError` on timeout and `CubeFailedError` if the Cube ends up in `error`, `deleted`, `stopped` or `stopping`. Both are `KrovaError` subclasses, as are `HostKeyMismatchError`, `PrivateKeyError`, `RunTimeoutError`, `ProcessError` and `PortWaitTimeout`.

## Development

```bash
uv sync
uv run ruff check .
uv run pytest
```

The framework adapter tests skip when their framework is not installed. To run one, sync with its extra, for example `uv sync --extra langchain && uv run pytest tests/test_integration_langchain.py`.

The HTTP layer in `krova/_generated/` is generated from `openapi.json` with a pinned `openapi-python-client`. Do not edit it by hand. To refresh it:

```bash
curl -fsSL https://krova.cloud/api/v1/openapi.json -o openapi.json
scripts/generate.sh
```

CI keeps three things in step. `scripts/check_openapi_drift.py` fails when `openapi.json` no longer matches the live spec (exit 1; exit 2 means it could not reach the spec, which is a warning and never a pass). A step regenerates `krova/_generated` and fails on any diff. `tests/test_parity.py` fails when an operation or option in `openapi.json` has no Python method or keyword in `parity.json`. When the snapshot is ahead of the live API, `openapi-pending.json` lists the spec pointers allowed to differ; empty it after the API deploys.

The hand-written API is `krova/client.py`, one module per resource (`cubes.py`, `domains.py`, `tcp_mappings.py`, `snapshots.py`, `templates.py`, `backups.py`, `imports.py`, `webhooks.py` and `catalog.py`), `krova/models.py`, `krova/shell.py`, `krova/processes.py` and `krova/errors.py`. The tests in `tests/test_live_exec.py` and `tests/test_processes.py` run real shell commands behind a local SSH server (`tests/exec_server.py`), and `tests/test_sshd.py` uses a real OpenSSH `sshd` when one is installed and skips otherwise; `setsid` is Linux only, so the process tests skip on macOS.

## Releasing

Bump `version` in `pyproject.toml` and in `uv.lock` (run `uv lock`), then merge. The release happens on its own, and nobody pushes a tag. After CI passes on the merge to `main`, the `Release` workflow reads `version` from `pyproject.toml`. If no `v<version>` tag or release exists, it builds the wheel and sdist and publishes a GitHub Release that creates the tag on the merge commit, with both files and a `SHA256SUMS` file attached. If the tag already exists, it does nothing, so a merge that leaves the version alone never releases and an existing tag is never moved. Versions look like `0.3.0`, or `0.3.0rc1` for a pre-release, which is published as a GitHub pre-release.

Pushing a tag by hand still works: a `vX.Y.Z` tag that matches `pyproject.toml` and has no release yet is released the same way. The release decision lives in `scripts/release_plan.py`, with tests in `tests/test_release_plan.py`.

## License

MIT, see [LICENSE](LICENSE).
