"""The parity guard for the features that go over the Cube's own SSH.

``parity.json`` is keyed by REST operation, so exec, files, sync, one-shot jobs and the Docker host,
which have no REST operation (decision B1), cannot be listed there. ``parity-ssh.json`` lists them
with the Python symbol and keyword arguments that carry each one, and this test fails when a
symbol or argument is renamed or removed, when a feature is dropped, or when the README stops
documenting one. The feature names are the ones in krova-node's ``packages/cli/parity-ssh.json``.
"""

from __future__ import annotations

import importlib
import inspect
import json
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parent.parent

# The features krova-node lists. Dropping one here is a decision, so it is spelled out.
EXPECTED_FEATURES = {
    "exec",
    "files.read",
    "files.write",
    "files.list",
    "files.remove",
    "files.sync",
    "run.job",
    "docker.host",
    # The sandbox spec, up, down and status: the twins of @krovacloud/sdk/sandbox, which
    # krova-node's own parity-ssh.json does not list yet.
    "sandbox.spec",
    "sandbox.up",
    "sandbox.down",
    "sandbox.status",
}


def resolve(symbol: str) -> Any:
    module_name, _, qualified = symbol.partition(":")
    target: Any = importlib.import_module(module_name)
    for part in qualified.split("."):
        target = getattr(target, part)
    return target


def check_parity_ssh(manifest: dict, readme: str) -> list[str]:
    """Every way ``parity-ssh.json``, the code and the README disagree."""
    problems: list[str] = []
    features = manifest.get("features", {})
    for name in sorted(EXPECTED_FEATURES - features.keys()):
        problems.append(f"{name}: a krova-node SSH feature with no entry in parity-ssh.json")
    for name in sorted(features.keys() - EXPECTED_FEATURES):
        problems.append(f"{name}: in parity-ssh.json but not a known SSH feature")
    for name, entry in sorted(features.items()):
        if not entry.get("node"):
            problems.append(f"{name}: names no Node SDK function")
        if not entry.get("python"):
            problems.append(f"{name}: names no Python symbol")
        for item in entry.get("python", []):
            try:
                target = resolve(item["symbol"])
            except (AttributeError, ImportError):
                problems.append(f"{name}: no symbol {item['symbol']!r}")
                continue
            parameters = inspect.signature(target).parameters
            for param in item.get("params", []):
                if param not in parameters:
                    problems.append(f"{name}: {item['symbol']} has no parameter {param!r}")
        if entry.get("readme") and entry["readme"] not in readme:
            problems.append(f"{name}: the README does not mention {entry['readme']!r}")
    return problems


@pytest.fixture(scope="module")
def manifest() -> dict:
    return json.loads((ROOT / "parity-ssh.json").read_text())


@pytest.fixture(scope="module")
def readme() -> str:
    return (ROOT / "README.md").read_text()


def test_every_ssh_feature_has_a_python_symbol_with_its_arguments_and_a_readme_entry(
    manifest, readme
):
    assert check_parity_ssh(manifest, readme) == []


def test_the_manifest_says_why_there_is_no_rest_operation(manifest):
    assert "decision B1" in manifest["rest"]


# The checker itself: a guard that cannot fail guards nothing. -----------------------------------

GOOD = {
    "features": {
        name: {
            "node": ["ssh:x"],
            "python": [{"symbol": "krova.shell:CubeFiles.read", "params": ["path"]}],
            "readme": "files.read",
        }
        for name in EXPECTED_FEATURES
    }
}


def test_the_checker_passes_a_matching_manifest():
    assert check_parity_ssh(GOOD, "uses files.read here") == []


def test_the_checker_reports_a_dropped_feature():
    features = {k: v for k, v in GOOD["features"].items() if k != "files.sync"}

    assert check_parity_ssh({"features": features}, "files.read") == [
        "files.sync: a krova-node SSH feature with no entry in parity-ssh.json"
    ]


def test_the_checker_reports_a_missing_symbol_and_a_renamed_argument():
    broken = json.loads(json.dumps(GOOD))
    broken["features"]["exec"]["python"] = [
        {"symbol": "krova.shell:CubeShell.nope", "params": []},
        {"symbol": "krova.shell:CubeFiles.read", "params": ["path", "max_byte"]},
    ]

    assert check_parity_ssh(broken, "files.read") == [
        "exec: no symbol 'krova.shell:CubeShell.nope'",
        "exec: krova.shell:CubeFiles.read has no parameter 'max_byte'",
    ]


def test_the_checker_reports_a_feature_the_readme_does_not_mention():
    assert len(check_parity_ssh(GOOD, "nothing about it")) == len(EXPECTED_FEATURES)
