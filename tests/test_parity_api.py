"""Every exec and files API feature in ``parity-api.json`` exists on ``client.guest(...)``."""

from __future__ import annotations

import json
from pathlib import Path

from krova import Krova

ROOT = Path(__file__).resolve().parent.parent


def test_every_feature_exists_and_is_documented() -> None:
    features = json.loads((ROOT / "parity-api.json").read_text())["features"]
    readme = (ROOT / "README.md").read_text()
    guest = Krova(api_key="kro_test", space_id="spc_1").guest("cube_1")
    for name, paths in features.items():
        for path in paths:
            target = guest
            for part in path.split("."):
                target = getattr(target, part)
            assert callable(target), f"{name}: guest.{path}"
            assert path.split(".")[-1] in readme, f"{name}: README does not mention {path}"
