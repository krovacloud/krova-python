"""The Dockerfile subset reader: parsing, refusal messages and the setup it builds."""

from __future__ import annotations

import pytest

from krova.sandbox import (
    DockerfileError,
    SpecError,
    apply_dockerfile,
    dockerfile_to_setup,
    parse_dockerfile,
    spec_hash,
    validate_spec,
)


def refuse(text: str, pattern: str) -> None:
    with pytest.raises(DockerfileError, match=pattern):
        parse_dockerfile(text)


def test_reads_the_supported_instructions_in_order():
    parsed = parse_dockerfile(
        "\n".join(
            [
                "# a comment",
                "",
                "FROM ubuntu-24.04-docker",
                "ARG VERSION=1.2",
                "ENV A=1 B='two words'",
                "ENV LEGACY some legacy value",
                "WORKDIR /srv/app",
                "COPY app.conf conf/app.conf",
                "RUN apt-get update && \\",
                "    apt-get install -y git",
                'RUN ["echo", "exec form"]',
            ]
        )
    )
    assert parsed.from_ == "ubuntu-24.04-docker"
    assert [(s.kind, s.line) for s in parsed.steps] == [
        ("arg", 4),
        ("env", 5),
        ("env", 5),
        ("env", 6),
        ("workdir", 7),
        ("copy", 8),
        ("run", 9),
        ("run", 11),
    ]
    assert parsed.steps[3].value == "some legacy value"
    assert parsed.steps[5].dest == "/srv/app/conf/app.conf"
    assert parsed.steps[6].command == "apt-get update &&     apt-get install -y git"
    assert parsed.steps[7].command == ["echo", "exec form"]


def test_instruction_names_are_case_insensitive_and_a_tag_is_an_image_id():
    assert parse_dockerfile("from ubuntu:24.04\nrun true").from_ == "ubuntu-24.04"
    assert parse_dockerfile("FROM debian:13").from_ == "debian-13"


def test_a_copy_destination_ending_in_slash_is_a_folder():
    parsed = parse_dockerfile("FROM ubuntu-24.04\nCOPY app.conf /etc/app/")

    assert parsed.steps[0].dest == "/etc/app/app.conf"


def test_copy_takes_chmod():
    parsed = parse_dockerfile("FROM ubuntu-24.04\nCOPY --chmod=0755 run.sh /usr/bin/run.sh")

    assert parsed.steps[0].chmod == "0755"


def test_a_relative_workdir_resolves_against_the_one_before_it():
    parsed = parse_dockerfile("FROM ubuntu-24.04\nWORKDIR /a\nWORKDIR b\nWORKDIR ../c")

    assert [s.path for s in parsed.steps] == ["/a", "/a/b", "/a/c"]


@pytest.mark.parametrize(
    "name", ["CMD", "ENTRYPOINT", "EXPOSE", "ADD", "USER", "VOLUME", "LABEL", "HEALTHCHECK",
             "SHELL", "ONBUILD", "STOPSIGNAL", "MAINTAINER"]
)
def test_every_instruction_outside_the_subset_is_refused_naming_the_line(name):
    refuse(f"FROM ubuntu-24.04\n{name} something", f"line 2.*{name}.*not supported")


def test_structural_refusals():
    refuse("FROM ubuntu-24.04\nRUN true\nFROM debian-13", "second FROM")
    refuse("FROM ubuntu-24.04 AS build", "multi-stage")
    refuse("FROM --platform=linux/amd64 ubuntu-24.04", "--platform")
    refuse("RUN true", "first instruction must be FROM")
    refuse("ARG X=1\nFROM ubuntu-24.04", "ARG before FROM")
    refuse("", "has no FROM")


@pytest.mark.parametrize(
    "ref", ["scratch/thing", "docker.io/library/ubuntu:24.04", "ubuntu@sha256:abcd"]
)
def test_a_from_that_is_not_an_image_id_or_name_tag_is_refused(ref):
    refuse(f"FROM {ref}", "not a Krova image")


def test_run_flags_and_heredocs_are_refused():
    refuse("FROM ubuntu-24.04\nRUN --mount=type=cache,target=/x true", "RUN flag --mount")
    refuse("FROM ubuntu-24.04\nRUN cat <<EOF\nx\nEOF", "heredoc")


def test_copy_flags_sources_globs_urls_and_chmod():
    refuse("FROM ubuntu-24.04\nCOPY --from=build /a /b", "--from")
    refuse("FROM ubuntu-24.04\nCOPY --chown=1:1 a /b", "--chown")
    refuse("FROM ubuntu-24.04\nCOPY a b /c/", "one source")
    refuse("FROM ubuntu-24.04\nCOPY *.conf /c/", "wildcard")
    refuse("FROM ubuntu-24.04\nCOPY https://example.com/a /a", "URL")
    refuse("FROM ubuntu-24.04\nCOPY --chmod=abc a /b", "octal")


def test_copy_after_run_is_refused():
    refuse("FROM ubuntu-24.04\nRUN true\nCOPY a /b", "COPY after RUN")


def test_a_relative_or_home_copy_destination_is_refused():
    refuse("FROM ubuntu-24.04\nCOPY a b", "absolute")
    refuse("FROM ubuntu-24.04\nCOPY a ~/b", "absolute")


def test_variable_substitution_is_refused_but_an_escaped_dollar_is_kept():
    refuse("FROM ubuntu-24.04\nENV A=$B", "substitution")
    refuse("FROM ubuntu-24.04\nWORKDIR /srv/${APP}", "substitution")
    refuse("FROM ubuntu-24.04\nCOPY a /b/$C", "substitution")
    assert parse_dockerfile("FROM ubuntu-24.04\nENV PRICE=\\$5").steps[0].value == "$5"


@pytest.mark.parametrize("name", ["API_TOKEN", "DB_PASSWORD", "github_token", "MY_SECRET"])
def test_secret_looking_names_are_refused_in_env_and_arg(name):
    refuse(f"FROM ubuntu-24.04\nENV {name}=x", "secret")
    refuse(f"FROM ubuntu-24.04\nARG {name}=x", "secret")


def test_arg_needs_a_default_a_name_must_be_valid_and_a_quote_must_close():
    refuse("FROM ubuntu-24.04\nARG VERSION", "default")
    refuse("FROM ubuntu-24.04\nENV 1BAD=x", "not a valid name")
    refuse("FROM ubuntu-24.04\nENV A='open", "quote is never closed")


def test_parser_directives_are_refused():
    refuse("# syntax=docker/dockerfile:1\nFROM ubuntu-24.04", "directive")
    refuse("# escape=`\nFROM ubuntu-24.04", "directive")


def test_setup_bakes_copy_files_and_refuses_a_folder_missing_file_or_outside_path(tmp_path):
    (tmp_path / "app.conf").write_text("listen 80;\n")
    (tmp_path / "folder").mkdir()
    setup = dockerfile_to_setup(
        parse_dockerfile(
            "FROM ubuntu:24.04\nARG V=3\nWORKDIR /srv/app\n"
            "COPY --chmod=0600 app.conf /etc/app.conf\nRUN echo $V"
        ),
        context_dir=str(tmp_path),
    )
    assert setup.image == "ubuntu-24.04"
    assert [(f.path, f.mode, f.phase) for f in setup.files] == [
        ("/etc/app.conf", "0600", "setup")
    ]
    assert setup.setup == (
        "set -e\ncd \"$HOME\"\nexport V='3'\n"
        "mkdir -p '/srv/app' || { sudo -n mkdir -p '/srv/app' && sudo -n chown "
        "\"$(id -u):$(id -g)\" '/srv/app'; }\ncd '/srv/app'\n(\necho $V\n)"
    )

    for text, pattern in [
        ("FROM ubuntu-24.04\nCOPY folder /f/", "folder"),
        ("FROM ubuntu-24.04\nCOPY nope.txt /f/", "nope.txt"),
        ("FROM ubuntu-24.04\nCOPY ../x /f/x", "outside the folder"),
    ]:
        with pytest.raises(SpecError, match=pattern):
            dockerfile_to_setup(parse_dockerfile(text), context_dir=str(tmp_path))


def test_copy_without_a_context_is_refused():
    with pytest.raises(DockerfileError, match="cannot do"):
        dockerfile_to_setup(parse_dockerfile("FROM ubuntu-24.04\nCOPY a /b"))


def test_apply_puts_the_build_into_the_spec_and_changes_the_hash():
    base = validate_spec({"version": 1, "name": "demo"}).spec
    one = apply_dockerfile(base, "FROM debian:13\nRUN one")
    two = apply_dockerfile(base, "FROM debian:13\nRUN two")
    comment = apply_dockerfile(base, "# a comment\nFROM debian:13\n\nRUN one")

    assert one.image == "debian-13"
    assert spec_hash(one).startswith("h1-")
    assert spec_hash(one) != spec_hash(two)
    assert spec_hash(one) == spec_hash(comment)


@pytest.mark.parametrize(
    "extra",
    [
        {"setup": "true"},
        {"setupEnv": {"A": "1"}},
        {"files": [{"path": "/x", "content": "y", "phase": "setup"}]},
        {"template": "snap_1"},
    ],
)
def test_apply_refuses_a_spec_that_already_describes_the_build(extra):
    spec = validate_spec({"version": 1, "name": "demo", **extra}).spec

    with pytest.raises(Exception, match="Dockerfile"):
        apply_dockerfile(spec, "FROM ubuntu-24.04\nRUN true")
