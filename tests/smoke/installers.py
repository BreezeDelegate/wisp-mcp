"""Run install-vps.sh and setup.sh for real against a fake panel. Changes the machine: use a throwaway one.

Usage, as root on Debian or Ubuntu: python3 tests/smoke/installers.py source.tar.gz
The archive stands in for the GitHub release (git archive --prefix=wisp-mcp-test/ ...).
"""

from __future__ import annotations

import os
import pty
import stat
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from fake_panel import TOKEN, start

CONFIG = Path("/etc/wisp-mcp/config.env")
PREVIOUS = Path("/opt/wisp-mcp/venv.previous")
CURL = """#!/bin/bash
case "$*" in
  *BreezeDelegate/wisp-mcp/releases/latest*) printf https://github.com/x/y/releases/tag/vtest ;;
  *BreezeDelegate/wisp-mcp/archive*) cp "$TEST_SOURCE" "${@: -1}" ;;
  *) exec /usr/bin/curl "$@" ;;
esac
"""


# Records whether the new tunnel files were in place when the service was restarted.
SYSTEMCTL = """#!/bin/sh
[ "$1" = try-restart ] && [ -x /usr/local/bin/tunnel-client ] && touch "$HOME/restarted"
exit 0
"""


def run(command: list[str], environment: dict[str, str], answers: list[tuple[str, str]]) -> tuple[int, str]:
    """Run in a terminal, since the installers read the key from one, and answer each prompt."""
    child, terminal = pty.fork()
    if child == 0:
        os.execvpe(command[0], command, environment)
    output, position = "", 0
    waiting = list(answers)
    while True:
        try:
            data = os.read(terminal, 4096)
        except OSError:  # Linux reports the end of a terminal this way
            break
        if not data:
            break
        output += data.decode(errors="replace")
        if waiting and waiting[0][0] in output[position:]:
            position = len(output)
            os.write(terminal, (waiting.pop(0)[1] + "\n").encode())
    code = os.waitstatus_to_exitcode(os.waitpid(child, 0)[1])
    print(output)
    assert not waiting, f"never asked: {waiting}"
    assert TOKEN not in output, "the key was printed"
    return code, output


def doctor(environment: dict[str, str]) -> None:
    # The same wrapper the clients use: it must start and stop cleanly for the service account.
    command = ["runuser", "-u", "wisp-mcp", "--", "/usr/local/bin/wisp-mcp-stdio"]
    subprocess.run(command, stdin=subprocess.DEVNULL, env=environment, check=True, timeout=60)


def main() -> None:
    source = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        root.chmod(0o755)
        subprocess.run(["tar", "-xzf", str(source), "-C", str(root)], check=True)
        repository = root / "wisp-mcp-test"
        panel, certificate = start(root)
        threading.Thread(target=panel.serve_forever, daemon=True).start()
        trusted = root / "trusted.pem"
        trusted.write_bytes(
            Path("/etc/ssl/certs/ca-certificates.crt").read_bytes() + certificate.read_bytes()
        )
        trusted.chmod(0o644)
        (root / "home").mkdir()
        stubs = root / "bin"
        stubs.mkdir()
        for name, text in {"curl": CURL, "systemctl": SYSTEMCTL}.items():
            (stubs / name).write_text(text)
            (stubs / name).chmod(0o755)
        environment = {
            **os.environ,
            "PATH": f"{stubs}:{os.environ['PATH']}",
            "TEST_SOURCE": str(source),
            "SSL_CERT_FILE": str(trusted),
            "HOME": str(root / "home"),
        }
        url = f"https://localhost:{panel.server_port}"
        install = ["bash", str(repository / "install-vps.sh")]
        prompts = ("WISP panel URL", "Default server ID", "API token")

        print("== first install, wrong key")
        code, _ = run(install, environment, list(zip(prompts, (url, "abc12345", "wrong"), strict=True)))
        assert code != 0 and not CONFIG.exists()
        code, output = run(install, environment, list(zip(prompts, (url, "abc12345", "wrong"), strict=True)))
        assert code != 0 and "previous version" not in output

        print("== install")
        good = list(zip(prompts, (url, "abc12345", TOKEN), strict=True))
        code, output = run(install, environment, good)
        assert code == 0 and "Wisp API: OK" in output
        assert stat.S_IMODE(CONFIG.stat().st_mode) == 0o640 and CONFIG.group() == "wisp-mcp"
        doctor(environment)

        print("== failed update keeps the previous install")
        saved = CONFIG.read_text() + "# mine\n"
        CONFIG.write_text(saved)
        code, output = run(install, environment, list(zip(prompts, (url, "", "wrong"), strict=True)))
        assert code != 0 and "previous version" in output
        assert CONFIG.read_text() == saved and not PREVIOUS.exists()
        doctor(environment)

        print("== update with the ChatGPT tunnel")
        code, _ = run([*install, "--with-openai"], environment, good)
        assert code == 0 and not PREVIOUS.exists()
        assert os.access("/usr/local/bin/tunnel-client", os.X_OK)
        assert (root / "home" / "restarted").exists()
        doctor(environment)

        print("== setup.sh")
        prompts = ("Wisp panel URL", "Default server ID", "Wisp API token")
        good = list(zip(prompts, (url, "abc12345", TOKEN), strict=True))
        code, output = run(["bash", str(repository / "setup.sh")], environment, good)
        assert code == 0 and "Wisp API: OK" in output
        personal = root / "home" / ".config" / "wisp-mcp" / "config.env"
        assert stat.S_IMODE(personal.stat().st_mode) == 0o600
    print("Installers: OK")


if __name__ == "__main__":
    main()
