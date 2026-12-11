from __future__ import annotations

import tomllib

import set_version


def write(tmp_path, version="0.6.0"):
    path = tmp_path / "pyproject.toml"
    path.write_text(f'[project]\nname = "krova"\nversion = "{version}"\n')
    return path


def test_rewrites_the_version_in_the_file(tmp_path, capsys):
    path = write(tmp_path)
    assert set_version.main([str(path), "0.6.4"]) == 0
    assert tomllib.loads(path.read_text())["project"]["version"] == "0.6.4"
    assert "0.6.4" in capsys.readouterr().out


def test_a_bad_version_exits_non_zero_and_leaves_the_file_alone(tmp_path, capsys):
    path = write(tmp_path)
    before = path.read_text()
    assert set_version.main([str(path), "v1.2"]) == 1
    assert path.read_text() == before
    assert "version" in capsys.readouterr().err


def test_a_file_without_a_project_version_exits_non_zero(tmp_path, capsys):
    path = tmp_path / "pyproject.toml"
    path.write_text('[tool.x]\nversion = "1.0.0"\n')
    assert set_version.main([str(path), "1.0.1"]) == 1
    assert "no version" in capsys.readouterr().err
