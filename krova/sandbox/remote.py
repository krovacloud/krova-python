"""Shell pieces that run on the Cube.

Nothing here ever holds a secret value: values go to the Cube on stdin, and these are the commands
that receive them.
"""

from __future__ import annotations

import shlex
from collections.abc import Callable, Mapping, Sequence

from ..errors import RunTimeoutError, SshError
from ..shell import CubeShell
from .secret import SecretMasker, shell_quote
from .types import Command

# The folder on the Cube that holds the files this tool writes.
KROVA_DIR = ".krova"

_TAIL_CHARS = 2000


def remote_path(path: str) -> str:
    """``~/x`` and ``~`` become words a shell expands to the login user's home; anything else is
    quoted."""
    if path == "~":
        return '"$HOME"'
    if path.startswith("~/"):
        return f'"$HOME"/{shell_quote(path[2:])}'
    return shell_quote(path)


# Loads the variables of ``env`` and of the secrets file, for the phases that may see them.
_LOAD_ENV = (
    f'set -a; for f in env secrets.env; do [ -r "$HOME/{KROVA_DIR}/$f" ] '
    f'&& . "$HOME/{KROVA_DIR}/$f"; done; set +a'
)


def command_script(command: str | Sequence[str], workdir: str, load_env: bool) -> str:
    """One command, as the script that ``/bin/sh -c`` runs: load the files, enter the workdir,
    run it. A list runs with no shell."""
    body = (
        command if isinstance(command, str) else "exec " + " ".join(shlex.quote(a) for a in command)
    )
    head = f"{_LOAD_ENV}\n" if load_env else ""
    where = remote_path(workdir)
    return f"{head}mkdir -p {where} && cd {where} || exit 1\n{body}"


def expand_command(command: Command) -> list[tuple[str, str | list[str]]]:
    """The commands of a command spec as ``(name, command)`` pairs. A map runs in parallel."""
    if isinstance(command, str | list):
        return [("", command)]
    return list(command.items())


class RemoteCommandError(SshError):
    """A command on the Cube failed, or timed out.

    ``tail`` is the last part of its stderr (or stdout when stderr is empty), already masked.
    """

    def __init__(
        self,
        *,
        exit_code: int | None,
        timed_out: bool,
        tail: str,
        command_name: str = "",
        timeout: float = 0.0,
    ) -> None:
        who = f'command "{command_name}" ' if command_name else ""
        if timed_out:
            how = f"timed out after {timeout:g}s"
        elif exit_code is None or exit_code < 0:
            how = "ended without an exit code"
        else:
            how = f"failed with exit code {exit_code}"
        super().__init__(f"{who}{how}" + (f": {tail}" if tail else ""))
        self.exit_code = exit_code
        self.timed_out = timed_out
        self.tail = tail
        self.command_name = command_name


def _tail_of(text: str) -> str:
    stripped = text.strip()
    return stripped if len(stripped) <= _TAIL_CHARS else "..." + stripped[-_TAIL_CHARS:]


def run_script(
    shell: CubeShell,
    script: str,
    *,
    timeout: float,
    mask: SecretMasker,
    stdin: bytes | None = None,
    env: Mapping[str, str] | None = None,
    on_output: Callable[[str, str], None] | None = None,
    command_name: str = "",
) -> str:
    """Run a script with ``/bin/sh -c`` and raise ``RemoteCommandError`` unless it exits 0.

    Output reaches ``on_output(stream, text)`` and the error only after masking. Returns stdout.
    """

    # One rolling mask per stream, so a value that arrives in two chunks is still found.
    masks = {"stdout": mask.stream(), "stderr": mask.stream()}

    def forward(stream: str) -> Callable[[str], None] | None:
        if on_output is None:
            return None

        def emit(text: str) -> None:
            safe = masks[stream].feed(text)
            if safe:
                on_output(stream, safe)

        return emit

    timed_out = False
    result = None
    try:
        result = shell.run(
            ["/bin/sh", "-c", script],
            env=env,
            timeout=timeout,
            on_stdout=forward("stdout"),
            on_stderr=forward("stderr"),
            stdin=stdin,
        )
    except RunTimeoutError:
        # Raised below, outside this block: the timeout error holds what the command printed,
        # and that must not hang on the new error as its context.
        timed_out = True
    if on_output is not None:
        # What the masks held back, now that no more can come.
        for name, held in masks.items():
            rest = held.flush()
            if rest:
                on_output(name, rest)
    if timed_out:
        raise RemoteCommandError(
            exit_code=None, timed_out=True, tail="", command_name=command_name, timeout=timeout
        )
    assert result is not None
    if result.exit_code != 0:
        text = result.stderr if result.stderr.strip() else result.stdout
        raise RemoteCommandError(
            exit_code=result.exit_code,
            timed_out=False,
            # Masked whole, then cut: a cut first could leave half a value that no longer matches.
            tail=_tail_of(mask(text)),
            command_name=command_name,
        )
    return result.stdout


def write_file_script(path: str, mode: str) -> str:
    """Write a file on the Cube from stdin: to a temporary name first, then renamed, with the mode
    set before the rename, so a reader never sees a half-written or wide-open file. When the folder
    is not writable by the login user, ``sudo -n`` does it."""
    return "\n".join(
        [
            f"p={remote_path(path)}",
            'd=$(dirname "$p")',
            'if mkdir -p "$d" 2>/dev/null && [ -w "$d" ]; then S=; else S="sudo -n"; fi',
            '$S mkdir -p "$d" || exit 1',
            """$S sh -c 'umask 077; cat > "$1"' sh "$p.krova-tmp" || exit 1""",
            f'$S chmod {mode} "$p.krova-tmp" && $S mv -f "$p.krova-tmp" "$p"',
        ]
    )


# The lines added to ``~/.profile`` once, so a login shell loads the env files too.
_PROFILE_LINES = " ".join(
    [
        "'# krova-sandbox-env: variables and secrets from krova.yaml'",
        "'set -a'",
        f"""'[ -r "$HOME/{KROVA_DIR}/env" ] && . "$HOME/{KROVA_DIR}/env"'""",
        f"""'[ -r "$HOME/{KROVA_DIR}/secrets.env" ] && . "$HOME/{KROVA_DIR}/secrets.env"'""",
        "'set +a'",
    ]
)

# The script that makes ``~/.krova`` (mode 0700) and hooks the env files into login shells once.
PREPARE_SCRIPT = "\n".join(
    [
        "umask 077",
        f'mkdir -p "$HOME/{KROVA_DIR}" && chmod 700 "$HOME/{KROVA_DIR}" || exit 1',
        """if ! grep -qs 'krova-sandbox-env' "$HOME/.profile" 2>/dev/null; then""",
        f"""  printf '%s\\n' {_PROFILE_LINES} >> "$HOME/.profile\"""",
        "fi",
    ]
)


def write_krova_file_script(name: str) -> str:
    """The script that stores ``stdin`` as ``~/.krova/<name>`` with mode 0600."""
    target = f'"$HOME/{KROVA_DIR}/{name}"'
    return "\n".join(
        [
            "umask 077",
            f"cat > {target}.new || exit 1",
            f"chmod 600 {target}.new && mv -f {target}.new {target}",
        ]
    )


def marker_exists(name: str) -> str:
    """Exit 0 when a marker file exists."""
    return f'test -f "$HOME/{KROVA_DIR}/{name}"'


def write_marker(name: str, text: str) -> str:
    """Store ``text`` (not a secret) as a marker."""
    return f"printf '%s\\n' {shell_quote(text)} > \"$HOME/{KROVA_DIR}/{name}\""
