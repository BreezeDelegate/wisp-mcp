from __future__ import annotations

import importlib.util
import json
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("host_bundle", ROOT / "scripts" / "host_bundle.py")
assert SPEC and SPEC.loader
host_bundle = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(host_bundle)


@pytest.fixture
def bundle(tmp_path: Path) -> Path:
    path = tmp_path / "wisp-mcp.mcpb"
    with zipfile.ZipFile(path, "w") as archive:
        for name in ("manifest.json", "LICENSE", "NOTICE"):
            archive.write(ROOT / name, name)
    return path


def test_only_the_address_and_the_name_change(bundle: Path, tmp_path: Path) -> None:
    target = tmp_path / "host.mcpb"
    host_bundle.prefill(bundle, target, "https://panel.example.com/", "Hébergeur")
    expected = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    expected["user_config"]["panel_url"]["default"] = "https://panel.example.com"
    expected["display_name"] = "Hébergeur (Wisp MCP)"
    with zipfile.ZipFile(target) as archive:
        assert archive.namelist() == ["manifest.json", "LICENSE", "NOTICE"]
        assert json.loads(archive.read("manifest.json")) == expected
        assert archive.read("NOTICE") == (ROOT / "NOTICE").read_bytes()


@pytest.mark.parametrize(
    "address", ["http://panel.example.com", "panel.example.com", "https://panel.example.com/server/1", ""]
)
def test_a_wrong_address_creates_nothing(bundle: Path, tmp_path: Path, address: str) -> None:
    target = tmp_path / "host.mcpb"
    with pytest.raises(ValueError):
        host_bundle.prefill(bundle, target, address)
    assert not target.exists()


def test_an_existing_file_is_kept(bundle: Path, tmp_path: Path) -> None:
    target = tmp_path / "host.mcpb"
    target.write_text("mine", encoding="utf-8")
    with pytest.raises(FileExistsError):
        host_bundle.prefill(bundle, target, "https://panel.example.com")
    assert target.read_text(encoding="utf-8") == "mine"
