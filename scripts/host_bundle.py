"""Make a copy of the Claude extension with a host's panel address already filled in.

Usage: python scripts/host_bundle.py wisp-mcp-X.Y.Z.mcpb https://panel.example.com [--name "Example Host"]
"""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path


def prefill(source: Path, target: Path, panel: str, name: str = "") -> None:
    panel = panel.strip().rstrip("/")
    if not re.fullmatch(r"https://[A-Za-z0-9.-]+(:\d{1,5})?", panel):
        raise ValueError("The address must look like https://panel.example.com, with nothing after it")
    with zipfile.ZipFile(source) as original:
        manifest = json.loads(original.read("manifest.json"))
        manifest["user_config"]["panel_url"]["default"] = panel
        if name.strip():
            manifest["display_name"] = f"{name.strip()} (Wisp MCP)"
        # "x" refuses to replace a file that already exists.
        with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED) as copy:
            for entry in original.infolist():
                content = original.read(entry)
                if entry.filename == "manifest.json":
                    content = json.dumps(manifest, indent=2, ensure_ascii=False).encode()
                copy.writestr(entry, content)


def main() -> None:
    parser = argparse.ArgumentParser(description="Fill in the panel address of the Claude extension.")
    parser.add_argument("bundle", type=Path, help="the .mcpb file downloaded from Releases")
    parser.add_argument("panel", help="address of your panel, for example https://panel.example.com")
    parser.add_argument("--name", default="", help="your name, shown to your customers in Claude")
    options = parser.parse_args()
    target = options.bundle.with_name(f"{options.bundle.stem}-host.mcpb")
    try:
        prefill(options.bundle, target, options.panel, options.name)
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as error:
        raise SystemExit(f"Not created: {error}") from error
    print(f"Created {target}")


if __name__ == "__main__":
    main()
