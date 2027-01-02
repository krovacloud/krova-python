# krova-python

The Python SDK for [Krova Cloud](https://krova.cloud). Create and manage Cubes, run commands in them and move files, from your own code or from an AI agent.

- Every public REST operation and option except the CLI device login, the app terminal/file and platform-update routes, six read-only routes and one deprecated alias (see [Apps (app platform)](#apps-app-platform)): Cubes, the Sandbox Pool, domains, preview links, TCP mappings, snapshots, backups and backup shares, webhooks, Cube imports, the catalog, your Space and the app platform. A test keeps it that way.
- Cubes: create, get, list, update, rename, resize, set idle auto-stop, delete, cancel and undo the cancel of a monthly Cube, move a Cube between billing kinds, power off, wake, pause, resume, restart, restore, set the SSH port, read SSH details and wait until running.
- The Sandbox Pool and monthly Cubes: read, buy and resize the pool, see its fixed sizes and a price preview, read its usage, and create a Cube with `billing="pool"` or `billing="monthly"`.
- Sandboxes: Cubes that delete themselves after a deadline, when stopped or when idle, with labels to find them again.
- A sandbox from a `krova.yaml` spec: `Sandbox.create`, `sandbox_up`, `sandbox_down` and `sandbox_status` bring up a ready Cube with env vars and secrets, the same file format as the Node SDK.
- Templates: keep a snapshot as a template and create new Cubes from it.
- Run commands and move files over the Cube's own SSH, with host keys checked on every connection. Watch output live, and start background processes that keep running after you disconnect.
- Tools for LangChain, CrewAI and the OpenAI Agents SDK, so an agent gets a Linux machine to work in.
- Retries on 429 and 503, an SSH keepalive, and a verifier for the `X-Krova-Signature` header of your webhooks.

Also in Node: [`@krovacloud/sdk`](https://www.npmjs.com/package/@krovacloud/sdk), [`@krovacloud/cli`](https://www.npmjs.com/package/@krovacloud/cli) and [`@krovacloud/mcp`](https://www.npmjs.com/package/@krovacloud/mcp). The REST API is documented at [krova.cloud/docs/api](https://krova.cloud/docs/api).

## Install

Python 3.11 or newer. Every merge that changes the package publishes a new release, so this README names no version: the [latest release](https://github.com/krovacloud/krova-python/releases/latest) is the one to install, and its notes list what changed. In the commands below, replace `<version>` with that release's number, without the `v`. Since 0.7.0, `wait_until_running` raises `CubeFailedError` at once for a paused Cube instead of polling until the timeout. Since 1.0.0 the Cube model has no `cost_per_hour` and the plan limits model has no `max_concurrent_cubes`, because the API dropped both with the Sandbox Pool (see [Billing](#billing-the-sandbox-pool-and-monthly-cubes)); if a server still sends one, it stays readable in `cube.data.additional_properties["costPerHour"]` and `limits.additional_properties["maxConcurrentCubes"]`. A field the SDK does not know is kept the same way, and a value of an enum that the SDK does not list (a new Cube `state` or `billing` kind, say) is read as the text the API sent instead of raising, so a new value on the server does not break `cubes.list`.

Install the wheel attached to the release. It reports the release's own version:

```bash
pip install "https://github.com/krovacloud/krova-python/releases/download/v<version>/krova-<version>-py3-none-any.whl"
```

Or install from the tag's source:

```bash
pip install "krova @ git+https://github.com/krovacloud/krova-python@v<version>"
```

This builds from `pyproject.toml` at that commit, where `version` is only a floor (see [Releasing](#releasing)), so pip reports the floor version and not the release's. A requirement such as `krova>=0.7.2` in another package reads that floor too. Prefer the wheel when the version matters.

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

`Krova(api_key=None, space_id=None, base_url=None)` falls back to `KROVA_API_KEY` and `KROVA_SPACE_ID`. `base_url` is optional: it falls back to `KROVA_BASE_URL`, then to `https://krova.cloud`, and the resolved value is `krova.base_url`. It must be `https`, or `http` only for a loopback host (`localhost`, `127.0.0.1`, `::1`), because the API key travels in every request; `allow_insecure_base_url=True` permits `http` anywhere for a local test server. `auth_scheme="bearer"` sends the key as `Authorization: Bearer <key>` instead of the default `X-API-KEY` header, for a gateway that expects it.

`image` is an id from the images catalog (`GET /api/v1/images`), for example `ubuntu-24.04` or `ubuntu-24.04-docker`. Pass exactly one of `image` and `snapshot_id`: see [Templates](#templates). `create` also takes `region` (omit it or pass `auto` to let Krova choose any region with capacity), `user_data` (a cloud-init script), `termination_protection`, `idle_timeout_minutes`, the [sandbox options](#sandboxes), `billing` (see [Billing](#billing-the-sandbox-pool-and-monthly-cubes)) and `idempotency_key`. Which billing kind the Cube gets, and so whether `cube.delete()` at the end of the quickstart works on it, depends on your Space: a monthly Cube cannot be deleted, only canceled.

## Cubes

| Call | What it does |
| --- | --- |
| `krova.cubes.create(...)` | Create a Cube; it starts out `pending`. |
| `krova.cubes.get(id)` | Get one Cube. |
| `krova.cubes.list(labels=None)` | List every Cube in the Space, reading each page; `labels={"team": "ml"}` keeps only the Cubes that carry every pair. |
| `krova.cubes.list_page(page=None, limit=None, labels=None)` | One page (the API returns 10 by default, at most 100), as a `CubePage` with `cubes`, `page`, `limit`, `total` and `total_pages`. |
| `krova.cubes.update(id, **fields)` | Change any of `name`, `termination_protection`, `idle_timeout_minutes`, `delete_after`, `sandbox`, `labels`, `delete_when_stopped`, `idle_action`, `auto_snapshots` and `backup_on_delete`; only what you pass is sent, and `None` clears the nullable ones. |
| `krova.cubes.rename(id, name)` | Rename the Cube and return it. |
| `krova.cubes.resize(id, vcpu=..., ram_gb=..., disk_gb=...)` | Queue a resize of the sizes you pass. Returns `state`, `job_id`, `is_live`, `requires_restart`, `previous` and `requested`. Making a monthly Cube smaller queues nothing: `state` is `scheduled`, `job_id` is `None` and `scheduled_for` is the end of the paid cycle. While a backup of the Cube is running, a resize is refused with status 409 and code `snapshot_in_progress` and nothing changes or is charged (a size decrease of a monthly Cube is still accepted): try again in a few minutes. |
| `krova.cubes.set_idle_timeout(id, minutes)` | Set the idle auto-stop timeout (10 to 10080 minutes), or pass `None` to turn it off. |
| `krova.cubes.set_delete_after(id, minutes)` | Set the deletion deadline (5 to 43200 minutes from now), or pass `None` to remove it. Calling it again is the keep-alive. |
| `krova.cubes.extend_delete_after(id, minutes)` | Move the deletion deadline later, to `minutes` from now. Raises `ExtendRefusedError`, and changes nothing, when the Cube has no deadline or the new one would be sooner than the current one; use `set_delete_after` for those. |
| `krova.cubes.set_sandbox(id, on)` | Turn the sandbox shortcut on or off. |
| `krova.cubes.set_labels(id, labels)` | Replace the Cube's labels; `{}` clears them. |
| `krova.cubes.set_termination_protection(id, on)` | Turn termination protection on or off. While it is on, deleting the Cube raises status 409. |
| `krova.cubes.ssh(id)` | Read the Cube's SSH host, port, user and host keys. |
| `krova.cubes.set_ssh_port(id, cube_port)` | Set the port inside the Cube that SSH forwards to (default 22). This is not the host port you connect to. |
| `krova.cubes.connect(id, private_key=...)` | Open an SSH connection to run commands and move files. |
| `krova.cubes.power_off(id, force=False)` | Power the Cube off; `force=True` kills the process without waiting for a graceful shutdown. While a backup of the Cube is running, a power-off (forced or not) is refused with status 409 and code `snapshot_in_progress` and nothing changes: try again in a few minutes. |
| `krova.cubes.wake(id)` | Start a stopped Cube. |
| `krova.cubes.pause(id)` | Pause a running Cube with its memory: it frees its CPU and RAM (a paused Sandbox gives them back to the pool; a monthly Cube keeps its price). Returns at once; the Cube reads `stopping` and then `paused`. |
| `krova.cubes.resume(id)` | Resume a paused Cube where it left off. Returns at once; the Cube reads `booting` and then `running`, so follow it with `cube.wait_until_running()`. |
| `krova.cubes.restart(id)` | Cold-restart a running Cube, which also picks up the host's current kernel. Returns the job id. |
| `krova.cubes.restore(id, snapshot_id)` | Restore the Cube from one of its snapshots. |
| `krova.cubes.delete(id)` | Delete the Cube. A monthly Cube raises `MonthlyCubeNoDeleteError`: cancel it instead. |
| `krova.cubes.cancel(id, keep_backup=False)` | Cancel a monthly Cube at the end of its paid month. |
| `krova.cubes.undo_cancel(id)` | Take back a scheduled cancel. |
| `krova.cubes.promote(id)` | Move a Sandbox out of the pool to monthly billing, charged now. |
| `krova.cubes.demote(id)` | Move a monthly Cube into the pool when its paid cycle ends. |
| `krova.cubes.undo_demote(id)` | Clear a scheduled demote. |
| `krova.cubes.convert(id)` | Move a legacy (hourly) Cube into the pool. |
| `krova.cubes.migrate(id)` | Move a legacy (hourly) Cube to monthly billing. |

A `Cube` has `id`, `name`, `state`, `public_ipv4`, `ssh_user`, the billing fields `billing`, `monthly_price_usd`, `paid_through` and `cancel_at_cycle_end`, `idle_timeout_minutes`, `last_active_at` and the sandbox fields `sandbox`, `delete_after`, `delete_at`, `delete_when_stopped`, `idle_action`, `auto_snapshots`, `backup_on_delete` and `labels`, and the same actions as methods (what a Cube is doing between states and why it is in `error` are on `cube.data.operation` and `cube.data.last_error`): `cube.refresh()`, `cube.update(...)`, `cube.rename(name)`, `cube.resize(...)`, `cube.set_idle_timeout(minutes)`, `cube.set_delete_after(minutes)`, `cube.extend_delete_after(minutes)`, `cube.set_sandbox(on)`, `cube.set_labels(labels)`, `cube.set_termination_protection(on)`, `cube.ssh()`, `cube.set_ssh_port(port)`, `cube.connect(...)`, `cube.power_off()`, `cube.wake()`, `cube.pause()`, `cube.resume()`, `cube.restart()`, `cube.restore(snapshot_id)`, `cube.delete()`, `cube.cancel()`, `cube.undo_cancel()`, `cube.promote()`, `cube.demote()`, `cube.undo_demote()`, `cube.convert()`, `cube.migrate()` and `cube.wait_until_running(timeout=300)`.

The SDK covers every public operation of the [REST API](https://krova.cloud/docs/api), with every option as a keyword argument, and the SSH session into Cubes and the agent tools built on it. `tests/test_parity.py` checks `openapi.json` against `parity.json`, which maps each operation and each field to a Python method and keyword, so a new API option cannot ship without one. The SDK leaves out the device login flow behind `krova login` (you already hold an API key), `whitelistIps` (a deprecated alias of `whitelisted_ips` the API keeps for old clients), and six read-only routes not wrapped yet: app runtime metrics, app domain DNS records, the workspace database list and one-database detail, public docs search and workspace event history. `parity.json` records each as a skip with its reason. The models the calls return are importable from `krova.models`.

| Resource | Calls |
| --- | --- |
| `krova.pool` | `get`, `set`, `menu`, `preview`, `usage` |
| `krova.domains` | `list`, `list_page`, `create`, `update`, `records`, `delete` |
| `krova.previews` | `list`, `list_page`, `create`, `get`, `delete` |
| `krova.tcp_mappings` | `list`, `list_page`, `create`, `delete` |
| `krova.snapshots` | `list`, `list_page`, `create`, `set_template`, `delete`, `restore` |
| `krova.templates` | `list`, `list_page`, `delete` |
| `krova.backups` | `list`, `list_page`, `get`, `download`, `share` |
| `krova.backup_shares` | `list`, `list_page`, `accept`, `decline`, `cancel` |
| `krova.imports` | `check_config`, `initiate`, `upload_parts`, `complete`, `get`, `cancel` |
| `krova.webhooks` | `list`, `list_page`, `get`, `create`, `delete`, `deliveries` |
| `krova.catalog` | `regions`, `images`, `pricing` |
| `krova.get_space()` | The Space your API key belongs to |
| `krova.request(method, path, params=, json=, headers=)` | Any route by hand, for one the typed methods do not cover yet: returns the `httpx.Response` whatever its status |

Every list resource above (`domains`, `previews`, `tcp_mappings`, `snapshots`, `templates`, `backups`, `backup_shares` and `webhooks`) returns every matching item from `list`, reading each page at the API's maximum of 100 so the default 10 per page never truncates a caller. Each also has a `list_page(page=None, limit=None, ...)` that reads one page (default page 1, 10 per page, at most 100) and returns a page dataclass (`CubePage`, `BackupPage`, `BackupSharePage`, `TemplatePage`, `SnapshotPage`, `DomainPage`, `TcpMappingPage`, `WebhookPage` or `PreviewPage`) with the items and `page`, `limit`, `total` and `total_pages`. `backup_shares.list_page` returns `incoming` and `outgoing` with `incoming_pagination` and `outgoing_pagination`, because the API pages each side separately; `backup_shares.list` returns the same response model as before with both sides read in full. `templates.list` and `templates.list_page` keep their `labels` filter on every page.

`krova.request` is the escape hatch, like `raw` in the Node SDK. `path` is relative to `/api/v1` and starts with `/` (`krova.request("GET", "/spaces/spc_1/cubes", params={"limit": 5})`); a full URL or a path with a `.` or `..` segment raises `ValueError`, so the key cannot be sent to another host or outside `/api/v1`. It adds the key, the base URL and the retries on 429 and 503, and it never raises on an error status: check `response.is_success`, or build the SDK's error with `krova.errors.error_from_response(response)`.

Every call that creates or changes something takes an `idempotency_key` where the API supports one (create, resize, delete, power off, wake, pause, resume, restart, restore, cancel, undo cancel, promote, demote, convert and migrate of a Cube, setting the Sandbox Pool, preview links, domains, TCP mappings, snapshots and backup shares), so a retry returns the original instead of doing it a second time. `krova.cubes.power_off(id, force=True)` skips the graceful shutdown and kills the Cube's process at once, so the next start may run a filesystem check; it is refused with status 409 and code `power_off_in_progress` while another power off is queued or running. A `delete` retried after the deletion finished answers 404 and not a replay: treat it as done.

Idle auto-stop acts after the number of idle minutes you set: it powers the Cube off and keeps its disk, or pauses it with `idle_action="pause"`, or deletes it with `idle_action="delete"`. Set it when you create the Cube (`idle_timeout_minutes=30`) or any time after with `set_idle_timeout`. A resize only changes the sizes you pass; the Cube keeps its current size until the queued job finishes, and disk can only grow.

A paused Cube keeps its memory on its server's disk, so its processes and in-memory state are intact after `resume`; open network connections are reset. A Cube with more than 32 GB of RAM cannot be paused, a Space with no plan cannot pause (the code is `pause_free_plan`), and a pause lasts at most 7 days (the Cube is then powered off, with a `cube.pause_expiring` webhook about 24 hours before). While a Cube is `paused` you can still power it off, delete it, snapshot it, rename it and change its labels; `wake`, `restart`, `resize`, `restore` and `set_ssh_port` raise `KrovaError` with status 409 and code `cube_paused`. A resume that finds no room on the Cube's server raises status 503 with code `host_full` and leaves the Cube paused: try again. `idle_action="pause"` (with `idle_timeout_minutes`) makes idle auto-stop pause the Cube instead of powering it off. A `pause` raises status 409 with code `pause_not_available` when this Cube's server cannot pause. `wait_until_running()` raises `CubeFailedError` for a Cube that is `paused`, because it will not start by itself. The error `code` is read from the `X-Error-Code` header, from `error.code` in the body or from `code` beside `error`.

## Billing: the Sandbox Pool and monthly Cubes

Three kinds of Cube exist, and `cube.billing` says which one you have. `"pool"` is a Sandbox: it has no price of its own and draws on the Space's Sandbox Pool, the vCPU, RAM and disk you buy each month. `"monthly"` is a Cube with a flat monthly price in one of five sizes, charged on its own monthly anniversary. `"legacy"` is the per-second hourly Cube that only Spaces already billing by the hour can still create. None of the three is the `sandbox` field, which means the Cube deletes itself, and none has anything to do with the warm-Cube pool. A plan gives credit and features, never a pool.

The pool is bought by whole vCPU and whole GB of disk, and RAM follows at exactly 2 GB per vCPU. Prices are in US dollars. Reading needs `billing.view`, changing the pool or a Cube's billing needs `billing.manage`, and an API key limited to one Cube is refused with `ForbiddenCubeScopedKeyError` even on its own Cube. A Space needs a paid plan to buy a pool or create anything. A server where the pools are not switched on (a local or test server) answers every `krova.pool` call with 404 and code `pool_not_available`.

| Call | What it does |
| --- | --- |
| `krova.pool.get()` | The Space's billing `state` (`exempt`, `no_plan`, `no_pool` or `active`) and its `pool` (`None` when it has none). |
| `krova.pool.set(vcpu=, disk_gb=, request_id=None)` | Buy the first pool or resize it. An increase is charged now for the difference, prorated to the day; a decrease takes effect at the end of the period and is refused while the Space uses more than the new size; `vcpu=0, disk_gb=0` cancels the pool at the end of the period. |
| `krova.pool.menu()` | The fixed sizes with their monthly price and the largest Sandbox each allows, and the bounds a custom size must stay within. |
| `krova.pool.preview(vcpu=, disk_gb=)` | Price a size and change nothing: the kind of change, what it charges now, and the next renewal. |
| `krova.pool.usage()` | What the Space's Sandboxes use of the pool, the stopped or paused count against its limit, and the largest single Sandbox. |

```python
preview = krova.pool.preview(vcpu=4, disk_gb=80)
print(preview.kind.value, preview.charge_now_usd, preview.next_renewal_usd)
krova.pool.set(vcpu=4, disk_gb=80)

sandbox = krova.cubes.create(
    name="scratch", image="ubuntu-24.04", vcpu=1, ram_gb=2, disk_gb=20,
    ssh_public_key=pubkey, billing="pool",
)
monthly = krova.cubes.create(
    name="db", image="ubuntu-24.04", vcpu=2, ram_gb=4, disk_gb=80,
    ssh_public_key=pubkey, billing="monthly",
)
print(monthly.monthly_price_usd, monthly.paid_through)
monthly.cancel(keep_backup=True)  # deleted when the paid month ends; undo_cancel() takes it back
```

A `billing="monthly"` size must be one of the five in `krova.catalog.pricing().cube_sizes` (any other size is a 422 with code `invalid_cube_size`, and the body lists them in `classes`), and the key needs `billing.manage` as well as `cube.create` because the create charges the Space. Leave `billing` out and the Space decides: a Space that already billed by the hour keeps creating `"legacy"` Cubes, a Space with an active pool creates `"pool"` Cubes, a paid plan with no pool is `no_pool` and no paid plan is `no_plan`. A monthly Cube is never deleted early: `cancel` ends it at the end of the month it paid for with no refund, `keep_backup=True` keeps a backup of its disk, and `undo_cancel` is possible until then. `promote` moves a Sandbox to monthly billing (charged now, new cycle), `demote` moves a monthly Cube into the pool when its cycle ends, `convert` moves a legacy Cube into the pool and `migrate` moves a legacy Cube to monthly billing. `promote`, `migrate` and `convert` return the new billing, so `refresh()` the handle to read the rest.

The API refuses these with a flat body, `{"error": "...", "code": "...", ...}`, and the SDK raises a typed error for each code. All are `KrovaError` subclasses, so `except KrovaError` still catches them; match on `code` and never on the message. `BillingRefusedError` is the base of the six 409 billing refusals: `NoPlanError` (`no_plan`), `NoPoolError` (`no_pool`), `PoolFullError` (`pool_full`, with `resource`, `short`, `pool`, `used` and `upsell` saying what is short and what adding it costs), `CapacityFullError` (`capacity_full`, the fleet has no room and nothing was charged), `StoppedLimitError` (`stopped_limit`, with `limit` and `current`) and `InsufficientFundsError` (`insufficient_funds`, with `price_usd` and `shortfall_usd`). The rest derive from `RefusalError`: `PeriodEndedError` (`period_ended`, a pool increase while its paid period waits to renew), `CycleEndedError` (`cycle_ended`, a monthly Cube's resize up or undo cancel after its paid cycle ended), `CancelPendingError` (`cancel_pending`, a demote of a Cube set to cancel), `CubeInErrorStateError` (`cube_in_error`, an undo cancel of a Cube in `error`), `MonthlyCubeNoDeleteError` (`monthly_cube_no_delete`, with `cycle_ends_at`) and `ForbiddenCubeScopedKeyError` (`forbidden_cube_scoped_key`, status 403). `error.details` holds every field beside `code`, so a field this version does not name is still there. A code with no typed error, such as `pool_in_use`, `already_cancelled` or `auto_delete_set`, raises a plain `KrovaError` with that `code`.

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
| `idle_action` | `"stop"` (the default), `"pause"` or `"delete"` when the Cube has been idle for `idle_timeout_minutes`. `"pause"` and `"delete"` need `idle_timeout_minutes`. |
| `auto_snapshots` | Automatic snapshots on your plan's schedule. Defaults to true. |
| `backup_on_delete` | Keep a backup of the Cube when Krova deletes it for you. Defaults to true. Backups are billed by stored size. |
| `labels` | Key/value pairs, up to 32 per Cube. Keys use lowercase letters, digits, dots, underscores and hyphens, up to 63 characters, and can't start with `krova.`. |

`cube.sandbox` is true when the Cube will delete itself in any of these ways, so it says nothing about snapshots or the delete backup: read `auto_snapshots` and `backup_on_delete`. `delete_after` is the number of minutes the deadline was set to and does not count down; `delete_at` is the deadline. A Cube that is resizing, moving or taking a snapshot at the deadline is deleted once it finishes.

A Cube with `termination_protection` can't have an auto-delete: the API answers 400, and a PATCH that sets a deadline on a protected Cube fails the same way. `set_sandbox(True)` and a repeated `set_delete_after` move the deadline every time, and `set_sandbox(True)` also turns snapshots and the delete backup off again. `set_labels` replaces every label, so send the pairs you want to keep. A sandbox option on a Cube that is already being deleted raises status 409. `list(labels=...)` raises status 503 while Krova is still applying an update that adds labels; it never returns the unfiltered list, so try again in a minute.

After create, `cubes.update(id, ...)` changes any of these, and `set_delete_after`, `set_sandbox` and `set_labels` are shortcuts for the common ones. For example, `krova.cubes.update(cube.id, delete_when_stopped=True, backup_on_delete=False)`.

### A sandbox from a krova.yaml spec

`krova.sandbox` brings up a ready sandbox Cube from a `krova.yaml` file: the image, size and deadline, environment variables, secrets, files and the commands that set it up. It is the twin of `@krovacloud/sdk/sandbox` in the Node SDK, reads the same file format (version 1, the JSON Schema in `krova/sandbox/krova-spec-v1.json`, published at `https://krova.cloud/schemas/krova-spec/v1.json`) and, like the rest of the SSH layer, works over the Cube's own SSH from your machine.

```yaml
# krova.yaml
version: 1
name: agent-box            # the label sandbox=agent-box finds the Cube again
image: ubuntu-24.04
resources: { vcpu: 2, ramGb: 4, diskGb: 20 }
ttl: 4h                    # Krova deletes it after this; null keeps it until you delete it
env:
  APP_ENV: test            # literal values only, written to ~/.krova/env
secrets:
  - API_TOKEN              # a name only: the value is read from your environment
setup: sudo apt-get update && sudo apt-get install -y git   # once per Cube, sees no env or secrets
create: git clone "https://example.com/app.git" app         # once per Cube, sees env and secrets
start: ./app/run.sh                                         # on every sandbox_up
ready: { port: 8080 }      # sandbox_up returns when this passes
```

```python
import os
from krova import Krova, Sandbox, sandbox_status
from krova.sandbox import load_spec_file

krova = Krova()
key = open(os.path.expanduser("~/.ssh/id_ed25519")).read()
sandbox = Sandbox.create(
    krova,
    "krova.yaml",
    private_key=key,
    allow_secret_env=["API_TOKEN"],  # the spec may read only the variables you list
    on_event=print,
)
print(sandbox.cube_id, sandbox.result.warnings)
spec = load_spec_file("krova.yaml").spec
print(sandbox_status(krova, sandbox.name, private_key=key, spec=spec).ready)  # logs in and checks
sandbox.down()
```

`Sandbox.create` reads the spec (a path, a mapping with the file's keys or a validated `SandboxSpec`), reads its secrets from your machine, and calls `sandbox_up(client, spec, private_key=..., secret_values=...)`, which does the work. `sandbox_down(client, name, stop=False, allow_many=False, private_key=None, label_only=False)` and `sandbox_status(client, name, private_key=..., spec=..., run_ready=False)` are the other two; `Sandbox.down()` and `Sandbox.status()` call them; `status()` passes no key or spec, so it reports only what the API says and its `ready` is `None`. The `private_key` is the one whose public half goes into a new Cube (or `public_key=` says which), it is used for this call only, and a Cube made earlier needs the key it was made with.

`sandbox_up` looks for a Cube labeled `sandbox=<name>` and makes one when there is none, with no `user_data`, an Idempotency-Key and your deadline, so a second call finds the same Cube and makes no second one. A stopped Cube is started and a paused one is resumed with its memory, never cold started; a resume the API refuses (`host_full`, `pool_full` and the like) fails at once and leaves the Cube paused, and `run_job` resumes a paused Cube given as `cube_id` the same way. The key is the same text as the Node SDK's: `sandbox-` plus the first 32 hex digits of SHA-256 over the Space id, the name and the canonical JSON of the create request (without the run label below), separated by NUL, then `-` and the number of the 10-minute window (`floor(now in ms / 600000)`). So two runs started together for one sandbox send one key. Every run also puts a random value of its own into the temporary label `sandbox-run` (a UUID v4), which is not part of the key. The API keeps a key for 24 hours and answers it with the first response (header `Idempotency-Replayed: true`) even after that Cube was deleted. So `sandbox_up` reads the Cube the create answered with: when it carries this run's `sandbox-run` the Cube is this call's own (`created=True`); a Cube with another run's value is never deleted by this call, and `sandbox_up` waits for it to be bound (`ownership_wait`, 20 s) and uses it only when it carries the `sandbox-id` of this key. A replay whose Cube is gone or being deleted is asked again under `<key>-<uuid>` when the key was derived here, and refused when you gave `idempotency_key`. The Cube the create returns must carry exactly the label `sandbox=<name>` and no termination protection, or nothing is sent to it. Right after the create `sandbox_up` binds the Cube: it reads the Cube's labels again and writes them back without `sandbox-run`, plus `sandbox=<name>` and `sandbox-id=<id>` (a label another tool added in between is kept; the API has no compare-and-set, so the window is narrowed, not closed), and when that fails it deletes the Cube it made. A Cube this call made that cannot be read back is deleted too; if even that fails, the error says `sandbox_down` with the same key removes it once it is 15 minutes old. The API ties a key to the body of its first request, and every run's body holds a `sandbox-run` of its own, so a second run under the same derived key is answered 422 `idempotency_key_reused` (detected by status 422 and that code in the error or its body, or the word idempotency in its text). For a derived key `sandbox_up` then lists the live Cubes with the label: more than one is refused (`SpecError`), one is adopted only if its `sandbox-id` verifies (a Cube that has `sandbox-run` and no id is waited for, up to `ownership_wait`, then refused), and with none the create is asked once more under `<key>-<uuid>`. A key you gave is never replaced: its 422 is raised, and so is a 409 (the first request with the key is still being processed). `sandbox_up` sends no `billing`, so the Space decides which kind of Cube it gets, as for any create (see [Billing](#billing-the-sandbox-pool-and-monthly-cubes)): a Space with a Sandbox Pool makes a Sandbox, and a Space with a paid plan and no pool, or with no plan, gets `NoPoolError` or `NoPlanError` from the create, raised as it is.

The label `sandbox=<name>` can be set by hand by anyone who may manage Cubes, so it is not proof that a Cube is yours. `sandbox-id` is: 32 hex digits of an HMAC-SHA256, keyed with your SSH private key, over the Space, the name and the id of that Cube (a key that is PEM text is first made independent of how the file was saved: CRLF and CR become LF, white space at the end of each line and blank lines around the text are removed, and there is no final newline; anything else is used as its bytes, and the key is not decoded, so a key re-encrypted with `ssh-keygen -p` gives another id), so a copy of the label on another Cube does not match. `sandbox_up` logs in only to a Cube that carries the right `sandbox-id` (`SandboxUpError` in the `find` step otherwise, before any login or secret), and never to one with termination protection or when more than one Cube has the label (`SpecError`). A run that dies between the create and the label leaves a Cube with `sandbox-run` and no `sandbox-id`, which the next `up` waits for (`ownership_wait`) and then refuses, and the deadline or you must delete. It waits for `running`, then logs in with the host keys the API gives; host keys the API has not captured yet are waited for with a growing pause until `ssh_timeout` ends (the new Cube is not deleted before that), while a host key that does not match is never retried. Then it runs the phases: `setup` the first time only (with `setupEnv` and no env or secrets), then env and secrets are written, then `create` (files, commands, `services`) the first time only, then `start` every time, then `ready` until it passes or `timeouts.ready` ends. A command is a string (run by `/bin/sh -c`), a list (run with no shell) or a map of names (run in parallel). A failure after the Cube was made deletes it, unless `keep_on_failure=True`; Ctrl-C, SIGTERM and SIGHUP (on the main thread; the handler is in place from before the create call until the cleanup is done, and a second Ctrl-C during the delete is caught too) do the same and then raise `KeyboardInterrupt` with a message that says which step it stopped in and whether the Cube was deleted, kept, or may still exist. The error is a `SandboxUpError` with `phase`, `cube_id` and `deleted`. A required secret with no value, a secret shorter than 4 characters, a key that cannot be read, a baked file that cannot be read and the `sync` key all stop it before any API call.

Strict by default: a key the schema does not list is an error that names it (use a key that starts with `x-` for your own data, which is kept and never sent or hashed), `version` above 1 says it needs a newer tool, a duration needs a unit (`30m`, not `1800`), and the keys `user`, `network`, `source`, `volumes`, `gpu` and `dockerfile` are reserved. So are the label keys `sandbox`, `sandbox-id`, `sandbox-run` and everything that starts with `krova.`, and a spec may carry 30 labels of its own (the Cube takes 32). `lenient=True` drops unknown keys with a warning instead. The YAML reader follows YAML 1.2, so `yes` and `no` are strings, and it is safe: no tag builds an object, a duplicate key, a merge key, a second document or an alias bomb is refused, and the file is at most 256 KB. A baked file (`files[].from`) must be inside the folder of the spec file that names it, links followed, absolute paths included; a spec you did not write cannot make it send `~/.ssh` or `/etc` to a Cube. The real path is what is stored, and it is checked again when the file is read, so a file swapped for a link after the load is refused, and a link that points to nothing is refused at the load. A NUL byte in a path, a YAML integer with thousands of digits and a lone surrogate in text are `SpecError`s too (a lone surrogate hashes as Node does: escaped in the canonical JSON, and sent as U+FFFD). `validate_spec(spec, default_name=...)`, `load_spec_file(path)` (which follows `extends` three levels deep) and `parse_spec_text(text)` are the same checks without a Cube. `spec_hash(spec)` is the template hash `h1-` plus 32 hex digits, the same text and the same value as the Node SDK: `tests/data/node-vectors.json`, a copy of krova-node's `packages/sdk/spec/vectors.json`, holds the shared vectors, `tests/test_spec_vectors.py` asserts every one, and `scripts/check_spec_drift.py` compares the copies with Node's files (exit 2 means it could not reach them, which is not a pass).

Secrets are names in the spec. Their values are read from your machine (`from` defaults to the secret's own name, and `from: file:<path>` reads a file), only from where you allow: an environment variable has to be listed in `allow_secret_env=[...]` (`allow_env` for `resolve_secrets`), and a file has to be inside the spec's folder or inside a folder or be a file listed in `allow_secret_files=[...]` (`allow_files`), links followed. Anything else raises `SecretsError` before any API call, with the sources named (`API_TOKEN (environment variable MY_TOKEN)`, names and places, never values), and `Sandbox.create` reports the same list to `on_event` first. A value must be at least 4 characters, because the output mask cannot tell a shorter one from ordinary text. The values go over SSH on standard input into `~/.krova/secrets.env` with mode 0600, owned by the Cube's login user (by design, not root: the commands of the spec run as that user and have to read it), never in `user_data`, the create request, labels, an event, the result, an error message, a `repr` or a traceback. `Secret` is the type for a value: its `repr` and `str` are `***`, it cannot be pickled, and only `reveal()` gives the text. Output a command prints is masked (a secret value becomes `***`) as it arrives, across chunk boundaries, before an error message is cut to its tail, and also in its base64, URL-safe base64, percent-encoded (both cases) and shell-quoted spellings. Control characters and Unicode format characters (category Cf: text-direction marks, zero-width characters) in the name of a source (an escape sequence or a line break in a file path) become `?` in what a person is asked to approve. `sandbox_status` runs the spec's `ready` command or URL on the Cube only with `run_ready=True`, because it runs with the secrets loaded and a spec you did not write could make it print them; a `ready` that only checks a port runs without it. A `ready` command that fails is reported as failed and its output is not shown: status may not hold the values to mask it. It logs in only to a Cube that carries the `sandbox-id` of the key (with several Cubes under the label it checks that one; with none it logs in to nothing and says so in `notes`). With `run_ready=True` it also masks its notes with the values it reads from the Cube's `secrets.env`, even when you give no `secret_values`. That is best effort: it cannot see a value a command has changed in another way, such as reversed, split over lines or encrypted. Anyone with a shell on the Cube can read the file, and a snapshot or backup of a running sandbox holds it, so treat those like the secret itself. `sandbox_down` acts only on a Cube that carries exactly the label `sandbox=<name>` and never on one with termination protection, in either mode (delete or `stop`), and `stop` refuses a Cube with `delete_when_stopped` set (powering it off would delete it) while a Cube that is not running is reported as already stopped: if the API returns another Cube or a protected one, it raises `SandboxDownError` (with `reason` and `cube_ids`) before it touches anything. With `private_key=` (which `Sandbox.down` passes) it also leaves a Cube alone that lacks the `sandbox-id` of that key, except that it removes a Cube with `sandbox-run`, no `sandbox-id` and a creation time more than 15 minutes ago (what an `up` that never bound its Cube leaves); without the key it raises (`reason="no-key"`) before any call, unless you pass `label_only=True`, which acts on the label alone and is for a Cube you have looked at yourself. One sandbox is one Cube, so more than one match raises as well unless you pass `allow_many=True`, which acts on the Cubes that are not protected and not foreign and lists the others in `result.skipped`. Python has no CLI, so there is no `krova sandbox` command here.

The names `Sandbox`, `sandbox_up`, `sandbox_down` and `sandbox_status` are also importable from `krova`; the rest (`validate_spec`, `load_spec_file`, `Secret`, `resolve_secrets` and the error classes `SpecError`, `SecretsError`, `SandboxError`, `SandboxUpError`, `SandboxDownError` and `RemoteCommandError`) are in `krova.sandbox`.

A spec with an image and a setup (a `setup` command or a baked setup file) is built once on a builder Cube whose disk is kept as a template, and the next run with the same setup forks it instead of running setup again. The cache is a shortcut: when the API cannot do it, setup runs on the sandbox Cube and `result.warnings` says why. `template_cache=False` turns it off, `fresh=True` builds a new template even when one exists, and `max_template_age=` (seconds, 14 days by default) is how old a template may be. A template is trusted only when its builder carries the `sandbox-builder-id` that your SSH key works out for it, so a template someone else labeled is never forked. A setup that holds a secret is refused before any API call: a template can be forked by anyone with access to it, so secrets belong in `secrets`, which reach only the sandbox Cube. `dockerfile="Dockerfile"` takes the image, baked files and setup from a Dockerfile of the supported subset (`FROM`, `ARG`, `ENV`, `WORKDIR`, `RUN`, `COPY`) instead of the spec's setup. `sandbox_prune(client, private_key=key)` deletes template builders that are no longer wanted: the newest per setup hash stay (`keep=`, 1 by default), `max_age=` also deletes older ones, and `dry_run=True` only lists them. Differences from Node: `sync` is accepted by the schema and refused by `sandbox_up` with a clear error (use `shell.files.sync`), as in Node; `sandbox_status` takes the key and spec as arguments; timeouts are seconds; the Python side checks the label rule on the name given to `sandbox_down` and `sandbox_status`; and it checks the labels of the Cubes the API returns (a Cube without the label stops `sandbox_up` and `sandbox_status` with a `SandboxError`), where the Node SDK leaves such a Cube out instead.

## Templates

A template is a snapshot you keep to start new Cubes from. Mark a snapshot as one, then create Cubes from it with `snapshot_id` in place of `image`.

```python
snapshot = krova.snapshots.create(cube.id, name="golden")
# wait until its status is "complete"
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

A template is a snapshot with `is_template` true, so retention and automatic pruning never remove it. Deleting the source Cube deletes its templates. The snapshot must be `complete` and in the same Space. Creating from one needs the same permission as any create, plus access to the snapshot's source Cube. `image` and `snapshot_id` together raise `ValueError` before anything is sent, and so does passing neither, or leaving out `disk_gb` without a `snapshot_id`; `idempotency_key` works as on any create. There is no template-only delete route: `templates.delete` calls the snapshot delete (`DELETE /cubes/{cubeId}/snapshots/{snapshotId}`), so it needs the template's `source_cube_id`, which a template from `templates.list()` carries. `templates.list(labels={"spec-hash": "h1-..."})` finds templates by label (`snapshots.set_template(..., labels=...)` sets them), and the template cache uses it to find the build of one setup. `templates.list()` returns every template in the Space, newest first, reading each page at 100; `templates.list_page(page=None, limit=None, labels=None)` reads one page.

## Apps (app platform)

A Space in `app_platform` mode manages apps, deployments, projects, databases, schedules and stack templates on its workspace Cube. The resources sit on the same client as the Cube resources: `apps`, `space_env`, `deployments`, `projects`, `databases`, `schedules`, `templates`, `previews`, `backups`, `backup_destinations` and `usage` (also `billing`). `get_space()` carries `product_mode` and `cube`, and `catalog.pricing()` carries `app_platform` (the Krova Apps single-plan card).

```python
with Krova() as krova:
    project = krova.projects.create(name="Shop")
    app = krova.apps.create(
        name="api",
        source={"type": "git", "provider": "github", "owner": "acme", "repo": "api", "ref": "main"},
        project_id=project.id,
    )
    deployment = krova.apps.deploy(app.id, message="first deploy")
    deployment = krova.deployments.get(deployment.deployment_id)
    print(deployment.status, krova.deployments.logs(deployment.id).lines)
```

| Resource | Calls |
| --- | --- |
| `apps` | `list_page`, `list`, `create`, `get`, `update`, `delete`, `start`, `stop`, `restart`, `rollback`, `deploy`, `logs`/`get_logs`, `ports`, `env`/`get_env`, `export_env`, `set_env`/`update_env`, `unset_env`, `list_mounts`, `add_mount`, `update_mount`, `delete_mount`/`remove_mount`, `list_volumes`, `build_estimate`, `purge_build_cache`, `list_domains`, `add_domain`, `remove_domain`, `verify_domain`, `usage`, `list_backups`, `create_backup`, `get_backup`, `delete_backup`, `restore_backup`, `list_restores`, `get_restore`, `get_quick_tunnel`, `start_quick_tunnel`, `stop_quick_tunnel`, `restart_quick_tunnel`, `list_backup_policies`, `create_backup_policy`, `update_backup_policy`, `delete_backup_policy`, `run_backup_policy`, `list_previews`, `create_preview`, `get_preview`, `delete_preview`, `list_schedules`, `create_schedule`, `credentials`, `rotate_password`, `enable_external_access`, `disable_external_access`, `list_links`, `create_link`, `delete_link`, `access_token` |
| `space_env` | `get`/`env`, `set`/`update`, `unset` |
| `deployments` | `list_page`, `list`, `list_for_app_page`, `list_for_app`, `deploy`, `get`, `logs`, `build_logs`, `cancel` |
| `projects` | `list_page`, `list`, `get`, `create`, `update`, `delete`, `list_apps_page`, `list_apps`, `list_databases`, `deploy_template`, `template_run`, `retry_template_run`, `cancel_template_run` |
| `databases` | `create`, `credentials`, `rotate_password`, `enable_external_access`, `disable_external_access`, `set_external_access`, `list_links`, `create_link`, `delete_link` |
| `schedules` | `list`, `create`, `update`, `delete`, `run`, `runs` |
| `templates` | `catalog_page`, `catalog`/`list_app_templates`, `get`, `deploy`, `get_run`, `retry_run`, `cancel_run` (snapshot templates keep `list`, `list_page` and `delete`) |
| `previews` | `list_app`, `create_app`, `get_app`, `delete_app`, `rotate_app_link`, `revoke_app_link` (Cube previews keep `list`, `create`, `get`, `delete`) |
| `backups` | `list_for_app`, `create_for_app`, `get_for_app`, `delete_for_app`, `restore_for_app`, `download_for_app`, `log_for_app` (Cube backups keep the legacy calls) |
| `backup_destinations` | `list`, `create`, `update`, `delete`, `test` |
| `usage` / `billing` | `get`, `for_app`, `capacity`, `capacity_history_page`, `capacity_history`, `spend_cap`, `set_spend_cap`, `set_usage_scaling` |

Cursor-paginated lists return a `CursorPage` (`items`, `next_cursor`); `list` reads every page. Every call accepts `idempotency_key` where the API does. Refusals raise `KrovaError` with `status` and `code` (for example `confirmation_required`, `revision_conflict`, `forbidden_key_scope`). Destructive calls such as `stop`, `delete`, `rotate_password`, `disable_external_access` and `restore_backup` need `confirm` set as the route requires (`True`, the app or project name, or `"restore"`). Secrets the API shows once or reveals, such as a preview link, an access token, a database password and connection URLs, are left out of `repr`. Models keep fields this version does not name in `additional_properties`. The terminal/file routes under `/apps/{app}/files`, the Cube platform-update controls, app runtime metrics, app domain DNS records, the workspace database list and one-database detail, public docs search and workspace event history are not wrapped yet.

`apps.logs` and `deployments.logs` read one structured log page (`lines` with `line`, `at`, `stream`, `service`, `text`, `phase` and `stage`; `next_line`, `oldest_line`, `newest_line`, `max_line`, `reset`, `truncated`, `done` and `retention_hours`) and take `tail`, `after_line`, `before_line`, `max_chars`, `since` and `until` where the route offers them (`service` too on app logs). `deployments.build_logs(deployment_id, tail=, after_line=)` reads a page of the build's numbered lines (`build_id`, `stream`, `lines`, `next_after_line`, `total_bytes`, `truncated`, `complete`, `retention_hours`) and `apps.build_estimate` returns `estimate_mb`, `available_mb`, `detected`, `build_lease`, `cap_state`, `source`, `version` and `note`; `apps.purge_build_cache` returns `state` (`purging`) and `job_id`, or `purged=False` with `reason="no_cache"`. Env keys carry `scope` (`runtime`, `build` or `both`) and `secret`; `apps.env` and `apps.set_env` return `redeploy_required`, and `apps.set_env` takes `secret`, `scope`, `secret_flags` and `scope_flags` beside `set` and `unset`. `space_env.get`, `space_env.set` (also `descriptions`) and `space_env.unset` manage workspace-shared variables that every app inherits under its own values. `apps.add_mount`, `apps.update_mount` and `apps.delete_mount` manage `volume`, `bind` directory and `file` mounts (`mount_path`, `name`, `path`/`host_path`, `content`, `read_only`, `size_limit_mb`, `revision`; delete needs `confirm=True`), and `apps.list_mounts`, `apps.list_volumes` return them. `backups.download_for_app` returns a short-lived `url`, `filename`, `size_bytes` and `expires_at`; `backups.log_for_app` returns the backup job's `lines`; `apps.run_backup_policy` queues one now and leaves the schedule unchanged. A stack template carries `requires`, `heavy`, `cube`, `fits_current_cube`, `shortfall`, `kind`, `stack` and typed `inputs` with `generated`; `templates.deploy` and `projects.deploy_template` take `database_only` and `confirm_requires`. A deployment carries `duration_ms`, `steps`, `current_step`, `failed_step`, `trigger`, `actor`, `source_detail`, `release`, `release_number`, `rollback_of`, `attempt`, `error_code`, `error_message`, `verify_state` and the verify hostname, via, attempts, HTTP status and error code fields. `apps.update` also takes `command`, `args`, `pids_limit`, `stop_grace_seconds`, `log_max_size_mb`, `log_max_files`, `auto_deploy`, `trigger_tags`, `build`, `build_secrets`, `compose` and `git_token`; `apps.create` also takes `port`, `compose`, `auto_deploy` and `trigger_tags`; `apps.export_env` exports variable names and flags as an empty-value dotenv or JSON template (`format="dotenv"` or `"json"`; values are never read). `apps.add_domain` and `apps.create_preview`/`previews.create_app` take `port` and `apps.add_domain` takes `app_port_id`; previews accept `ref_type` `commit` or `pr`, `commit_sha`, `deploy` and per-preview `env` overrides, and `AppPreview` includes `commit_sha`, `pull_request_number`, `pull_request_url` and `title`. The v1 API has no template run list route, so only `get_run`, `retry_run` and `cancel_run` exist.

## Domains, ports, snapshots and the rest

Everything below takes the Cube id first where it belongs to a Cube. A failed call raises `KrovaError`, see [Errors](#errors).

Domains. `create` returns the domain and the DNS records you must publish. Every setting is optional and is a keyword on both `create` and `update`: `security_headers_mode`, `response_header_timeout_secs`, `response_header_overrides`, `request_header_overrides`, `max_request_body_mb`, `cors_config`, `origin_scheme`, `proxy_protocol`, `confirm_mixed_proxy_protocol`, `response_compression`, `ip_allow_list`, `ip_deny_list`, `basic_auth_user` and `basic_auth_password`. `None` clears the nullable ones.

A wildcard is added only after the space has proved it owns the parent domain: until then `create` raises `KrovaError` with status 409, nothing is created, and the TXT record to publish is in `error.body["errorMeta"]` (`recordHost`, `recordValue`). Publish it and call `create` again. A domain another space holds is refused the same way.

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

Preview links. A preview is a private link to one port of a Cube, for sharing a dev server. The link comes back once, on `create`: Krova stores only a hash of its token, so a read (`list`, `get`) never shows it, and a retry of the create with the same `idempotency_key` returns the preview with `link=None` and `link_shown_once=True`. Revoke the preview and create another if you lost it. The link is a bearer token, so it is left out of `repr` and you should share it as you would a password. A preview starts `creating` and the link works once `status` is `ready` (the `cube.preview.created` webhook, or poll `get`); `cube.preview.expired` and `cube.preview.revoked` are the other events. `mode` (`"view"` or `"control"`) is metadata and restricts nothing, and `ttl_seconds` (60 to 604800, default 3600) is how long the link lasts. A Cube holds at most 25 previews and a Space 100, and a Space can create 30 an hour. A create can be refused with status 403 and code `abuse_notice`, 409 with `disabled` (previews are off) or `cube_pending_deletion`, or 503 with `unavailable` (retry later). `delete` revokes and returns the preview, which can read `revoking` until the host confirms.

```python
created = krova.previews.create(cube.id, port=3000, ttl_seconds=7200)
print(created.link)  # shown once: open it in a browser, not in curl or a script
print(krova.previews.get(cube.id, created.preview.id).status.value)  # "creating", then "ready"
for preview in krova.previews.list(cube.id):
    print(preview.hostname, preview.expires_at)
krova.previews.delete(cube.id, created.preview.id)
```

TCP mappings and snapshots. A running Cube keeps writing while its disk is read, so databases and other changing files may not restore from a snapshot in a usable state. For a consistent copy, pause the Cube first and resume only once the snapshot is `complete`. Powering off also works, but deletes a Cube that has `delete_when_stopped` on.

```python
mapping = krova.tcp_mappings.create(cube.id, cube_port=5432, label="db", whitelisted_ips=["203.0.113.7"])
print(mapping.host_port)  # the port Krova allocated on the host
# UDP is forwarded on the same port too; udp_enabled=False makes it TCP only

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

Event names. `WebhookEvent` is a `Literal` of every event name the API accepts, and `krova.WEBHOOK_EVENTS` is the same names as a tuple, so an editor or type checker can complete `events=[...]` and check the event name read from the signed JSON body. Both come from the generated enum that `create` validates against, and a test keeps them equal to `openapi.json`. `create` still takes plain strings and raises `ValueError` for an unknown one. The body's `event` is a plain string, so a newer server can send a name this version does not list without raising: compare it, do not assume it.

```python
from krova import WEBHOOK_EVENTS, WebhookEvent

events: list[WebhookEvent] = ["cube.running", "cube.deleted"]
krova.webhooks.create(url="https://example.com/hooks/krova", events=events)

# after verify_webhook_request passed and the raw body was parsed
if body["event"] in WEBHOOK_EVENTS:  # a name this version knows; anything else is newer
    handle(body["event"])
```

Verifying a delivery. Krova signs each delivery: `X-Krova-Signature: t=<unix seconds>,v1=<hex>`, where `v1` is the lowercase hex of `HMAC_SHA256(secret, "<t>." + body)`. The signature covers only the timestamp and the raw request body. `verify_webhook_request` checks it in constant time and refuses a `t` more than 300 seconds from now (`tolerance_seconds=` changes the window). It is the same check as `@krovacloud/webhook` in Node and uses only the standard library. Pass the body exactly as it arrived: a body that was parsed and written out again no longer matches.

`VerifyResult` carries only the signature-bound facts: `valid`, `reason` and `timestamp`. It does not read or return `X-Krova-Event` or `X-Krova-Delivery`; those headers are informational metadata and are not covered by the signature. Parse the raw body only after verification passes and route and deduplicate on its signed fields, `event` and `id`. The timestamp window limits how long a captured delivery can be replayed but does not deduplicate: an exact replay inside the window still verifies, so keep the signed `id` and ignore one already handled.

```python
import json

from krova import verify_webhook_request

# in your handler (Flask shown; request.headers, a dict or httpx.Headers all work)
raw = request.get_data()  # the raw bytes, not request.json
result = verify_webhook_request(
    payload=raw,
    headers=request.headers,
    secret=signing_secret,  # created.secret from webhooks.create
)
if not result.valid:
    abort(401)  # result.reason: "malformed_header", "timestamp_out_of_tolerance" or "invalid_signature"
# Trust only what the signature covered: the raw body.
body = json.loads(raw)
if body["id"] in seen_delivery_ids:  # deduplicate on the signed id, not X-Krova-Delivery
    return "ok"
seen_delivery_ids.add(body["id"])
handle(body["event"], body["data"], result.timestamp)  # routing uses the signed event field
```

`verify_webhook(payload=, signature=, secret=)` takes the header value itself and returns the same `VerifyResult`. `verify_webhook_or_raise(...)` raises `KrovaWebhookError` (with `.reason`) instead and returns the timestamp. `parse_webhook_signature` and `compute_webhook_signature` are the two steps on their own. The signature is checked after the timestamp, and a delivery whose timestamp is outside the window is refused even when its signature is genuine.

Importing a `.cube` archive. `check_config` checks the size and image against what the API accepts, before you upload. `upload_parts` sends the file to the upload URLs, four parts at a time and without your API key, and `complete` takes the size and image the archive's manifest holds. The upload URLs expire after an hour, and a failed upload cancels the import so nothing half-uploaded stays behind. `initiate` also takes `ssh_key_mode` (`"replace"`, the default, needs `ssh_public_key`; `"keep"` leaves the image's own keys), `region`, `vcpus_override`, `ram_mb_override`, `disk_gb_override`, `user_data` and `expected_config`, and `upload_parts` takes `timeout` and `cancel_on_failure=False`. A refused `complete` does not cancel: the import stays open for you to fix the cause and call `complete` again, and the server clears stale imports.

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
print(krova.catalog.pricing().pool.rates.vcpu_per_month)  # .rates are the legacy hourly prices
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

The connection sends an SSH keepalive every 10 seconds (`keepalive_interval=`, in seconds; `0` turns it off) and is dropped after 3 in a row get no answer, as in the Node SDK. So a Cube that froze or a network that went away ends a `run` that has no `timeout` after 30 to 40 seconds instead of hanging it. That `run` returns normally with `RunResult.connection_lost` true and `exit_code` -1: the output is only what arrived before the drop, and the command may still be running on the Cube. A command that was ended by a signal is not `connection_lost`. Open a new connection to carry on.

`run` takes a string, which the remote shell runs as written, or a list, where each item is quoted as one argument. `cwd` and `env` values are quoted for you, and env names must match `[A-Za-z_][A-Za-z0-9_]*`. `env` values go into the remote command line, where the Cube's `ps` shows them: pass secrets as files or on `stdin`, not as environment variables. A non-zero exit code comes back in `RunResult.exit_code` and does not raise; `RunTimeoutError` is raised when `timeout` runs out, and `max_output_bytes=` stops a command that prints too much (see [Live output](#live-output)). File paths go to SFTP as written, with no `~` expansion.

The Cube's host keys come from the API and are checked on every connection. If the server presents any other key, or the API has no keys for the Cube yet because it is still booting, `HostKeyMismatchError` is raised and nothing is sent. Pass `host_keys=[...]` to use keys you already hold.

`run` also takes `stdin=` (a `str`, sent as UTF-8, or `bytes`), which goes to the command's standard input followed by end-of-file: `shell.run("wc -c", stdin=b"abc")`.

### List, stat, remove and read part of a file

`shell.files.list`, `stat`, `remove` and `read(..., max_bytes=)` are the SFTP calls an agent needs to look around a Cube. Paths are literal: no `~` or `$VAR` expansion, relative paths start in the login directory, and they are not a jail (the login user's permissions are the limit).

```python
for entry in shell.files.list("/srv/app"):  # sorted by name, without . and ..
    print(entry.name, entry.kind, entry.size_bytes, entry.modified_at, entry.permissions)

few = shell.files.list("/var/log", max_entries=101)  # stop reading a huge folder after 101 entries

info = shell.files.stat("/srv/app/run.sh")  # follows a symlink to its target
head = shell.files.read("/var/log/app.log", max_bytes=4096)  # the first 4 KB at most
shell.files.remove("/srv/app/old.log")  # a file or a symlink, never a directory
```

`list` and `stat` return `FileInfo(name, kind, size_bytes, modified_at, mode, permissions)`. `kind` is `"file"`, `"directory"`, `"symlink"` or `"other"`. `modified_at` is an ISO 8601 time in UTC such as `2023-11-14T22:13:20.000Z`. `mode` is the permission bits as a number (`0o644` is 420) and `permissions` the same bits as four octal digits (`"0644"`). `list` reports a symlink as a symlink. With `max_entries` it reads the directory a batch at a time and stops once that many entries are in hand, so a folder of millions of files costs bounded memory; the result is then the first entries the Cube returned (sorted among themselves), not the first by name, so ask for one more than you show to learn whether there were more. `FileInfo.name` is exactly what the Cube sent and can hold terminal escape sequences, so print it through `krova.errors.safe_text`. `remove` on a symlink removes the link and not its target, and refuses a directory with an error that says so: it never deletes a tree.

A failed `read`, `list`, `stat` or `remove` raises an `SshError` that names the path, such as `Cannot read app/x.txt: no such file or directory.`, and never contains a key or a secret. It is also an `OSError` (a `FileNotFoundError` or a `PermissionError` for those two causes), so code that caught those keeps working. An empty path or one with a NUL byte raises `ValueError` before anything is sent, and so does a `max_bytes` that is not a whole number of 1 or more.

### Sync a folder

`shell.files.sync` copies a local folder to a Cube and sends only what changed, or copies result files back. The rules match the Node SDK, so a project syncs the same way from either language.

```python
result = shell.files.sync("./myapp", "/srv/app", exclude=["*.log", "build/"])
print(result.transferred, result.unchanged)  # a second call sends nothing

shell.files.sync("./myapp", "/srv/app", delete=True)  # also remove files that are gone locally
shell.files.sync("./myapp", "/srv/app", pull=["out", "coverage/lcov.info"])  # copy results back
```

- **What is sent.** The files `git ls-files --cached --others --exclude-standard` lists in the folder, or a directory walk when there is no `git` on the machine or the folder is not a git repository. Any other git failure (for example "dubious ownership") raises `SyncError` and sends nothing, because a plain walk would ignore `.gitignore` and could send a `.env`, as in the Node SDK. A local file name that is not valid UTF-8 raises `SyncError` naming it. `.git` and `node_modules` are never sent, at any depth, and symlinks are skipped and listed in `result.skipped`. A file is sent when the Cube has no regular file at that path or its SHA-256 differs; size and modification time are not compared. A sent file gets the local permission bits. The remote folder is created if it is missing, and `~` is not expanded.
- **`exclude`.** Glob patterns: one without a slash matches a name at any depth (`*.log`), one with a slash is anchored to the folder (`build/out`, `/dist`, `docs/**/*.md`), a trailing slash means directories only. `*` stops at a slash, `**` does not, `?` is one character, and `!` negation is not supported. At most 64 patterns, each at most 256 characters and with at most 8 `**` parts, and 4096 characters in all. A pattern with more than two variable-length parts, and any path longer than 512 characters, is matched in time bounded by the pattern length times the path length, not by a regular expression. A newline in a name matches like any other character. The caps (64 patterns, 256 characters, 8 `**`, 4096 in all) are the same as in the Node SDK; the matching code is this SDK's own and was not proven to agree with Node's on every pattern.
- **`delete=True`.** Removes regular files and symlinks on the Cube that are not in the local list, except anything under `.git` or `node_modules`, anything `exclude` matches and, in a git repo, anything git ignores. Empty directories stay. It refuses `/`, the home directory in any spelling, `/home/<user>`, `/root` and the system folders: the top-level ones (such as `/etc`, `/usr`, `/var` and `/tmp`), the main folders under `/usr` and `/var`, and everything inside `/boot`, `/proc`, `/sys` and the binary and library folders (such as `/usr/bin` and `/usr/lib`). A project folder such as `/opt`, `/srv/app`, `/var/www/app` or `/usr/src/app` is allowed. The path is checked as written and again where it leads on the Cube, so a remote folder that is a link into one of those places is refused too. It also refuses, before sending anything, when no local file would be sent (a wrong folder or a pattern that excludes everything would otherwise empty the Cube) and when it would remove more than `max_delete` files (200 by default; `max_delete=math.inf` turns that limit off, and nothing turns off the empty-list refusal). A delete cannot be undone.
- **`pull=[paths]`.** Copies those files or folders, named relative to the remote folder, into the same place under the local folder, and sends and deletes nothing. It cannot be combined with `delete`. A pull path cannot be absolute, contain `..` or a backslash, or go into `.git`, `node_modules`, `.husky`, `.vscode` or `.envrc`, and files the Cube lists inside those folders are left behind. The names are matched in any letter case, with trailing dots and spaces and zero-width marks ignored, and the 8.3 short names of the blocked folders (`GIT~1`, `GIT~2`, `NODE_M~1` and so on) count too, because a case-folding or Windows file system reaches the same folder. A path segment with a colon is refused, because on Windows `.git::$INDEX_ALLOCATION` is the `.git` folder. The list of files the Cube sends back is not trusted either: it is compared with the paths you asked for, and any entry that is not one of them or cleanly under one (a `package.json` when you asked for `out`, a `..` or absolute path) raises `SyncError` naming the entry, and nothing is copied. A pull never writes through a link: if any part of the local destination below the folder is a symlink it raises `SyncError`, and the check is done first, before anything is copied. The write itself holds directory descriptors: each folder below the one you named is opened from the one before it without following a link, and the temporary file is created (exclusively, with the default permissions of a new file, so nothing the Cube set, such as setuid, comes along) and renamed into place through the last descriptor. A folder that is swapped for a link after it was opened is no longer on the path being used, so the file still lands in the folder that was opened and never in the one the link leads to. A link that is already there is refused. The file is renamed into place only when the copy is complete, and a failure leaves what was there untouched. Where the system has no `dir_fd` support (Windows) the write falls back to path-based calls: they check for links beforehand and again just before the rename, which leaves a short window. The folder you named is the one place a link is allowed. Every entry a pull leaves behind is listed in `result.skipped`, and `result.skipped_reasons` says why for each.

`sync` returns a `SyncResult(direction, transferred, unchanged, deleted, skipped, source, skipped_reasons)`. `skipped_reasons` maps each skipped path to the reason in words (a symlink, a backslash, a colon, a blocked folder, a short name). The names in `transferred`, `deleted` and `skipped` are exactly as they are, and a name that came from a Cube can hold terminal escape sequences, so print them with `krova.errors.safe_text` rather than as they are; the error messages of this SDK already pass Cube-derived text through it. A refused target or path, a missing local folder or a command that failed on the Cube raises `SyncError` (an `SshError`) with the reason, before anything is sent where it can be checked first. Paths and file names reach the Cube's shell quoted, so a name such as `$(id).txt` is only a name. A local file name with a backslash is never sent, because some systems read it as a separator; it is listed in `result.skipped` with the symlinks, so it is not dropped silently.

The bytes travel over your existing SSH connection with `cat` over exec channels, so the Cube needs only a POSIX shell with `sha256sum`, `xargs` and `find` (Ubuntu and Debian include them). The Node CLI's `krova sync` uses `rsync` over the system `ssh`, which this SDK does not: the Python SDK never writes your private key to a file, and there is no CLI here. Every `git` call runs with `core.fsmonitor`, `core.hooksPath`, `core.sshCommand`, the pager, the askpass program, the editor, `diff.external`, `protocol.allow` and `gc.auto` set on the command line to harmless values, and without the environment variables that name a program (`GIT_EXTERNAL_DIFF`, `GIT_SSH`, `GIT_SSH_COMMAND`, `GIT_ASKPASS`, `SSH_ASKPASS`, `GIT_EDITOR`, `GIT_PROXY_COMMAND`, `GIT_CONFIG_PARAMETERS`). That narrows what a repository you cloned can make `git` run; it is a defense, not a guarantee that no setting can run a program, so do not sync a folder you do not trust.

### Run one job on a throwaway Cube

`run_job` creates a sandbox Cube, syncs a folder to it, runs one command with its output streamed, copies result files back and deletes the Cube, also when something fails or you press Ctrl-C. With `cube_id` it runs on a Cube you already have and never deletes it: a paused one is resumed, and it stays running and keeps billing after the job, because it is not paused again (`client.cubes.pause`).

```python
from krova import RunJobSpec, run_job

result = run_job(
    krova,
    RunJobSpec(image="ubuntu-24.04", local_dir=".", vcpu=2, ram_gb=4),
    "pytest -q --junitxml=out/junit.xml",
    pull=["out"],
    on_stdout=print,
)
print(result.exit_code)  # the command's own exit code
```

The new Cube is created with `sandbox=True` and a delete deadline of `delete_after_minutes` (120 by default), so Krova deletes it by itself even if your process dies. It sends no `billing`, so the Space decides which kind of Cube it gets (a Space with a Sandbox Pool makes a Sandbox; a Space with a paid plan and no pool, or no plan, gets `NoPoolError` or `NoPlanError` from the create, raised as it is). `RunJobSpec` also takes `snapshot_id` in place of `image`, `name`, `disk_gb`, `region`, `exclude`, `ssh_public_key` and `poll_interval`. With no key given, a one-job Ed25519 key is made: its public half goes into the Cube and the private half stays in memory and is never stored, logged or returned. Give `private_key` (and `passphrase`) to use your own, or `cube_id` with a `private_key` to run on a Cube that exists, which is never deleted. `keep=True` leaves a Cube that `run_job` created (the deadline still applies). `env=`, `timeout=` (seconds, for the command) and `wait_timeout=` (seconds to wait for the Cube to run and take a connection, 300 by default) are optional, `on_status` receives one short line per step, and `RunJobSpec.remote_path` (default `krova-job`) is the folder on the Cube where the command runs.

The result is a `RunJobResult` with `exit_code`, `stdout`, `stderr`, `sync`, `pulled`, `pull_error`, `cube_id`, `created`, `deleted`, `kept`, `delete_at`, `delete_error` and `connection_lost`. A failing command is a normal result: its exit code comes back and the Cube is still deleted. If the connection drops while the command runs, `connection_lost` is true, `exit_code` is -1 and nothing is pulled. A failed pull is reported in `pull_error` and never changes `exit_code`. If deleting the Cube fails, `delete_error` says so, because the Cube then still bills until its deadline. A failure after the Cube was made raises `RunJobError` (with `cube_id`, `deleted`, `delete_error`, and the real error as `__cause__`); Ctrl-C deletes the Cube and then raises `KeyboardInterrupt`. Everything that can be checked is checked before the Cube is created, because a Cube bills.

### The exec and files API (without SSH)

**The exec and files API is live on krova.cloud.** It needs an API key created with the **Run commands and access files** permission (`exec_access`); a key without it is refused with 403 `exec_not_enabled_for_key`, and OAuth tokens cannot mint a token. The Cube must be running on a host with the guest gateway, and its image must have the guest daemon. SSH works as before.

`client.guest(cube_id)` runs commands and moves files over HTTPS, with a short-lived token that Krova issues for one Cube (it lasts 5 minutes and works only for that Cube). It needs no SSH key. It is a separate surface: everything above keeps using SSH.

```python
from krova import GuestUnavailableError

try:
    with client.guest(cube_id) as guest:
        result = guest.run(["ls", "-la"], cwd="/srv")
        guest.files.write("hello.txt", "hello")
        process = guest.processes.start("npm start", cwd="/srv/app")
        for chunk in guest.processes.output(process.id, follow=True):
            print(chunk.data.decode(errors="replace"), end="")
except GuestUnavailableError:
    ...  # Not enabled or not reachable for this Cube, and nothing was run: use SSH.
```

- `run` takes `cwd`, `env`, `stdin` (up to 1 MiB), `timeout` (seconds, default 60, at most 24 hours), `on_stdout`, `on_stderr` and `keep_output_bytes`. A string runs through the user's shell; a list runs without one. `exit_code` is -1 when a signal ended the command. A long command is read again from where it stopped when a token expires or the connection drops. If its status cannot be read, for example because the token cannot be renewed, `run` raises `GuestUnknownOutcomeError`, which carries `process_id` and the output so far, and never reports success. Check that process before you run the command again, also over SSH.
- `guest.processes`: `start`, `list`, `get`, `output`, `signal` and `remove`. A process does not depend on your connection.
- `guest.files`: `stat`, `list`, `read`, `write` (up to 100 MiB), `mkdir`, `remove` and `move`. Paths are literal; relative ones start in the login user's home. A transfer must finish before its token ends (at most 5 minutes), so use SFTP for large files.
- A `KrovaError` with code `outcome_unknown` means the operation may have happened: check before you repeat it. `run` and `processes.start` check by the process id themselves.
- Commands, files and processes act as the Cube's login user. A call never wakes or resumes a Cube.
- The agent framework tools below also take a `guest` where they take a shell.

### Docker on a Cube

The `-docker` images ship Docker. `docker_host` returns what your local `docker` command needs to run on a Cube instead of your machine. It writes nothing and never touches your `~/.ssh/config`.

```python
from krova import docker_host

host = docker_host(cube, known_hosts_file="/home/me/.config/krova/docker/known_hosts")
print(host.env)  # DOCKER_HOST=ssh://krova-<cube id>
# Save host.ssh_config in a file of its own and host.known_hosts at known_hosts_file,
# then put "Include <that file>" at the top of ~/.ssh/config.
```

Docker runs the system `ssh` and cannot add `-i`, `-F` or `-o`, so the URL names only an alias and the alias resolves through the config entry, which pins the Cube's host keys with `StrictHostKeyChecking yes` and never forwards your ssh agent (`ForwardAgent no`). `host.url` is `ssh://<alias>`, `host.alias` the `Host` name, `host.ssh_config` the entry and `host.known_hosts` the pinned key lines. Pass `identity_file=` for the private key file. A custom `alias` must be `krova-` followed by up to 57 of `a-z`, `0-9` and `-`, so it can never shadow a host you ssh to yourself. Everything that lands in the config text is checked first, so a hostile address, user, key or path from the API cannot add a line such as `ProxyCommand`. `build_docker_host(info, cube_id, ...)` is the same from a `SshInfo`, and `default_docker_alias(cube_id)` gives the default alias. Bind mounts resolve on the Cube, not on your machine: sync the folder to `/work/<repo>` and mount that path. The Node SDK's `dockerHost` is the twin of this helper.

### What goes over SSH, and what does not

The SSH-backed Python symbols — `CubeShell.run`, `CubeShell.spawn`, `CubeFiles.*`, `sync`, `run_job`, `docker_host` and the phases of `sandbox_up` (the env, secrets and commands it runs on the Cube after the REST calls that create and find it) — go over the Cube's own SSH from your machine and are not REST operations, so `parity.json`, which is keyed by `"METHOD /path"`, cannot list them. The exec and files API above is the REST-backed surface: its data routes are on the Cube's host, listed in `parity-api.json`, and its mint route is in `parity.json`. `parity-ssh.json` lists each SSH-backed symbol with its keywords and the Node function it matches, and `tests/test_parity_ssh.py` fails when one is renamed or dropped or the README stops documenting it. Python has no CLI, MCP server or AI SDK of its own.

### Live output

`run` takes `on_stdout` and `on_stderr`. Each gets the output as `str` pieces while the command runs, and `run` still returns everything at the end. The callbacks run on a reader thread, one per stream, so keep them short and thread-safe. A character split across two pieces is held back until it is whole. If a callback raises, the command is cut off and the exception comes out of `run`.

`run` also takes `max_output_bytes=`: stdout and stderr are each counted on their own, and once one of them has carried more than that many bytes the command is stopped and `OutputLimitError` is raised, as in the Node SDK's `maxOutputBytes`. Leave it out only when you trust the command's output, because everything it prints is held in memory until it ends.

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

The webhook body is JSON: `{"type": "process.exited", "processId", "name", "exitCode", "signal", "startedAt", "exitedAt", "cubeHostname"}`, with `startedAt` and `exitedAt` as UTC `YYYY-MM-DDTHH:MM:SSZ`, `name` and `signal` `null` when there are none, and `signal` set to the signal `processes.kill` was asked to send (the one requested, not proof that it ended the process: a command that handles it and exits later by itself gets `null`). It is sent after `exit` is written. The headers are `Content-Type: application/json`, `X-Krova-Event: process.exited` and `X-Krova-Delivery: <process id>`; the last two are informational metadata and are not covered by the signature. With a `secret` the request is signed exactly like Krova's own webhooks, so the [`@krovacloud/webhook`](https://www.npmjs.com/package/@krovacloud/webhook) verifier and `krova.verify_webhook` accept it: `X-Krova-Signature: t=<unix seconds>,v1=<hex>`, where `v1` is the lowercase hex of `HMAC_SHA256(secret, "<t>." + body)`, covering only the timestamp and raw body, and a receiver should reject a `t` more than 300 seconds old. Verify the raw body and read the signed `type` and `processId` fields from the JSON body for routing and deduplication, not the headers. The signature uses the Cube's clock, so keep it within 5 minutes of the receiver's, or the receiver will reject a correct signature as too old.

The Cube does the sending, from the wrapper that records the exit. It uses `curl` (run with `-q -g`, so no `~/.curlrc` and no URL globbing), else GNU `wget` (a `wget` whose `--version` does not say GNU Wget, such as BusyBox's, is skipped), else `python3`, and it signs with `sha256sum` and `od`, so nothing is installed. It makes up to 3 attempts, waiting 1 s then 5 s, with a 10 s timeout each (`wget` and `python3` also run under `timeout 12` when the Cube has `timeout`), treats anything but a 2xx as a failure, never follows a redirect, then gives up. With a `secret` and no `od`, `sha256sum` or `date` on the Cube it sends nothing and logs `attempt=1 tool=none status=- at=<epoch> reason=missing_<tool>` and then `gave_up`, which `hook` reads as `HookState(delivered=False, status=None, attempts=1)`. Only `https://` URLs are accepted, plus `http://` for `localhost` and `127.0.0.1`. The URL is read the way Node's `new URL` reads it and stored in that form, so `http://127.1/` is accepted as `http://127.0.0.1/`, exactly as in the Node SDK (a host with a percent escape or non-ASCII characters is refused here, where Node would decode it). The secret and the URL go in over stdin into mode 600 files (`hook` and `hook.url` in the process directory) and are never in a command line or in `ps`. When the sender is done, delivered or not, it deletes `hook` (the secret) and `hook.url`; `hook.log` stays. Every attempt is logged to `hook.log` as `attempt=<n> tool=<curl|wget|python3|none> status=<code or -> at=<epoch>` and a final `gave_up at=<epoch>`; `get` and `list` read it into `ProcessInfo.hook`, a `HookState(delivered, status, attempts)`, which is `None` for a process with no webhook. A URL that carries credentials (`https://user:pass@host/...`) raises `ValueError` before anything is sent, because `curl` would show them in `ps`; put a token in the path or query, or use the `secret`. `remove` raises `ProcessError` (the same type as for a running process; there is no separate `ProcessRunning`) while the webhook is still being delivered: the process has exited, `hook.log` shows neither a 2xx nor `gave_up`, and the exit is under two minutes old. After that, a delivery whose sender died no longer blocks it.

`wait_for_port` reads `/proc/net/tcp` and `/proc/net/tcp6` for a LISTEN entry every 250 ms inside one script on the Cube, so a wait is a single round trip however long it takes. `host` is `127.0.0.1` (also `localhost`) or another IPv4 address: a listener on all addresses counts for any host, and one bound to a different address does not. For `127.0.0.1` (and `localhost`) a listener bound to `::1` only also counts. Each part of `host` is a number from 0 to 255 without a leading zero. `PortWaitTimeout` has `port`, `timeout`, `process_id`, `exited`, `exit_code` and `stderr`. When `start` raises it for a timeout the process is still running, so `kill` it by `error.process_id`.

## Agent framework tools

Give an agent three tools bound to one open `CubeShell`: `krova_run(command, cwd=None, timeout=None)`, `krova_read_file(path)` and `krova_write_file(path, content)`. Commands run in the Cube, a Linux VM, over SSH, as the user you connected with, so give each agent a Cube of its own. Each tool returns text. `krova_run` returns the exit code, stdout and stderr, and an error comes back as text starting with `Error:` so the model can react. Stdout, stderr and a file read are each cut at 32 KB, and the result says when they were; pass `max_output_bytes=` to `krova_tools` to change it. You close the shell.

Each framework is an optional extra. `krova[crewai]` and `krova[openai-agents]` need different `openai` majors, so install only one of those two in an environment.

LangChain (`pip install "krova[langchain] @ https://github.com/krovacloud/krova-python/releases/download/v<version>/krova-<version>-py3-none-any.whl"`):

```python
from krova.integrations.langchain import krova_tools

with krova.cubes.connect(cube.id, private_key=key) as shell:
    tools = krova_tools(shell)  # list of BaseTool, for example model.bind_tools(tools)
```

CrewAI (`pip install "krova[crewai] @ https://github.com/krovacloud/krova-python/releases/download/v<version>/krova-<version>-py3-none-any.whl"`):

```python
from crewai import Agent
from krova.integrations.crewai import krova_tools

with krova.cubes.connect(cube.id, private_key=key) as shell:
    coder = Agent(role="Engineer", goal="Fix the build", backstory="...", tools=krova_tools(shell))
```

OpenAI Agents SDK (`pip install "krova[openai-agents] @ https://github.com/krovacloud/krova-python/releases/download/v<version>/krova-<version>-py3-none-any.whl"`):

```python
from agents import Agent, Runner
from krova.integrations.openai_agents import krova_tools

with krova.cubes.connect(cube.id, private_key=key) as shell:
    agent = Agent(name="Engineer", instructions="Fix the build.", tools=krova_tools(shell))
    result = Runner.run_sync(agent, "Run the tests in /srv/app")
```

## Errors

A failed call raises `krova.KrovaError` with `status`, `code`, `message`, `request_id`, `body` (the parsed JSON response, or `None`) and `headers` (the response headers, case-insensitive, empty for an error the SDK raised itself). `code` is set only when the API sends one, in an `X-Error-Code` header, in an `{"error": {"code": ...}}` body or as `code` beside the error text (`{"error": "...", "code": "cube_paused"}`); most errors have no code. `request_id` is read from an `X-Request-Id` response header. The Krova API does not send that header today, so `request_id` is `None`. When you contact [support](https://krova.cloud/contact), give the `message`, `status`, the Cube id and the time of the call. Deleting a Cube with termination protection raises `TerminationProtectedError` (a `KrovaError` with status 409 and code `termination_protected`) with `cube_id` and, when the API says, `changed_at` and `changed_by`. The refusals of the Sandbox Pool and monthly Cube billing raise typed errors, listed under [Billing](#billing-the-sandbox-pool-and-monthly-cubes). An API key limited to one Cube gets 403 with code `forbidden_cube_scoped_key` on Space-wide calls such as `templates.list` and `snapshots.set_template`, and may still read its Space (`get_space`) and call the hosted MCP.

Status 429 means you hit a limit. Every authenticated call, reads included, counts toward 600 requests per 60 seconds per API key. Changes are also limited per space, to 600 per 60 seconds, and starting, stopping, pausing and resuming have no per-space limit of their own. A space that already ran hourly Cubes is instead limited to its Running Cubes limit a minute (never fewer than 10), with starts and stops counted apart from other changes. Setting the Sandbox Pool, promote, migrate, convert, and a monthly create or monthly resize that may charge the saved card also share a budget of 20 an hour per space. Creating a Cube has its own per-Space limit, which stops abuse and counts deleted Cubes too, so deleting a Cube does not free a slot.

Every 429 carries a `Retry-After` header with the seconds to wait, and `KrovaError.headers` keeps it (`error.headers.get("retry-after")`), as it keeps `Idempotency-Replayed` on a replayed answer.

The SDK retries a call that got a 429 or a 503: `Krova(max_retries=2)` is the default, and `0` turns it off. Each retry waits for the `Retry-After` the API sent (seconds or an HTTP date), or else 0.5 s, then 1 s, then 2 s and so on, and never more than 10 s, even when the server asks for longer. A retry sends the same request with the same body and `Idempotency-Key`. When the retries run out, the last answer is raised as the `KrovaError`. A 429 is always retried. A 503 is not proof that nothing was done, so on a call that creates a Cube or moves money (create, `pool.set`, `promote`, `convert`, `migrate` and `resize`) it is retried only when the call carries an `idempotency_key` (or, for `pool.set`, a `request_id`), as in the Node SDK; pass one from any code that repeats these calls itself. `cubes.create` does that for you: with no `idempotency_key` it sends a fresh one of its own, so a retry after a 503 can never make a second Cube or charge a monthly Cube twice. Other statuses and network errors (a refused connection, a timeout) are not retried, so a request that may have reached the API is not sent twice.

`wait_until_running` raises `WaitTimeoutError` on timeout and `CubeFailedError` if the Cube ends up in `error`, `deleted`, `stopped`, `stopping` or `paused`. Both are `KrovaError` subclasses, as are `TerminationProtectedError`, `ExtendRefusedError` (`reason` is `"no-deadline"` or `"earlier"`; nothing was sent), `SshError`, `RunJobError` and, through `SshError`, `HostKeyMismatchError`, `PrivateKeyError`, `RunTimeoutError`, `ProcessError`, `PortWaitTimeout`, `SyncError` and the file errors `SshFileError`, `SshFileNotFoundError` and `SshPermissionError`. Catch `SshError` for anything that went wrong over the Cube's own SSH; its messages name the path or the Cube and never hold a key or a secret. The sandbox layer adds `SpecError` (also a `ValueError`, with `issues`; `SecretsError` is one), `SandboxError`, `SandboxUpError` and `SandboxDownError`, all `KrovaError` subclasses in `krova.sandbox`, and `RemoteCommandError`, an `SshError`. `KrovaWebhookError`, raised by `verify_webhook_or_raise`, is a plain `Exception` and not a `KrovaError`, because no API call failed.

## Development

```bash
uv sync
uv run ruff check .
uv run pytest
```

The framework adapter tests skip when their framework is not installed. To run one, sync with its extra, for example `uv sync --extra langchain && uv run pytest tests/test_integration_langchain.py`.

The HTTP layer in `krova/_generated/` is generated from `openapi.json` with a pinned `openapi-python-client`, and then `scripts/open_enums.py` gives every enum that comes back in a response a `_missing_` hook (`krova/_open_enums.py`), so a value the SDK does not list reads as the text the API sent; request-body enums stay closed, so a wrong argument is still refused before anything is sent. Do not edit the folder by hand. To refresh it:

```bash
curl -fsSL https://krova.cloud/api/v1/openapi.json -o openapi.json
scripts/generate.sh
```

CI keeps three things in step. `scripts/check_openapi_drift.py` fails when `openapi.json` no longer matches the live spec (exit 1; exit 2 means it could not reach the spec, which is a warning and never a pass). A step regenerates `krova/_generated` and fails on any diff. `tests/test_parity.py` fails when an operation or option in `openapi.json` has no Python method or keyword in `parity.json`. When the snapshot is ahead of the live API, `openapi-pending.json` lists the spec pointers allowed to differ; empty it after the API deploys.

The hand-written API is `krova/client.py`, one module per resource (`cubes.py`, `pool.py`, `domains.py`, `previews.py`, `tcp_mappings.py`, `snapshots.py`, `templates.py`, `backups.py`, `imports.py`, `webhooks.py`, `catalog.py`, `apps.py`, `space_env.py`, `deployments.py`, `projects.py`, `databases.py`, `schedules.py` and `billing.py`), `krova/app_models.py`, `krova/webhook_verify.py` (the signature verifier), `krova/webhook_events.py` (the `WebhookEvent` type, written by `scripts/gen_webhook_events.py`; `scripts/generate.sh` runs it), `krova/models.py`, `krova/shell.py`, `krova/processes.py`, `krova/sync.py`, `krova/jobs.py`, `krova/docker.py`, `krova/errors.py` and the `krova/sandbox/` package (the spec reader, hash, secrets, `sandbox_up`, `sandbox_down` and `sandbox_status`, with the shipped schema `krova-spec-v1.json`). `scripts/check_spec_drift.py` compares the schema and `tests/data/node-vectors.json` with krova-node's files; CI runs it and treats exit 2 (could not reach them) as a warning, never as a pass. The tests in `tests/test_live_exec.py`, `tests/test_processes.py`, `tests/test_sync.py` and `tests/test_run_job.py` run real shell commands behind a local SSH server (`tests/exec_server.py`), `tests/test_sandbox_up.py` does the same behind a mock Krova API (`tests/sandbox_fixture.py`), and `tests/test_sshd.py`, `tests/test_files_sshd.py`, `tests/test_sync_sshd.py` and `tests/test_sandbox_sshd.py` use a real OpenSSH `sshd` when one is installed and skip otherwise; `setsid` is Linux only, so the process tests skip on macOS, and the sync tests need `sha256sum`, which macOS lacks, so run them in a Linux container there. `tests/test_parity_ssh.py` keeps `parity-ssh.json` (the features that go over SSH and have no REST operation) in step with the code and this README.

## Releasing

A merge to `main` that changes the package releases a new version on its own, and nobody edits a version or pushes a tag. After CI passes on the merge, the `Release` workflow takes the highest final `vX.Y.Z` tag and decides. If `version` in `pyproject.toml` is above that tag, it releases exactly that version, which is how a minor or major bump is made on purpose. Otherwise, if a file that goes into the package changed since the tag's commit (anything under `krova/`, plus `pyproject.toml` and `LICENSE`), it releases the tag's version with the patch number plus one. A merge that only touches `tests/`, `scripts/`, `.github/`, `uv.lock`, `README.md` or other documents releases nothing; the README names no version, so editing it alone is not worth a release, and it reaches the package page with the next one. The release is a GitHub Release with the wheel, the sdist and a `SHA256SUMS` file, and it creates the tag on the commit CI passed on. The notes lead with the wheel install command and list the merged pull request titles since the previous release. An existing tag is never moved.

The `version` in `pyproject.toml` is a floor, not the released version. The workflow writes the released version into its own checkout before `uv build`, so the wheel and sdist report it, and it never commits that back, because `main` only takes pull requests. So `pyproject.toml` can say `0.7.0` while `v0.7.4` is out, for example. To make a minor or major release, set `version` above the latest tag in `pyproject.toml` and `uv.lock` (run `uv lock`) in a pull request. Installing from the tag's source builds from that floor, so pip reports the floor version for it; the wheel and sdist attached to the release report the released version.

A pre-release such as `0.8.0rc1` above the latest final tag is released once and published as a GitHub pre-release. After that it is still above the latest final tag and already released, so no merge releases anything until `version` in `pyproject.toml` is raised to a version that has no tag yet. The plan job prints a `::warning::` annotation on every run while that is the case.

If a release fails partway, look at the Releases page. `gh release create` with attached files first makes a draft release, uploads each file and then publishes it, in separate steps (`gh release create --help`), so a failure in between can leave a draft. It is not confirmed here whether `gh release view`, which the plan job uses, finds a draft, or whether the tag exists at that point, so check both the draft and the tags. Delete the draft (`gh release delete <tag>`, or on the Releases page) and re-run the failed `Release` workflow run.

Pushing a tag by hand still works: a `vX.Y.Z` tag with no release yet is released as that version, whatever `pyproject.toml` says, as long as the tag's commit is on `origin/main`. A tag on any other commit releases nothing, and a tag that is not in `main`'s history is never used as the base for the next patch version. The release decision lives in `scripts/release_plan.py` and the version injection in `scripts/set_version.py`, with tests in `tests/test_release_plan.py` and `tests/test_set_version.py`.

## License

MIT, see [LICENSE](LICENSE).
