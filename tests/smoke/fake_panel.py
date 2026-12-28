"""A small HTTPS panel that answers like WISP, for the smoke tests. Never points at a real server."""

from __future__ import annotations

import json
import os
import ssl
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

TOKEN = "smoke-test-key-0123456789"
SERVER = "/api/client/servers/abc12345"
FILES = {"/server.cfg": 'server.hostname "Île 🏝"\r\nserver.maxplayers 50\r\n'}
NAMES = {"name": "smoke", "uuid_short": "abc12345"}
ANSWERS = {
    "/api/client/servers": {"object": "list", "data": [{"object": "server", "attributes": NAMES}]},
    SERVER: {"object": "server", "attributes": NAMES},
    f"{SERVER}/resources": {"status": 1, "proc": {"cpu": {"total": 1.5}}},
    f"{SERVER}/files/directory": {"object": "list", "data": []},
    f"{SERVER}/backups": {"object": "list", "data": []},
    f"{SERVER}/databases": {"object": "list", "data": []},
}


class Panel(BaseHTTPRequestHandler):
    def answer(self, status: int, payload: object = None) -> None:
        body = b"" if payload is None else json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def handle_request(self) -> None:
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        body = json.loads(raw) if raw else {}
        path = self.path.partition("?")[0]
        if self.headers.get("Authorization") != f"Bearer {TOKEN}":
            self.answer(401, {"errors": [{"code": "Unauthenticated"}]})
        elif path == f"{SERVER}/files/read" and body.get("path") in FILES:
            self.answer(200, {"content": FILES[body["path"]]})
        elif path == f"{SERVER}/files/write" and self.command == "POST":
            FILES[body["path"]] = body["content"]
            self.answer(204)
        elif self.command == "GET" and path in ANSWERS:
            self.answer(200, ANSWERS[path])
        else:
            self.answer(404, {"errors": [{"code": "NotFound"}]})

    do_GET = do_POST = do_PUT = do_DELETE = handle_request

    def log_message(self, *args: object) -> None:
        pass


def start(folder: Path, port: int = 0) -> tuple[ThreadingHTTPServer, Path]:
    """Return the ready server and the certificate a client has to trust (SSL_CERT_FILE)."""
    certificate, key = folder / "panel.pem", folder / "panel.key"
    command = ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1"]
    command += ["-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost"]
    # Git Bash would otherwise rewrite "/CN=..." into a Windows path.
    environment = {**os.environ, "MSYS_NO_PATHCONV": "1"}
    subprocess.run(
        [*command, "-keyout", str(key), "-out", str(certificate)],
        check=True,
        capture_output=True,
        env=environment,
    )
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certificate, key)
    server = ThreadingHTTPServer(("127.0.0.1", port), Panel)
    server.socket = context.wrap_socket(server.socket, server_side=True)
    return server, certificate


if __name__ == "__main__":
    panel, _ = start(Path(sys.argv[1]), int(sys.argv[2]))
    panel.serve_forever()
