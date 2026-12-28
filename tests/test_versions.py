from __future__ import annotations

import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_every_file_announces_the_same_version() -> None:
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    registry = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
    package = registry["packages"][0]
    assert manifest["version"] == version
    assert registry["version"] == version
    assert package["version"] == version
    assert package["identifier"].endswith(f"/v{version}/wisp-mcp-{version}.mcpb")
