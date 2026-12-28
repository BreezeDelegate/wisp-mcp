"""Run the tools against a fake panel, down to the HTTP layer."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from hashlib import sha256
from typing import Any

import httpx
import pytest

from wisp_mcp import client as client_module
from wisp_mcp import server
from wisp_mcp.compatibility import validate_resources
from wisp_mcp.config import WispError, load_settings

Handler = Callable[[httpx.Request], httpx.Response]
Panel = Callable[[Handler], list[httpx.Request]]


@pytest.fixture
def panel(monkeypatch: pytest.MonkeyPatch) -> Iterator[Panel]:
    monkeypatch.setenv("WISP_API_TOKEN", "test-token")
    monkeypatch.setenv("WISP_SERVER_ID", "abc12345")
    for name in (
        "COMMANDS",
        "FILE_WRITES",
        "POWER",
        "BACKUPS",
        "DATABASES",
        "SERVER_SETTINGS",
        "DESTRUCTIVE",
    ):
        monkeypatch.setenv(f"WISP_ALLOW_{name}", "true")
    real_client = httpx.AsyncClient

    def install(handler: Handler) -> list[httpx.Request]:
        requests: list[httpx.Request] = []

        def record(request: httpx.Request) -> httpx.Response:
            requests.append(request)
            return handler(request)

        monkeypatch.setattr(
            client_module.httpx,
            "AsyncClient",
            lambda **kwargs: real_client(transport=httpx.MockTransport(record), **kwargs),
        )
        return requests

    yield install


def file_with(content: str) -> Handler:
    return lambda request: httpx.Response(200, json={"content": content})


def digest(content: str) -> str:
    return sha256(content.encode()).hexdigest()


# Paths, methods and bodies from the WISP client API documentation.
ROUTES: list[tuple[str, dict[str, Any], str, str, Any]] = [
    ("server_details", {}, "GET", "", None),
    ("server_status", {}, "GET", "/resources", None),
    ("audit_logs", {}, "GET", "/audit-logs", None),
    ("list_directory", {"path": "/cfg"}, "GET", "/files/directory", {"path": "/cfg"}),
    ("create_directory", {"path": "/cfg"}, "POST", "/files/directory", {"path": "/cfg"}),
    ("write_file", {"path": "/a", "content": "é"}, "POST", "/files/write", {"path": "/a", "content": "é"}),
    ("copy_file", {"path": "/a"}, "POST", "/files/copy", {"path": "/a"}),
    ("rename_file", {"path": "/a", "to": "/b"}, "PUT", "/files/rename", {"path": "/a", "to": "/b"}),
    ("compress_files", {"paths": ["/a"]}, "POST", "/files/compress", {"paths": ["/a"], "to": "/"}),
    ("decompress_archive", {"path": "/a.tar"}, "POST", "/files/decompress", {"path": "/a.tar"}),
    ("delete_file", {"path": "/a"}, "DELETE", "/files/delete", {"path": "/a"}),
    ("send_console_command", {"command": " say hi "}, "POST", "/command", {"command": "say hi"}),
    ("power", {"signal": "kill"}, "POST", "/power", {"signal": "kill"}),
    ("list_backups", {}, "GET", "/backups", None),
    ("create_backup", {"name": "before"}, "POST", "/backups", {"name": "before"}),
    ("deploy_backup", {"backup_id": "7"}, "POST", "/backups/7/deploy", None),
    ("delete_backup", {"backup_id": "7"}, "DELETE", "/backups/7", None),
    ("lock_backup", {"backup_id": "7"}, "POST", "/backups/7/locked", None),
    ("backup_download", {"backup_id": "7"}, "GET", "/backups/7/download", None),
    ("delete_database", {"database_id": "3"}, "DELETE", "/databases/3", None),
    ("rotate_database_password", {"database_id": "3"}, "POST", "/databases/3/rotate-password", None),
    ("toggle_monitoring", {}, "POST", "/advanced/monitor", None),
    ("toggle_support_access", {}, "POST", "/advanced/support", None),
    ("update_server", {"beta": True}, "POST", "/advanced/update", {"beta": True}),
]


@pytest.mark.parametrize(("tool", "arguments", "method", "suffix", "body"), ROUTES)
async def test_route(
    panel: Panel, tool: str, arguments: dict[str, Any], method: str, suffix: str, body: Any
) -> None:
    requests = panel(lambda request: httpx.Response(204))
    await getattr(server, tool)(**arguments)
    assert [(r.method, r.url.path) for r in requests] == [(method, f"/api/client/servers/abc12345{suffix}")]
    assert (json.loads(requests[0].content) if requests[0].content else None) == body


async def test_an_empty_answer_is_a_success(panel: Panel) -> None:
    panel(lambda request: httpx.Response(200))
    assert await server.send_console_command("say hi") == {"ok": True, "status_code": 200}


async def test_a_web_page_is_not_a_success(panel: Panel) -> None:
    panel(lambda request: httpx.Response(200, html="<html>Sign in</html>"))
    with pytest.raises(WispError, match="WISP_PANEL_URL"):
        await server.list_servers()


@pytest.mark.parametrize("status", [500, 502, 504])
async def test_failed_write_says_it_may_have_been_applied(panel: Panel, status: int) -> None:
    requests = panel(lambda request: httpx.Response(status, text="gateway"))
    with pytest.raises(WispError, match="may still have been applied"):
        await server.send_console_command("say hi")
    assert len(requests) == 1


async def test_dropped_write_says_it_may_have_been_applied(panel: Panel) -> None:
    def drop(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadError("reset", request=request)

    panel(drop)
    with pytest.raises(WispError, match="may still have been applied"):
        await server.power("restart")
    with pytest.raises(WispError) as failure:
        await server.server_status()
    assert "applied" not in str(failure.value)


async def test_write_that_never_left_is_not_uncertain(panel: Panel) -> None:
    def refuse(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    panel(refuse)
    with pytest.raises(WispError, match="Could not reach") as failure:
        await server.power("restart")
    assert "applied" not in str(failure.value)


async def test_search_offset_is_exact_after_letters_that_fold_longer(panel: Panel) -> None:
    content = "ßß needle\n"
    panel(file_with(content))
    result = await server.find_in_file("/a", "NEEDLE")
    assert result["matches"][0]["char_offset"] == content.index("needle")


async def test_search_excerpt_of_a_long_line_shows_the_match(panel: Panel) -> None:
    panel(file_with("x" * 9_000 + "needle" + "y" * 9_000))
    match = (await server.find_in_file("/a", "needle"))["matches"][0]
    assert "needle" in match["excerpt"]
    assert match["excerpt_truncated"] is True
    assert len(match["excerpt"]) < 4_100


async def test_search_drops_context_before_cutting_the_line(panel: Panel) -> None:
    panel(file_with("\n".join(["x" * 3_000, "short", "hostname foo", "short", "x" * 3_000])))
    match = (await server.find_in_file("/a", "hostname", context_lines=2))["matches"][0]
    assert match["excerpt"] == "2: short\n3: hostname foo\n4: short"
    assert match["excerpt_truncated"] is True


@pytest.mark.parametrize("query", ["a\nb", "a\n", "\n"])
async def test_search_refuses_several_lines(panel: Panel, query: str) -> None:
    panel(file_with("a\nb"))
    with pytest.raises(WispError, match="one line"):
        await server.find_in_file("/a", query)


@pytest.mark.parametrize(("count", "limited"), [(2, False), (3, True)])
async def test_search_is_limited_only_when_matches_are_left_out(
    panel: Panel, count: int, limited: bool
) -> None:
    panel(file_with("needle\n" * count))
    result = await server.find_in_file("/a", "needle", max_matches=2)
    assert result["match_count_returned"] == 2
    assert result["limited"] is limited


async def test_log_tail_is_bounded(panel: Panel) -> None:
    panel(file_with("z" * 3_000_000 + "last"))
    result = await server.read_log_tail("/log")
    assert len(result["content"]) == 100_000
    assert result["content"].endswith("last")
    assert result["truncated"] is True


async def test_binary_file_is_explained(panel: Panel) -> None:
    panel(lambda request: httpx.Response(200, content=b'{"content": "\\ud800"}'))
    for tool in (server.read_file, server.file_fingerprint, server.read_log_tail):
        with pytest.raises(WispError, match="text"):
            await tool("/a.bin")


async def test_edit_refuses_a_file_with_lost_characters(panel: Panel) -> None:
    content = "caf\ufffd = 1"
    requests = panel(file_with(content))
    with pytest.raises(WispError, match="UTF-8"):
        await server.replace_in_file("/a", "1", "2", digest(content))
    with pytest.raises(WispError, match="UTF-8"):
        await server.safe_write_file("/a", content + "\n", digest(content))
    assert {request.method for request in requests} == {"GET"}


async def test_unverified_edit_is_reported_as_written(panel: Panel) -> None:
    answers = iter([httpx.Response(200, json={"content": "a"}), httpx.Response(204)])

    def handler(request: httpx.Request) -> httpx.Response:
        try:
            return next(answers)
        except StopIteration:
            raise httpx.ReadTimeout("slow", request=request) from None

    panel(handler)
    with pytest.raises(WispError, match=r"was sent.*could not be checked"):
        await server.safe_write_file("/a", "b", digest("a"))


async def test_edit_reports_content_the_panel_changed(panel: Panel) -> None:
    panel(lambda r: httpx.Response(200, json={"content": "a"}) if r.method == "GET" else httpx.Response(204))
    with pytest.raises(WispError, match="verification failed"):
        await server.replace_in_file("/a", "a", "b", digest("a"))


async def test_rename_refuses_the_server_root(panel: Panel) -> None:
    requests = panel(lambda request: httpx.Response(204))
    with pytest.raises(WispError, match="root"):
        await server.rename_file("/", "/elsewhere")
    assert requests == []


async def test_database_list_hides_passwords(panel: Panel) -> None:
    row = {"object": "database", "attributes": {"id": 1, "username": "u1", "password": "hunter2"}}
    panel(lambda request: httpx.Response(200, json={"object": "list", "data": [row]}))
    result = await server.list_databases()
    assert "hunter2" not in str(result)
    assert result["data"][0]["attributes"]["username"] == "u1"


@pytest.mark.parametrize(
    "url",
    [
        "https://exa mple.com",
        "https://[bad",
        "https://panel.example.test:abc",
        "https://pa\tnel.example.test",
        "https://:443",
        "https://-é.com",
        "https://panel.example.test/server/abc",
        "https://user:pw@panel.example.test",
        "panel.example.test",
    ],
)
def test_bad_panel_address_is_explained(monkeypatch: pytest.MonkeyPatch, url: str) -> None:
    monkeypatch.setenv("WISP_PANEL_URL", url)
    with pytest.raises(WispError, match=r"https://panel\.example\.com"):
        load_settings()


@pytest.mark.parametrize("token", ["clé-secrète", "tok\nsecret", "Bearer secret"])
def test_key_that_cannot_be_sent_is_explained(monkeypatch: pytest.MonkeyPatch, token: str) -> None:
    monkeypatch.setenv("WISP_API_TOKEN", token)
    with pytest.raises(WispError, match="WISP_API_TOKEN") as failure:
        load_settings()
    assert token not in str(failure.value)


def test_documented_resource_shape_is_compatible() -> None:
    validate_resources({"status": 1, "proc": {"cpu": {}, "memory": {}, "disk": {}}})
