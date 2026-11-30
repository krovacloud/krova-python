# krova-python

The Python SDK for [Krova Cloud](https://krova.cloud). Create and manage Cubes, run commands in them and move files, from your own code or from an AI agent.

- Cubes: create, get, list, rename, resize, set idle auto-stop, delete, power off, read SSH details and wait until running.
- Sandboxes: Cubes that delete themselves after a deadline, when stopped or when idle, with labels to find them again.
- Run commands and move files over the Cube's own SSH, with host keys checked on every connection.
- Tools for LangChain, CrewAI and the OpenAI Agents SDK, so an agent gets a Linux machine to work in.

Also in Node: [`@krovacloud/sdk`](https://www.npmjs.com/package/@krovacloud/sdk), [`@krovacloud/cli`](https://www.npmjs.com/package/@krovacloud/cli) and [`@krovacloud/mcp`](https://www.npmjs.com/package/@krovacloud/mcp). The REST API is documented at [krova.cloud/docs/api](https://krova.cloud/docs/api).

## Install

Python 3.11 or newer. The current release is `v0.1.2`.

```bash
pip install "krova @ git+https://github.com/krovacloud/krova-python@v0.1.2"
```

Or install the wheel attached to the release:

```bash
pip install "https://github.com/krovacloud/krova-python/releases/download/v0.1.2/krova-0.1.2-py3-none-any.whl"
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

`image` is an id from the images catalog (`GET /api/v1/images`), for example `ubuntu-24.04` or `ubuntu-24.04-docker`. `create` also takes `region`, `user_data` (a cloud-init script), `termination_protection`, `idle_timeout_minutes`, the [sandbox options](#sandboxes) and `idempotency_key`.

## Cubes

| Call | What it does |
| --- | --- |
| `krova.cubes.create(...)` | Create a Cube; it starts out `pending`. |
| `krova.cubes.get(id)` | Get one Cube. |
| `krova.cubes.list(labels=None)` | List the Space's Cubes; `labels={"team": "ml"}` keeps only the Cubes that carry every pair. |
| `krova.cubes.rename(id, name)` | Rename the Cube and return it. |
| `krova.cubes.resize(id, vcpu=..., ram_gb=..., disk_gb=...)` | Queue a resize of the sizes you pass. Returns the queued job: `job_id`, `is_live`, `requires_restart`, `previous` and `requested`. |
| `krova.cubes.set_idle_timeout(id, minutes)` | Set the idle auto-stop timeout (10 to 10080 minutes), or pass `None` to turn it off. |
| `krova.cubes.set_delete_after(id, minutes)` | Set the deletion deadline (5 to 43200 minutes from now), or pass `None` to remove it. Calling it again is the keep-alive. |
| `krova.cubes.set_sandbox(id, on)` | Turn the sandbox shortcut on or off. |
| `krova.cubes.set_labels(id, labels)` | Replace the Cube's labels; `{}` clears them. |
| `krova.cubes.ssh(id)` | Read the Cube's SSH host, port, user and host keys. |
| `krova.cubes.connect(id, private_key=...)` | Open an SSH connection to run commands and move files. |
| `krova.cubes.power_off(id)` | Power the Cube off. |
| `krova.cubes.delete(id)` | Delete the Cube. |

A `Cube` has `id`, `name`, `state`, `public_ipv4`, `ssh_user`, `idle_timeout_minutes`, `last_active_at` and the sandbox fields `sandbox`, `delete_after`, `delete_at`, `delete_when_stopped`, `idle_action`, `auto_snapshots`, `backup_on_delete` and `labels`, and the same actions as methods: `cube.refresh()`, `cube.rename(name)`, `cube.resize(...)`, `cube.set_idle_timeout(minutes)`, `cube.set_delete_after(minutes)`, `cube.set_sandbox(on)`, `cube.set_labels(labels)`, `cube.ssh()`, `cube.connect(...)`, `cube.power_off()`, `cube.delete()` and `cube.wait_until_running(timeout=300)`.

The SDK covers Cubes, the SSH session into them and the agent tools built on it. It has no calls for waking or restarting a Cube, domains, snapshots, TCP mappings, backups, webhooks, imports, the images and regions catalogs, or turning termination protection on or off after create. Use the [REST API](https://krova.cloud/docs/api) or the `@krovacloud/cli` for those.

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

The sandbox fields on a `Cube` read `None` when the API did not send them, as an API that has not been updated yet does not, so the SDK never raises on an older API's Cube. `cube.sandbox` is true when the Cube will delete itself in any of these ways, so it says nothing about snapshots or the delete backup: read `auto_snapshots` and `backup_on_delete`. `delete_after` is the number of minutes the deadline was set to and does not count down; `delete_at` is the deadline. A Cube that is resizing, moving or taking a snapshot at the deadline is deleted once it finishes.

A Cube with `termination_protection` can't have an auto-delete: the API answers 400, and a PATCH that sets a deadline on a protected Cube fails the same way. `set_sandbox(True)` and a repeated `set_delete_after` move the deadline every time, and `set_sandbox(True)` also turns snapshots and the delete backup off again. `set_labels` replaces every label, so send the pairs you want to keep. A sandbox option on a Cube that is already being deleted raises status 409. `list(labels=...)` raises status 503 while Krova is still applying an update that adds labels; it never returns the unfiltered list, so try again in a minute.

After create, the SDK changes the deadline, the sandbox shortcut and the labels. `delete_when_stopped`, `idle_action`, `auto_snapshots` and `backup_on_delete` can be changed with a PATCH to the [REST API](https://krova.cloud/docs/api). The SDK has no webhook client, so it models no webhook event types.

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

## Agent framework tools

Give an agent three tools bound to one open `CubeShell`: `krova_run(command, cwd=None, timeout=None)`, `krova_read_file(path)` and `krova_write_file(path, content)`. Commands run in the Cube, a Linux VM, over SSH, as the user you connected with, so give each agent a Cube of its own. Each tool returns text. `krova_run` returns the exit code, stdout and stderr, and an error comes back as text starting with `Error:` so the model can react. Stdout, stderr and a file read are each cut at 32 KB, and the result says when they were; pass `max_output_bytes=` to `krova_tools` to change it. You close the shell.

Each framework is an optional extra. `krova[crewai]` and `krova[openai-agents]` need different `openai` majors, so install only one of those two in an environment.

LangChain (`pip install "krova[langchain] @ git+https://github.com/krovacloud/krova-python@v0.1.2"`):

```python
from krova.integrations.langchain import krova_tools

with krova.cubes.connect(cube.id, private_key=key) as shell:
    tools = krova_tools(shell)  # list of BaseTool, for example model.bind_tools(tools)
```

CrewAI (`pip install "krova[crewai] @ git+https://github.com/krovacloud/krova-python@v0.1.2"`):

```python
from crewai import Agent
from krova.integrations.crewai import krova_tools

with krova.cubes.connect(cube.id, private_key=key) as shell:
    coder = Agent(role="Engineer", goal="Fix the build", backstory="...", tools=krova_tools(shell))
```

OpenAI Agents SDK (`pip install "krova[openai-agents] @ git+https://github.com/krovacloud/krova-python@v0.1.2"`):

```python
from agents import Agent, Runner
from krova.integrations.openai_agents import krova_tools

with krova.cubes.connect(cube.id, private_key=key) as shell:
    agent = Agent(name="Engineer", instructions="Fix the build.", tools=krova_tools(shell))
    result = Runner.run_sync(agent, "Run the tests in /srv/app")
```

## Errors

A failed call raises `krova.KrovaError` with `status`, `code`, `message`, `request_id` and `body` (the parsed JSON response, or `None`). `code` is set only when the API sends one, in an `X-Error-Code` header or in an `{"error": {"code": ...}}` body; most errors have no code. `request_id` is read from an `X-Request-Id` response header. The Krova API does not send that header today, so `request_id` is `None`. When you contact [support](https://krova.cloud/contact), give the `message`, `status`, the Cube id and the time of the call. Deleting a Cube with termination protection raises the error with status 409 and code `termination_protected`.

Status 429 means you hit a limit. Each API key may make 600 requests per minute. Each Space also has limits set by its plan, counted per Space and not per API key or per address. Starting and stopping Cubes share one per-minute limit of 10, 10, 30, 150 and 500 for the Free, Lite, Hobby, Scale and Fleet plans, and other changes (snapshots, resizing, domains, backups, webhooks and the like) have a separate per-minute limit of the same size. Creating a Cube, including importing, cloning and redeploying one, has a per-minute limit of 5, 10, 60, 300 and 600 for those plans and a per-month limit of 100 on Free, 1,000 on Lite, and no cap on Hobby, Scale and Fleet. Deleted Cubes count toward the create limits, so deleting a Cube does not free a slot.

Every 429 carries a `Retry-After` header with the seconds to wait, but `KrovaError` does not keep response headers. For a create over its limit, `message` names the plan and the allowance. On a plan that allows no new Cubes the header is left out, because waiting does not help. The SDK does not retry for you, so back off before you call again.

`wait_until_running` raises `WaitTimeoutError` on timeout and `CubeFailedError` if the Cube ends up in `error`, `deleted`, `stopped` or `stopping`. Both are `KrovaError` subclasses, as are `HostKeyMismatchError`, `PrivateKeyError` and `RunTimeoutError`.

## Development

```bash
uv sync
uv run ruff check .
uv run pytest
```

The framework adapter tests skip when their framework is not installed. To run one, sync with its extra, for example `uv sync --extra langchain && uv run pytest tests/test_integration_langchain.py`.

The HTTP layer in `krova/_generated/` is generated from `openapi.json` with a pinned `openapi-python-client`. Do not edit it by hand. `scripts/generate.sh` generates from a copy of the spec where the sandbox fields of the Cube are optional (`scripts/relax_cube_fields.py`), and `tests/test_cubes_sandbox.py` fails if a Cube without them stops parsing. To refresh it:

```bash
curl -fsSL https://krova.cloud/api/v1/openapi.json -o openapi.json
scripts/generate.sh
```

The hand-written API is `krova/client.py`, `krova/cubes.py`, `krova/shell.py` and `krova/errors.py`.

## Releasing

Bump `version` in `pyproject.toml`, merge, then push a tag that matches it, for example `v0.1.3`. The `Release` workflow builds the wheel and sdist, checks the tag against `pyproject.toml`, and attaches both to a GitHub Release with a `SHA256SUMS` file.

## License

MIT, see [LICENSE](LICENSE).
