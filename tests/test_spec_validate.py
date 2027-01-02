"""Spec validation: the v1 schema, the rules around it and the safe YAML reader. Ported from the
Node SDK's ``spec-validate.test.ts`` so the two readers keep the same behavior."""

from __future__ import annotations

import json

import pytest

from krova.sandbox import (
    SpecError,
    parse_spec_text,
    spec_schema,
    validate_spec,
)

BASE = {"version": 1, "name": "demo"}


def issues_of(spec, **options):
    try:
        validate_spec(spec, **options)
    except SpecError as error:
        return error.issues
    return []


def refuses(spec, path, pattern, **options):
    import re

    issues = issues_of(spec, **options)
    hits = [i for i in issues if i.path == path]
    assert hits, f"no issue at {path}; got {issues}"
    assert re.search(pattern, hits[0].message, re.S), f"{path}: {hits[0].message}"


def test_accepts_the_smallest_spec_and_fills_defaults():
    result = validate_spec({"version": 1}, default_name="my-app")
    spec = result.spec

    assert result.warnings == []
    assert spec.name == "my-app"
    assert spec.image == "ubuntu-24.04"
    assert (spec.resources.vcpu, spec.resources.ram_gb, spec.resources.disk_gb) == (2, 4, 20)
    assert spec.ttl_minutes == 1440
    assert spec.workdir == "~/work"
    assert spec.timeouts == {
        "setup": 600.0,
        "create": 300.0,
        "start": 300.0,
        "ready": 120.0,
        "test": 1800.0,
    }


FULL = {
    "version": 1,
    "$schema": "https://krova.cloud/schemas/krova-spec/v1.json",
    "name": "full",
    "image": "ubuntu-24.04",
    "resources": {"vcpu": 4, "ramGb": 8, "diskGb": 40},
    "region": "us-east",
    "ttl": "2h",
    "idle": {"after": "30m", "action": "stop"},
    "labels": {"team": "ml"},
    "workdir": "~/app",
    "env": {"NODE_ENV": "test"},
    "setupEnv": {"DEBIAN_FRONTEND": "noninteractive"},
    "secrets": {
        "API_TOKEN": {
            "from": "MY_TOKEN",
            "required": False,
            "description": "d",
            "documentationUrl": "https://x.test",
        }
    },
    "files": [
        {"path": "~/a.txt", "content": "hi", "mode": "0600", "phase": "create"},
        {"path": "/etc/b", "from": "b.txt", "phase": "setup"},
    ],
    "setup": ["apt-get", "update"],
    "create": {"one": "echo 1", "two": ["echo", "2"]},
    "start": "echo start",
    "ready": {"port": 8080},
    "test": "npm test",
    "timeouts": {"setup": "20m", "ready": "30s"},
    "services": {"compose": ["compose.yaml"], "run": ["db"]},
    "ports": [3000, {"port": 5432, "label": "db", "protocol": "tcp", "visibility": "private"}],
    "sync": {"from": ".", "to": "~/work", "exclude": ["node_modules"]},
    "x-acme-owner": {"team": "infra"},
}


def test_accepts_a_full_spec_of_every_documented_key():
    spec = validate_spec(FULL).spec

    assert spec.name == "full"
    assert spec.ttl_minutes == 120
    assert (spec.idle.after_minutes, spec.idle.action) == (30, "stop")
    assert spec.timeouts["ready"] == 30.0
    assert [(s.name, s.from_, s.required) for s in spec.secrets] == [
        ("API_TOKEN", "MY_TOKEN", False)
    ]
    assert spec.extensions == {"x-acme-owner": {"team": "infra"}}
    assert [p.port for p in spec.ports] == [3000, 5432]


def test_accepts_the_list_form_of_secrets_and_null_for_no_ttl():
    spec = validate_spec({**BASE, "secrets": ["A_B", "C"], "ttl": None}).spec

    assert [(s.name, s.from_, s.required) for s in spec.secrets] == [
        ("A_B", "A_B", True),
        ("C", "C", True),
    ]
    assert spec.ttl_minutes is None


@pytest.mark.parametrize(
    "ready",
    [
        "curl -fs localhost:80",
        ["true"],
        {"a": "true", "b": ["true"]},
        {"port": 80},
        {"url": "http://localhost/", "status": 200},
        {"run": "true"},
    ],
)
def test_accepts_each_form_of_ready(ready):
    assert issues_of({**BASE, "ready": ready}) == []


def test_does_not_change_its_input():
    spec = {**BASE, "env": {"A": "1"}, "x-a-b": {"c": 1}}
    before = json.dumps(spec)

    validate_spec(spec)

    assert json.dumps(spec) == before


PLACES = [
    ("top level", {**BASE, "imag": "x"}, "/imag"),
    ("resources", {**BASE, "resources": {"cpu": 2}}, "/resources/cpu"),
    ("idle", {**BASE, "idle": {"after": "10m", "when": 1}}, "/idle/when"),
    ("timeouts", {**BASE, "timeouts": {"boot": "1m"}}, "/timeouts/boot"),
    ("services", {**BASE, "services": {"compose": "c.yaml", "up": []}}, "/services/up"),
    ("sync", {**BASE, "sync": {"from": ".", "to": "x", "delete": True}}, "/sync/delete"),
    (
        "files entry",
        {**BASE, "files": [{"path": "a", "content": "b", "owner": "r"}]},
        "/files/0/owner",
    ),
    ("ports entry", {**BASE, "ports": [{"port": 80, "name": "web"}]}, "/ports/0/name"),
    ("secret entry", {**BASE, "secrets": {"A": {"env": "B"}}}, "/secrets/A/env"),
    ("ready object", {**BASE, "ready": {"port": 80, "status": 200}}, "/ready"),
]


@pytest.mark.parametrize(("where", "spec", "path"), PLACES, ids=[p[0] for p in PLACES])
def test_refuses_an_unknown_key(where, spec, path):
    assert path in [i.path for i in issues_of(spec)]


def test_an_unknown_key_message_names_the_key_and_points_to_x_and_a_newer_tool():
    refuses({**BASE, "imag": "x"}, "/imag", r'unknown key "imag".*x-.*newer')


def test_allows_x_keys_where_a_structural_map_is_and_keeps_the_top_level_ones():
    spec = {
        **BASE,
        "x-a-top": 1,
        "resources": {"x-a-r": 1},
        "idle": {"after": "10m", "x-a-i": 1},
        "timeouts": {"x-a-t": 1},
        "services": {"compose": "c", "x-a-s": 1},
        "sync": {"from": ".", "to": "x", "x-a-y": 1},
        "files": [{"path": "a", "content": "b", "x-a-f": 1}],
        "ports": [{"port": 80, "x-a-p": 1}],
        "secrets": {"A": {"x-a-k": 1}},
    }

    assert issues_of(spec) == []
    assert validate_spec(spec).spec.extensions == {"x-a-top": 1}


def test_refuses_a_key_that_only_looks_like_an_extension():
    refuses({**BASE, "x": 1}, "/x", "unknown key")
    refuses({**BASE, "xfoo": 1}, "/xfoo", "unknown key")


def test_lenient_mode_turns_unknown_keys_into_warnings_and_drops_them():
    result = validate_spec({**BASE, "imag": "x", "resources": {"cpu": 1}}, lenient=True)

    assert len(result.warnings) == 2
    assert any(w.path == "/imag" and "unknown key" in w.message for w in result.warnings)
    assert not hasattr(result.spec, "imag")


def test_lenient_mode_still_refuses_everything_else():
    assert "/ttl" in [i.path for i in issues_of({**BASE, "imag": "x", "ttl": 5}, lenient=True)]


@pytest.mark.parametrize("key", ["user", "network", "source", "volumes", "gpu", "dockerfile"])
@pytest.mark.parametrize("lenient", [False, True])
def test_refuses_reserved_keys_even_in_lenient_mode(key, lenient):
    refuses({**BASE, key: "x"}, f"/{key}", "reserved, not supported yet", lenient=lenient)


def test_requires_version_and_refuses_one_that_is_not_1():
    refuses({"name": "a"}, "/version", "required")
    refuses({"version": 2}, "/version", "needs a newer Krova tool")
    refuses({"version": "1"}, "/version", "version must be the number 1")
    refuses({"version": 0}, "/version", "version must be the number 1")
    refuses({"version": True}, "/version", "version must be the number 1")


@pytest.mark.parametrize("spec", [[], "x", None])
def test_refuses_a_document_that_is_not_a_map(spec):
    refuses(spec, "", "must be a map")


def test_version_1_point_0_is_the_number_1_as_in_json():
    assert issues_of({"version": 1.0, "name": "a"}) == []


def test_refuses_a_bare_number_as_a_duration():
    refuses({**BASE, "ttl": 3600}, "/ttl", r"duration string such as 30m, 24h or 7d.*bare number")
    refuses({**BASE, "timeouts": {"ready": 30}}, "/timeouts/ready", "bare number")
    refuses({**BASE, "idle": {"after": 600}}, "/idle/after", "bare number")


@pytest.mark.parametrize("bad", ["1w", "10", "m", "1.5h", "0m", "-5m", " 5m", "5M", "5m\n"])
def test_refuses_bad_duration_strings(bad):
    refuses({**BASE, "ttl": bad}, "/ttl", "duration")


def test_checks_the_ttl_range_5m_to_30d():
    for good in ("5m", "30d", "720h"):
        assert issues_of({**BASE, "ttl": good}) == []
    for bad in ("4m", "31d", "30s"):
        refuses({**BASE, "ttl": bad}, "/ttl", "5m to 30d")


def test_checks_the_idle_range_10m_to_7d():
    assert issues_of({**BASE, "idle": {"after": "10m"}}) == []
    assert issues_of({**BASE, "idle": {"after": "7d"}}) == []
    refuses({**BASE, "idle": {"after": "9m"}}, "/idle/after", "10m to 7d")
    refuses({**BASE, "idle": {"after": "8d"}}, "/idle/after", "10m to 7d")
    refuses({**BASE, "idle": {"after": "10m", "action": "pause"}}, "/idle/action", "must be one of")


def test_checks_resources():
    refuses({**BASE, "resources": {"vcpu": 0}}, "/resources/vcpu", "at least 1")
    refuses({**BASE, "resources": {"vcpu": 33}}, "/resources/vcpu", "at most 32")
    refuses({**BASE, "resources": {"vcpu": 1.5}}, "/resources/vcpu", "whole number")
    refuses({**BASE, "resources": {"ramGb": "4"}}, "/resources/ramGb", "whole number")
    refuses({**BASE, "resources": {"diskGb": 7}}, "/resources/diskGb", "multiple of 5")
    refuses({**BASE, "resources": {"diskGb": 0}}, "/resources/diskGb", "at least 5")
    refuses({**BASE, "resources": {"diskGb": 505}}, "/resources/diskGb", "at most 500")
    assert issues_of({**BASE, "resources": {"diskGb": 500}}) == []
    refuses({**BASE, "resources": {"vcpu": True}}, "/resources/vcpu", "whole number")


def test_a_whole_number_float_is_the_integer_as_in_json():
    spec = validate_spec({**BASE, "resources": {"diskGb": 40.0}}).spec
    assert spec.resources.disk_gb == 40 and isinstance(spec.resources.disk_gb, int)


def test_refuses_image_and_template_together():
    refuses({**BASE, "image": "a", "template": "b"}, "/template", "image or template, not both")


def test_checks_names_with_the_label_rule():
    for bad in ["", "-a", "a-", "a b", "a/b", "é", "x" * 64, ".a", "a\n", "demo\n"]:
        refuses({"version": 1, "name": bad}, "/name", "name")
    for good in ["a", "a.b_c-d", "x" * 63, "9"]:
        assert issues_of({"version": 1, "name": good}) == [], good
    refuses({"version": 1, "name": 5}, "/name", "must be a string")


def test_a_default_name_that_is_not_a_valid_name_is_refused():
    refuses({"version": 1}, "/name", "name is required", default_name="my folder")
    refuses({"version": 1}, "/name", "name is required")


def test_checks_labels_and_keeps_the_key_sandbox_for_krova():
    refuses({**BASE, "labels": {"Team": "x"}}, "/labels/Team", "label key")
    refuses({**BASE, "labels": {"team": "a b"}}, "/labels/team", "Label values")
    refuses({**BASE, "labels": {"team": 1}}, "/labels/team", "must be a string")
    refuses({**BASE, "labels": {"sandbox": "x"}}, "/labels/sandbox", "reserved")
    refuses({**BASE, "labels": {"krova.x": "x"}}, "/labels/krova.x", "reserved")


def test_checks_env_names_sizes_and_the_krova_prefix():
    refuses({**BASE, "env": {"1A": "x"}}, "/env/1A", "name")
    refuses({**BASE, "env": {"A-B": "x"}}, "/env/A-B", "name")
    refuses({**BASE, "env": {"KROVA_X": "x"}}, "/env/KROVA_X", "name")
    refuses({**BASE, "env": {"A": 1}}, "/env/A", "must be a string")
    refuses({**BASE, "env": {"A": True}}, "/env/A", "must be a string")
    refuses({**BASE, "env": {"A": "x" * 4097}}, "/env/A", "at most 4096")
    refuses({**BASE, "env": {f"V{i}": "x" for i in range(65)}}, "/env", "at most 64")
    refuses({**BASE, "env": {f"V{i}": "x" * 4000 for i in range(9)}}, "/env", "32 KB in total")
    refuses({**BASE, "env": {"A": "a\0b"}}, "/env/A", "NUL")


def test_the_byte_limit_counts_bytes_not_characters():
    refuses({**BASE, "env": {"A": "é" * 2100}}, "/env/A", "at most 4096 bytes")


def test_refuses_a_secret_that_is_also_an_env_name():
    refuses({**BASE, "env": {"TOKEN": "x"}, "secrets": ["TOKEN"]}, "/secrets/TOKEN", "also in env")
    refuses(
        {**BASE, "env": {"TOKEN": "x"}, "secrets": {"TOKEN": {}}}, "/secrets/TOKEN", "also in env"
    )


def test_checks_secret_names_and_duplicates():
    refuses({**BASE, "secrets": ["a-b"]}, "/secrets/0", "not a valid secret name")
    refuses({**BASE, "secrets": ["A", "A"]}, "/secrets", "duplicate")
    refuses({**BASE, "secrets": ["KROVA_KEY"]}, "/secrets/0", "not a valid secret name")


def test_checks_files():
    refuses({**BASE, "files": [{"path": "a"}]}, "/files/0", "content or from")
    refuses(
        {**BASE, "files": [{"path": "a", "content": "x", "from": "y"}]},
        "/files/0",
        "content or from",
    )
    refuses({**BASE, "files": [{"content": "x"}]}, "/files/0", "required")
    refuses(
        {**BASE, "files": [{"path": "a", "content": "x", "mode": 644}]},
        "/files/0/mode",
        'string such as "0644"',
    )
    refuses(
        {**BASE, "files": [{"path": "a", "content": "x", "mode": "0999"}]}, "/files/0/mode", "octal"
    )
    refuses(
        {**BASE, "files": [{"path": "a", "content": "x", "phase": "start"}]},
        "/files/0/phase",
        "must be one of",
    )


def test_checks_commands():
    refuses({**BASE, "setup": 5}, "/setup", "command")
    refuses({**BASE, "create": []}, "/create", "command")
    refuses({**BASE, "start": {}}, "/start", "command")
    refuses({**BASE, "start": [1]}, "/start", "command")
    refuses({**BASE, "ready": {"port": 0}}, "/ready", "must be a command")


def test_accepts_only_private_ports_until_previews_ship():
    refuses(
        {**BASE, "ports": [{"port": 80, "visibility": "public"}]},
        "/ports/0/visibility",
        "must be one of: private",
    )
    refuses({**BASE, "ports": [0]}, "/ports/0", "at least 1")
    refuses(
        {**BASE, "ports": [{"port": 80, "protocol": "udp"}]},
        "/ports/0/protocol",
        "must be one of: http, tcp",
    )


def test_refuses_a_bad_timeout_value():
    refuses({**BASE, "timeouts": {"create": "0s"}}, "/timeouts/create", "duration")


def test_reports_every_problem_not_only_the_first():
    assert len(issues_of({**BASE, "ttl": 5, "imag": "x", "resources": {"vcpu": 0}})) >= 3


def test_no_message_repeats_a_value_from_the_spec():
    secretish = "hunter2-VALUE"
    spec = {
        **BASE,
        "env": {"A": 5},
        "ttl": secretish,
        "name": "a b",
        "labels": {"k": secretish + " x"},
    }

    assert secretish not in json.dumps([i.message for i in issues_of(spec)])


def test_a_baked_input_that_is_not_data_is_refused():
    with pytest.raises(SpecError):
        validate_spec({**BASE, "env": {"A": object()}})
    with pytest.raises(SpecError):
        validate_spec({**BASE, "env": {1: "x"}})


def test_the_schema_is_the_shipped_file():
    schema = spec_schema()
    assert schema["$id"] == "https://krova.cloud/schemas/krova-spec/v1.json"
    assert schema["properties"]["gpu"] is False


# parse_spec_text: safe YAML 1.2 ----------------------------------------------------------------


def test_reads_yaml_and_json():
    assert parse_spec_text("version: 1\nname: a\n") == {"version": 1, "name": "a"}
    assert parse_spec_text('{"version":1,"name":"a"}') == {"version": 1, "name": "a"}


def test_reads_yes_no_and_on_as_strings():
    assert parse_spec_text("version: 1\nenv:\n  A: yes\n  B: no\n  C: on\n  D: off\n  E: y\n") == {
        "version": 1,
        "env": {"A": "yes", "B": "no", "C": "on", "D": "off", "E": "y"},
    }


def test_reads_true_false_and_null_and_numbers_by_the_1_2_core_schema():
    parsed = parse_spec_text(
        "a: true\nb: False\nc: null\nd: ~\ne: 0o14\nf: 0x1F\ng: 012\nh: 1e3\n"
        "i: 1_000\nj: 2001-01-01\n"
    )

    assert parsed == {
        "a": True,
        "b": False,
        "c": None,
        "d": None,
        "e": 12,
        "f": 31,
        "g": 12,
        "h": 1000.0,
        "i": "1_000",
        "j": "2001-01-01",
    }


def test_keeps_0644_a_number_so_the_mode_check_can_refuse_it():
    parsed = parse_spec_text("version: 1\nfiles:\n  - {path: a, content: b, mode: 0644}\n")
    assert parsed["files"][0]["mode"] == 644 and not isinstance(parsed["files"][0]["mode"], str)


def test_a_merge_key_is_a_plain_key_that_the_schema_then_refuses():
    parsed = parse_spec_text("base: &b {x: 1}\nversion: 1\nname: a\n<<: *b\n")
    assert "<<" in parsed
    refuses(parsed, "/<<", "unknown key")


def test_keys_are_the_text_as_written():
    assert parse_spec_text("1: a\ntrue: b\n") == {"1": "a", "true": "b"}


def test_refuses_duplicate_keys_with_a_line_number():
    with pytest.raises(SpecError, match="line 3"):
        parse_spec_text("version: 1\nname: a\nname: b\n")


def test_refuses_a_syntax_error_with_a_line_number():
    with pytest.raises(SpecError, match="line"):
        parse_spec_text("version: 1\nenv: [\n")


def test_refuses_more_than_one_document():
    with pytest.raises(SpecError):
        parse_spec_text("version: 1\n---\nversion: 1\n")


@pytest.mark.parametrize(
    "text",
    [
        "a: !!python/object/apply:os.system ['echo hi']\n",
        "a: !!python/name:os.system\n",
        "a: !!binary aGk=\n",
        "a: !!set {x}\n",
        "a: !!timestamp 2001-01-01\n",
        "a: !custom x\n",
    ],
)
def test_refuses_every_tag_that_is_not_a_plain_value(text):
    with pytest.raises(SpecError):
        parse_spec_text(text)


def test_refuses_an_alias_bomb():
    lines = ["a: &a [x, x, x, x, x, x, x, x, x, x]"]
    previous = "a"
    for i in range(12):
        name = chr(98 + i)
        lines.append(f"{name}: &{name} [{', '.join([f'*{previous}'] * 10)}]")
        previous = name

    with pytest.raises(SpecError, match="aliases"):
        parse_spec_text("version: 1\n" + "\n".join(lines) + "\n")


def test_refuses_a_cycle_through_an_alias():
    cyclic = parse_spec_text("version: 1\nname: a\nx-loop: &l [*l]\n")
    with pytest.raises(SpecError):
        validate_spec(cyclic)


def test_refuses_empty_input_and_a_comment_only_file():
    with pytest.raises(SpecError):
        parse_spec_text("")
    with pytest.raises(SpecError):
        parse_spec_text("# only a comment\n")


def test_refuses_text_over_1_mb():
    with pytest.raises(SpecError, match="too large"):
        parse_spec_text("version: 1\n# " + "x" * 1_100_000 + "\n")


def test_a_leading_byte_order_mark_is_not_content():
    assert parse_spec_text(chr(0xFEFF) + "version: 1\n") == {"version": 1}
