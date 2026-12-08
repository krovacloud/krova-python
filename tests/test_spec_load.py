"""Reading a spec file: ``extends``, relative paths, the folder name as a default, and the files it
refuses. Ported from the Node SDK's ``spec-load.test.ts``."""

from __future__ import annotations

import pytest

from krova.sandbox import SpecError, load_spec_file, read_baked_file, resolve_secrets, spec_hash


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_the_folder_name_is_the_default_name(tmp_path):
    spec_file = write(tmp_path / "my app!" / "krova.yaml", "version: 1\n")

    assert load_spec_file(spec_file).spec.name == "my-app"


def test_a_folder_name_that_cannot_be_a_name_is_refused_with_a_clear_message(tmp_path):
    spec_file = write(tmp_path / "___" / "krova.yaml", "version: 1\n")

    with pytest.raises(SpecError, match="name is required"):
        load_spec_file(spec_file)


def test_a_json_file_loads_like_a_yaml_one(tmp_path):
    spec_file = write(
        tmp_path / "x" / "krova.json", '{"version": 1, "name": "j", "env": {"A": "1"}}'
    )

    assert load_spec_file(spec_file).spec.env == {"A": "1"}


def test_extends_merges_maps_per_key_and_replaces_lists_and_commands(tmp_path):
    write(
        tmp_path / "base.yaml",
        "version: 1\nname: base\nenv: {A: '1', B: '2'}\nlabels: {team: ml}\n"
        "setup: [echo, base]\ncreate: {a: echo a, b: echo b}\nports: [1, 2]\n",
    )
    child = write(
        tmp_path / "child.yaml",
        "extends: base.yaml\nname: child\nenv: {B: '3', C: '4'}\ncreate: {c: echo c}\nports: [3]\n",
    )

    spec = load_spec_file(child).spec

    assert spec.name == "child"
    assert spec.env == {"A": "1", "B": "3", "C": "4"}
    assert spec.labels == {"team": "ml"}
    assert spec.setup == ["echo", "base"]
    assert spec.create == {"c": "echo c"}
    assert [p.port for p in spec.ports] == [3]


def test_extends_is_followed_three_levels_and_no_further(tmp_path):
    write(tmp_path / "d.yaml", "version: 1\nname: d\n")
    write(tmp_path / "c.yaml", "extends: d.yaml\n")
    write(tmp_path / "b.yaml", "extends: c.yaml\n")
    a = write(tmp_path / "a.yaml", "extends: b.yaml\n")
    write(tmp_path / "e.yaml", "extends: a.yaml\n")

    assert load_spec_file(a).spec.name == "d"
    with pytest.raises(SpecError, match="more than 3 levels"):
        load_spec_file(tmp_path / "e.yaml")


def test_extends_refuses_a_cycle_and_a_url(tmp_path):
    write(tmp_path / "a.yaml", "extends: b.yaml\nversion: 1\nname: a\n")
    write(tmp_path / "b.yaml", "extends: a.yaml\n")
    with pytest.raises(SpecError, match="cycle"):
        load_spec_file(tmp_path / "a.yaml")
    url = write(
        tmp_path / "u.yaml", "extends: https://example.com/base.yaml\nversion: 1\nname: u\n"
    )
    with pytest.raises(SpecError, match="local path, not a URL"):
        load_spec_file(url)


def test_paths_in_a_file_are_relative_to_that_file(tmp_path):
    write(
        tmp_path / "base" / "b.yaml",
        "version: 1\nname: x\nfiles: [{path: /a, from: data/a.txt, phase: setup}]\n",
    )
    write(tmp_path / "base" / "data" / "a.txt", "hello\n")
    child = write(
        tmp_path / "app" / "krova.yaml",
        "extends: ../base/b.yaml\nsecrets: {T: {from: 'file:tok'}}\n",
    )
    write(tmp_path / "app" / "tok", "s3cret\n")

    loaded = load_spec_file(child).spec

    assert loaded.files[0].from_ == str(tmp_path / "base" / "data" / "a.txt")
    assert read_baked_file(loaded.files[0]) == b"hello\n"
    assert loaded.secrets[0].from_ == f"file:{tmp_path / 'app' / 'tok'}"
    got = resolve_secrets(loaded.secrets, spec_dir=tmp_path / "app")
    assert got.values["T"].reveal() == "s3cret"


def test_a_baked_file_from_disk_hashes_like_the_same_text_as_content(tmp_path):
    from_file = write(
        tmp_path / "a" / "krova.yaml",
        "version: 1\nname: a\nfiles: [{path: /a, from: a.txt, phase: setup}]\n",
    )
    write(tmp_path / "a" / "a.txt", "hello\n")
    inline = write(
        tmp_path / "b" / "krova.yaml",
        'version: 1\nname: a\nfiles: [{path: /a, content: "hello\\n", phase: setup}]\n',
    )

    assert spec_hash(load_spec_file(from_file).spec, read_baked_file) == spec_hash(
        load_spec_file(inline).spec
    )


def test_a_missing_or_huge_file_is_refused_without_a_traceback_of_its_content(tmp_path):
    with pytest.raises(SpecError, match="Cannot read the spec file"):
        load_spec_file(tmp_path / "nope.yaml")
    big = write(tmp_path / "big.yaml", "version: 1\n# " + "x" * 1_100_000 + "\n")
    with pytest.raises(SpecError, match="too large"):
        load_spec_file(big)
    binary = tmp_path / "bin.yaml"
    binary.write_bytes(b"version: 1\nname: \xff\xfe\n")
    with pytest.raises(SpecError, match="UTF-8"):
        load_spec_file(binary)


def test_a_baked_file_over_1_mb_or_missing_is_refused(tmp_path):
    from krova.sandbox import SpecFile

    big = tmp_path / "big.bin"
    big.write_bytes(b"x" * (1024 * 1024 + 1))
    with pytest.raises(SpecError, match="1 MB"):
        read_baked_file(SpecFile(path="/a", mode="0644", phase="setup", from_=str(big)))
    with pytest.raises(SpecError, match="Cannot read"):
        read_baked_file(
            SpecFile(path="/a", mode="0644", phase="setup", from_=str(tmp_path / "gone"))
        )


def test_lenient_loading_warns_about_unknown_keys(tmp_path):
    spec_file = write(tmp_path / "x" / "krova.yaml", "version: 1\nname: a\nimag: x\n")

    with pytest.raises(SpecError, match="unknown key"):
        load_spec_file(spec_file)
    assert [w.path for w in load_spec_file(spec_file, lenient=True).warnings] == ["/imag"]
