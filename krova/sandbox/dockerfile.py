"""The Dockerfile subset that describes a template build: FROM, ARG, ENV, WORKDIR, RUN, COPY.

This is a reader for a text format, not a Docker build. Nothing here talks to Docker: the steps
run as shell commands on a builder Cube, as the login user, so RUN needs sudo where Docker would
have run it as root. There are no layers: one snapshot is taken after the last step.

A port of krova-node's ``packages/sdk/src/spec/dockerfile.ts``; the shared vectors in
``tests/data/node-vectors.json`` pin the exact script text both write.
"""

from __future__ import annotations

import json
import os
import posixpath
import re
import stat
from dataclasses import dataclass, replace
from typing import Literal

from .load import _confined_path
from .types import SandboxSpec, SpecError, SpecFile, SpecIssue

# JavaScript's ``\s``, which the Node reader uses for every trim and split. Python's differs:
# it has U+001C to U+001F and U+0085, and lacks U+FEFF.
_JS_SPACE = (
    "\\t\\n\\v\\f\\r \\u00a0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000\\ufeff"
)
_SPACE = re.compile(f"[{_JS_SPACE}]")
_SPACES = f"[{_JS_SPACE}]"
_TRAILING = re.compile(f"{_SPACES}+$")
_LEADING = re.compile(f"^{_SPACES}+")
_COMMENT = re.compile(f"^{_SPACES}*#")
_DIRECTIVE = re.compile(f"^{_SPACES}*#{_SPACES}*(syntax|escape|check){_SPACES}*=", re.I)
_INSTRUCTION = re.compile(f"^([^{_JS_SPACE}]+)(?:{_SPACES}+([\\s\\S]*))?$")

_SUPPORTED = "FROM, ARG, ENV, WORKDIR, RUN and COPY"

_HINTS = {
    "CMD": "what runs when the Cube starts belongs in the spec's start step",
    "ENTRYPOINT": "what runs when the Cube starts belongs in the spec's start step",
    "EXPOSE": "ports belong in the spec's ports",
    "ADD": "use COPY for a file on this machine, or RUN curl for a download",
    "USER": "RUN steps run as the Cube's login user; use sudo where a step needs root",
    "VOLUME": "a Cube has one disk and no volumes",
    "LABEL": "a template carries labels from the spec hash, not from the Dockerfile",
    "HEALTHCHECK": "use the spec's ready check",
    "SHELL": "RUN steps always use /bin/sh",
    "ONBUILD": "there is no child build to trigger",
    "STOPSIGNAL": "a Cube is a virtual machine, not a container",
    "MAINTAINER": "it has no effect on a build",
}

# Names that mean a secret. A template holds everything it was built with, and anyone who can
# clone it can read it.
_SECRET_NAME = re.compile(
    r"(SECRET|PASSWORD|PASSWD|TOKEN|API[_-]?KEY|PRIVATE[_-]?KEY|CREDENTIAL|ACCESS[_-]?KEY)", re.I
)

_VAR_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_IMAGE_ID = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
_IMAGE_TAG = re.compile(r"^([a-z0-9][a-z0-9._-]*):([a-z0-9][a-z0-9._-]*)$")


def looks_like_secret_name(name: str) -> bool:
    """True when an environment variable name looks like it holds a secret."""
    return _SECRET_NAME.search(name) is not None


def _trim(text: str) -> str:
    return _TRAILING.sub("", _LEADING.sub("", text))


def _shell_quote(arg: str) -> str:
    """POSIX single-quote escape, always quoted, exactly as Node's ``shellQuote`` writes it."""
    if "\0" in arg:
        raise ValueError("Shell arguments cannot contain a NUL byte.")
    return "'" + arg.replace("'", "'\\''") + "'"


@dataclass(frozen=True)
class DockerfileStep:
    """One step of a parsed Dockerfile, with the line it came from (1 based)."""

    kind: Literal["arg", "env", "workdir", "run", "copy"]
    line: int
    name: str | None = None
    value: str | None = None
    path: str | None = None
    command: str | list[str] | None = None
    src: str | None = None
    dest: str | None = None
    chmod: str | None = None


@dataclass(frozen=True)
class ParsedDockerfile:
    """A Krova image id from FROM and the steps after it, in order."""

    from_: str
    steps: list[DockerfileStep]


@dataclass(frozen=True)
class DockerfileSetup:
    """What a Dockerfile bakes into a template."""

    image: str
    files: list[SpecFile]
    setup: str


class DockerfileError(SpecError):
    """A Dockerfile this tool does not accept. The message names the line and what to do."""

    def __init__(self, line: int, message: str) -> None:
        super().__init__([SpecIssue("/dockerfile", f"line {line}: {message}")])
        self.line = line


def _logical_lines(text: str) -> list[tuple[int, str]]:
    """Join backslash continuations, drop blank and comment lines, refuse parser directives."""
    out: list[tuple[int, str]] = []
    current: list | None = None  # [line, text]
    body = text[1:] if text.startswith("\ufeff") else text
    for index, raw in enumerate(re.split(r"\r?\n", body)):
        line = index + 1
        if _COMMENT.match(raw):
            if current is None and not out and _DIRECTIVE.match(raw):
                raise DockerfileError(
                    line,
                    "parser directives (# syntax, # escape, # check) are not supported. "
                    "Remove the line.",
                )
            continue
        if _trim(raw) == "":
            continue
        trimmed = _TRAILING.sub("", raw)
        continues = trimmed.endswith("\\")
        piece = trimmed[:-1] if continues else trimmed
        if current is None:
            current = [line, _LEADING.sub("", piece)]
        else:
            current[1] += piece
        if not continues:
            out.append((current[0], current[1]))
            current = None
    if current is not None:
        out.append((current[0], current[1]))
    return out


def _split_raw(text: str, line: int) -> list[str]:
    """Split on unquoted whitespace, keeping each word as written (quotes included)."""
    words: list[str] = []
    word = ""
    quote: str | None = None
    i = 0
    while i < len(text):
        c = text[i]
        if quote is not None:
            word += c
            if c == "\\" and quote == '"' and i + 1 < len(text):
                i += 1
                word += text[i]
            elif c == quote:
                quote = None
            i += 1
            continue
        if c in "\"'":
            quote = c
            word += c
        elif c == "\\" and i + 1 < len(text):
            word += c + text[i + 1]
            i += 1
        elif _SPACE.match(c):
            if word != "":
                words.append(word)
            word = ""
        else:
            word += c
        i += 1
    if quote is not None:
        which = "double" if quote == '"' else "single"
        raise DockerfileError(line, f"a {which} quote is never closed.")
    if word != "":
        words.append(word)
    return words


def _unquote(raw: str, line: int, where: str) -> str:
    """The value a word stands for, quotes and escapes resolved. A ``$`` that would be
    expanded is refused."""
    out: list[str] = []
    quote: str | None = None
    i = 0
    while i < len(raw):
        c = raw[i]
        if quote == "'":
            if c == "'":
                quote = None
            else:
                out.append(c)
            i += 1
            continue
        if c == "\\":
            nxt = raw[i + 1] if i + 1 < len(raw) else None
            if nxt is None:
                out.append(c)
            elif quote == '"':
                if nxt in ('"', "\\", "$"):
                    out.append(nxt)
                    i += 1
                else:
                    out.append(c)
            else:
                out.append(nxt)
                i += 1
            i += 1
            continue
        if c == "$":
            raise DockerfileError(
                line,
                f'variable substitution ("$") is not supported in {where}. Write the value '
                "out, or escape the dollar sign as \\$.",
            )
        if quote == '"':
            if c == '"':
                quote = None
            else:
                out.append(c)
        elif c in "\"'":
            quote = c
        else:
            out.append(c)
        i += 1
    return "".join(out)


def _check_var_name(name: str, line: int, instruction: str) -> None:
    if not _VAR_NAME.fullmatch(name):
        raise DockerfileError(
            line,
            f'{instruction} name "{name}" is not a valid name: use letters, digits and '
            "underscores, not starting with a digit.",
        )
    if looks_like_secret_name(name):
        raise DockerfileError(
            line,
            f"{instruction} {name} looks like a secret. A template holds everything it was "
            "built with, and anyone who can clone it can read it, so a secret never goes into "
            "a build. Pass it at run time as a spec secret instead.",
        )


def _image_of(ref: str, line: int) -> str:
    if _IMAGE_ID.fullmatch(ref):
        return ref
    tag = _IMAGE_TAG.fullmatch(ref)
    if tag:
        return f"{tag.group(1)}-{tag.group(2)}"
    raise DockerfileError(
        line,
        f'FROM "{ref}" is not a Krova image. Use an image id such as ubuntu-24.04 or '
        "ubuntu-24.04-docker, or a tag such as ubuntu:24.04 (which means ubuntu-24.04).",
    )


def _json_strings(text: str, line: int, instruction: str) -> list[str] | None:
    if not text.startswith("["):
        return None
    try:
        parsed = json.loads(text)
    except ValueError:
        raise DockerfileError(
            line, f"{instruction} looks like the list form but is not valid JSON."
        ) from None
    if (
        not isinstance(parsed, list)
        or not parsed
        or not all(isinstance(item, str) for item in parsed)
    ):
        raise DockerfileError(
            line, f"{instruction} in list form takes a non-empty list of strings."
        )
    return parsed


def _resolve(base: str | None, path: str) -> str:
    return posixpath.normpath(posixpath.join(base or "/", path))


def parse_dockerfile(text: str) -> ParsedDockerfile:
    """Read a Dockerfile of the supported subset.

    Raises :class:`DockerfileError` for anything else: another instruction, a second FROM
    (multi-stage), a flag this tool cannot honor, a variable substitution, an ENV or ARG whose
    name looks like a secret, or a COPY after a RUN. Paths in COPY stay as written (sources) or
    are made absolute with WORKDIR (destinations).
    """
    lines = _logical_lines(text)
    from_: str | None = None
    steps: list[DockerfileStep] = []
    workdir: str | None = None
    saw_run = False

    for line, logical in lines:
        match = _INSTRUCTION.match(logical)
        name = (match.group(1) if match else "").upper()
        rest = _trim(match.group(2) or "") if match else ""

        if from_ is None:
            if name == "ARG":
                raise DockerfileError(
                    line, "ARG before FROM is not supported. Put ARG after FROM."
                )
            if name != "FROM":
                raise DockerfileError(line, "the first instruction must be FROM.")
            words = _split_raw(rest, line)
            flag = next((w for w in words if w.startswith("--")), None)
            if flag is not None:
                raise DockerfileError(line, f"FROM {flag.split('=')[0]} is not supported.")
            if len(words) == 3 and words[1].upper() == "AS":
                raise DockerfileError(
                    line,
                    "FROM ... AS is not supported: multi-stage builds are not supported, so "
                    "a build has one FROM.",
                )
            if len(words) != 1:
                raise DockerfileError(line, "FROM takes one image.")
            from_ = _image_of(_unquote(words[0], line, "FROM"), line)
            continue

        if name == "FROM":
            raise DockerfileError(
                line,
                "a second FROM is not supported: multi-stage builds are not supported, so a "
                "build has one FROM.",
            )
        if name == "ARG":
            words = _split_raw(rest, line)
            if not words:
                raise DockerfileError(
                    line, "ARG needs a name and a default value, as ARG NAME=value."
                )
            for word in words:
                eq = word.find("=")
                if eq < 0:
                    raise DockerfileError(
                        line,
                        f"ARG {word} needs a default value (ARG {word}=value): this tool "
                        "cannot pass build arguments.",
                    )
                arg_name = word[:eq]
                _check_var_name(arg_name, line, "ARG")
                steps.append(
                    DockerfileStep(
                        kind="arg", name=arg_name, value=_unquote(word[eq + 1 :], line, "ARG"),
                        line=line,
                    )
                )
        elif name == "ENV":
            words = _split_raw(rest, line)
            if not words:
                raise DockerfileError(line, "ENV needs a name and a value.")
            first = words[0]
            if "=" not in first:
                # The old form: ENV name value with spaces.
                after_name = _trim(rest[len(first) :])
                if after_name == "":
                    raise DockerfileError(line, f"ENV {first} needs a value.")
                _check_var_name(first, line, "ENV")
                steps.append(
                    DockerfileStep(
                        kind="env", name=first, value=_unquote(after_name, line, "ENV"),
                        line=line,
                    )
                )
            else:
                for word in words:
                    eq = word.find("=")
                    if eq < 0:
                        raise DockerfileError(line, f"ENV {word} has no value: write name=value.")
                    env_name = word[:eq]
                    _check_var_name(env_name, line, "ENV")
                    steps.append(
                        DockerfileStep(
                            kind="env", name=env_name,
                            value=_unquote(word[eq + 1 :], line, "ENV"), line=line,
                        )
                    )
        elif name == "WORKDIR":
            if rest == "":
                raise DockerfileError(line, "WORKDIR needs a path.")
            given = _unquote(rest, line, "WORKDIR")
            workdir = _resolve(workdir, given)
            steps.append(DockerfileStep(kind="workdir", path=workdir, line=line))
        elif name == "RUN":
            if rest.startswith("--"):
                raise DockerfileError(
                    line,
                    f"RUN flag {re.split(_SPACES, rest, maxsplit=1)[0].split('=')[0]} is not "
                    "supported.",
                )
            list_form = _json_strings(rest, line, "RUN")
            if list_form is None:
                if rest == "":
                    raise DockerfileError(line, "RUN needs a command.")
                if re.search(f"<<-?{_SPACES}*[\"']?[A-Za-z_]", rest):
                    raise DockerfileError(
                        line,
                        "RUN with a heredoc (<<EOF) is not supported. Write the commands on "
                        "one line, joined with && or ;.",
                    )
            saw_run = True
            steps.append(
                DockerfileStep(
                    kind="run", command=list_form if list_form is not None else rest, line=line
                )
            )
        elif name == "COPY":
            if saw_run:
                raise DockerfileError(
                    line,
                    "COPY after RUN is not supported: the files are written before the RUN "
                    "steps run. Move the COPY lines above the first RUN.",
                )
            args = rest
            chmod: str | None = None
            while True:
                flag = re.match(f"^(--[A-Za-z-]+)(?:=([^{_JS_SPACE}]*))?{_SPACES}*", args)
                if flag is None:
                    break
                if flag.group(1) != "--chmod":
                    raise DockerfileError(
                        line, f"COPY {flag.group(1)} is not supported. Only --chmod is."
                    )
                value = flag.group(2)
                if value is None or not re.fullmatch(r"[0-7]{3,4}", value):
                    raise DockerfileError(
                        line, "COPY --chmod takes octal digits, such as --chmod=0755."
                    )
                chmod = value
                args = args[flag.end() :]
            list_form = _json_strings(args, line, "COPY")
            if list_form is not None:
                parts = list_form
                for part in parts:
                    if "$" in part:
                        raise DockerfileError(
                            line, 'variable substitution ("$") is not supported in COPY.'
                        )
            else:
                parts = [_unquote(word, line, "COPY") for word in _split_raw(args, line)]
            if len(parts) > 2:
                raise DockerfileError(
                    line,
                    "COPY takes one source and one destination: several sources are not "
                    "supported. Use one COPY per file.",
                )
            if len(parts) < 2:
                raise DockerfileError(line, "COPY needs a source and a destination.")
            src, dest = parts
            if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://", src):
                raise DockerfileError(
                    line, "COPY of a URL is not supported. Use RUN curl in a RUN step."
                )
            if re.search(r"[*?[]", src):
                raise DockerfileError(
                    line, f'COPY source "{src}" has a wildcard (glob): name one file.'
                )
            if dest.startswith("~"):
                raise DockerfileError(
                    line,
                    "COPY needs an absolute destination (starting with /), not one starting "
                    "with ~.",
                )
            if not dest.startswith("/") and workdir is None:
                raise DockerfileError(
                    line,
                    f'COPY destination "{dest}" is relative, so it needs an absolute '
                    "destination (starting with /) or a WORKDIR before it.",
                )
            resolved = _resolve(workdir, dest)
            is_folder = dest.endswith("/") or dest in (".", "..")
            path = posixpath.join(resolved, posixpath.basename(src)) if is_folder else resolved
            steps.append(
                DockerfileStep(
                    kind="copy", src=src, dest=path, chmod=chmod, line=line
                )
            )
        else:
            why = _HINTS.get(name)
            shown = match.group(1) if match else "(empty)"
            hint = f" {why[0].upper()}{why[1:]}." if why else ""
            raise DockerfileError(
                line,
                f"{shown} is not supported. The Dockerfile subset takes {_SUPPORTED}.{hint}",
            )
    if from_ is None:
        raise DockerfileError(
            1,
            "the Dockerfile has no FROM. Start it with FROM ubuntu-24.04, or another Krova "
            "image id.",
        )
    return ParsedDockerfile(from_=from_, steps=steps)


def dockerfile_to_setup(
    parsed: ParsedDockerfile, *, context_dir: str | None = None
) -> DockerfileSetup:
    """Turn a parsed Dockerfile into what a spec bakes into a template.

    The script starts in the login user's home, runs each RUN in its own subshell (as Docker
    does, so a ``cd`` in one does not carry to the next), exports ARG and ENV values from where
    they appear, and creates WORKDIR (with sudo when the user cannot). The text is part of the
    template hash, so the same Dockerfile gives the same script on every machine and in both
    SDKs. ``context_dir`` is the folder COPY sources are read from; without it any COPY is
    refused.
    """
    files: list[SpecFile] = []
    script = ["set -e", 'cd "$HOME"']
    for step in parsed.steps:
        if step.kind in ("arg", "env"):
            script.append(f"export {step.name}={_shell_quote(step.value or '')}")
        elif step.kind == "workdir":
            path = _shell_quote(step.path or "")
            script.append(
                f'mkdir -p {path} || {{ sudo -n mkdir -p {path} && sudo -n chown '
                f'"$(id -u):$(id -g)" {path}; }}'
            )
            script.append(f"cd {path}")
        elif step.kind == "run":
            if isinstance(step.command, str):
                script.append(f"(\n{step.command}\n)")
            else:
                words = " ".join(_shell_quote(arg) for arg in step.command or [])
                script.append(f"(exec {words})")
        else:
            if context_dir is None:
                raise DockerfileError(
                    step.line,
                    "COPY reads a file on this machine, which this caller cannot do. Send "
                    "the file text in the spec's files instead, or use RUN to write it.",
                )
            source = _confined_path(step.src or "", context_dir, "/dockerfile")
            try:
                info = os.stat(source)
            except OSError:
                raise DockerfileError(
                    step.line,
                    f'COPY source "{step.src}" does not exist in the Dockerfile\'s folder.',
                ) from None
            if not stat.S_ISREG(info.st_mode):
                raise DockerfileError(
                    step.line,
                    f'COPY source "{step.src}" is a folder: a folder is not supported, copy '
                    "one file per COPY.",
                )
            files.append(
                SpecFile(
                    path=step.dest or "",
                    mode=step.chmod or "0644",
                    phase="setup",
                    from_=source,
                )
            )
    return DockerfileSetup(image=parsed.from_, files=files, setup="\n".join(script))


def apply_dockerfile(
    spec: SandboxSpec, text: str, *, context_dir: str | None = None
) -> SandboxSpec:
    """The spec with its image, baked files and setup taken from a Dockerfile.

    A Dockerfile replaces those parts, so a spec that already has a ``setup``, a ``setupEnv``,
    a file with ``phase: setup`` or a ``template`` is refused: say the build once.
    """
    clash: list[str] = []
    if spec.template is not None:
        clash.append("template")
    if spec.setup is not None:
        clash.append("setup")
    if spec.setup_env:
        clash.append("setupEnv")
    if any(file.phase == "setup" for file in spec.files):
        clash.append("files with phase setup")
    if clash:
        raise SpecError(
            [
                SpecIssue(
                    "/dockerfile",
                    f"a Dockerfile describes the build, so the spec must not also have "
                    f"{', '.join(clash)}. Say the build once: remove those from the spec, or "
                    "the Dockerfile.",
                )
            ]
        )
    out = dockerfile_to_setup(parse_dockerfile(text), context_dir=context_dir)
    return replace(spec, image=out.image, files=[*spec.files, *out.files], setup=out.setup)
