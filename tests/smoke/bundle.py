"""Unpack a .mcpb, start it the way the Claude app does, and use it against a fake panel.

Usage: python tests/smoke/bundle.py dist/wisp-mcp-X.Y.Z.mcpb   (needs uv and openssl)
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
import threading
import zipfile
from pathlib import Path
from typing import Any

import certifi
from fake_panel import TOKEN, start
from mcp.client import Client
from mcp.client.stdio import StdioServerParameters, stdio_client


def launch_command(folder: Path, answers: dict[str, str]) -> StdioServerParameters:
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    values = {"__dirname": str(folder)}
    for name, option in manifest["user_config"].items():
        default = option.get("default", "")
        default = str(default).lower() if isinstance(default, bool) else default
        values[f"user_config.{name}"] = answers.get(name, default)

    def fill(text: str) -> str:
        for name, value in values.items():
            text = text.replace(f"${{{name}}}", value)
        assert "${" not in text, text
        return text

    config = manifest["server"]["mcp_config"]
    environment = {name: fill(value) for name, value in config["env"].items()}
    # A caller's active environment must not leak into the bundle.
    inherited = {k: v for k, v in os.environ.items() if not k.startswith(("WISP_", "UV_PROJECT", "VIRTUAL_"))}
    return StdioServerParameters(
        command=config["command"], args=[fill(arg) for arg in config["args"]], env=inherited | environment
    )


async def use(parameters: StdioServerParameters, log: Any) -> None:
    async with Client(stdio_client(parameters, errlog=log)) as client:

        async def call(tool: str, **arguments: Any) -> dict[str, Any]:
            result = await client.call_tool(tool, arguments)
            assert not result.is_error, result.content
            return result.structured_content or json.loads(result.content[0].text)

        tools = (await client.list_tools()).tools
        assert len(tools) == 35, len(tools)
        assert (await call("capabilities"))["file_writes"] is True
        assert (await call("server_status"))["status"] == 1
        before = await call("read_file", path="/server.cfg")
        assert "Île 🏝" in before["content"]
        await call(
            "replace_in_file",
            path="/server.cfg",
            old="Île 🏝",
            new="Forêt 🌲",
            expected_sha256=before["sha256"],
        )
        after = await call("read_file", path="/server.cfg")
        assert after["content"] == before["content"].replace("Île 🏝", "Forêt 🌲")
        refused = await client.call_tool("send_console_command", {"command": "quit"})
        assert refused.is_error and "WISP_ALLOW_COMMANDS" in refused.content[0].text


def main() -> None:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
        root = Path(temporary)
        folder = root / "Claude Extensions" / "wisp mcp é"
        with zipfile.ZipFile(sys.argv[1]) as bundle:
            bundle.extractall(folder)
        panel, certificate = start(root)
        threading.Thread(target=panel.serve_forever, daemon=True).start()
        answers = {
            "panel_url": f"https://localhost:{panel.server_port}",
            "api_token": TOKEN,
            "server_id": "abc12345",
            "allow_file_writes": "true",
        }
        parameters = launch_command(folder, answers)
        # uv reads the same variable to download the libraries, so keep the usual authorities.
        trusted = root / "trusted.pem"
        trusted.write_bytes(Path(certifi.where()).read_bytes() + certificate.read_bytes())
        assert parameters.env is not None
        parameters.env["SSL_CERT_FILE"] = str(trusted)
        log_path = root / "server.log"
        with log_path.open("w+", encoding="utf-8", errors="replace") as log:
            try:
                asyncio.run(asyncio.wait_for(use(parameters, log), 240))
            finally:
                log.seek(0)
                output = log.read()
                print(output[-3000:], file=sys.stderr)
        assert TOKEN not in output, "the key reached the log"
        panel.shutdown()
    print("Bundle: OK")


if __name__ == "__main__":
    main()
