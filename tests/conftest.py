from __future__ import annotations

import os

import pytest

from wisp_mcp import config


@pytest.fixture(autouse=True)
def base_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Start every test from a blank setup, never from the developer's real config or token."""
    for name in list(os.environ):
        if name.startswith("WISP_"):
            monkeypatch.delenv(name)
    monkeypatch.setattr(config, "load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("WISP_PANEL_URL", "https://panel.example.test")
