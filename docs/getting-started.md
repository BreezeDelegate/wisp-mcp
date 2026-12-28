# Install from the source code

For the Claude app, the [README](../README.md) is shorter and needs no terminal. This page is for every other MCP client.

You need Python 3.11 or newer, Git, your panel address and a WISP Client API key.

Linux and macOS:

```bash
git clone https://github.com/BreezeDelegate/wisp-mcp.git
cd wisp-mcp
./setup.sh
```

Windows PowerShell:

```powershell
git clone https://github.com/BreezeDelegate/wisp-mcp.git
cd wisp-mcp
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

The script asks for the address, the key and an optional server ID. For a panel page at `/server/ABCDEFGH`, the server ID is `ABCDEFGH`. It then lists your servers to check that the key works, without changing anything.

The answers are saved in `.config/wisp-mcp/config.env` in your home folder. The file contains your key, so keep it private.

To update, run `git pull` and then the script again. It asks the same questions and turns every switch back off.

## Connect your client

The script ends by printing the full path of the program it installed. It isn't added to your PATH, so use that full path everywhere:

```json
{
  "mcpServers": {
    "wisp": {
      "command": "/full/path/to/wisp-mcp",
      "args": ["stdio"]
    }
  }
}
```

[clients.md](clients.md) covers Claude Code, ChatGPT and the others.

To check the connection again later, run the same program with `doctor` instead of `stdio`.

## Allow changes

Everything starts read-only. Edit `config.env`, turn on what you need, then restart your client:

```env
WISP_ALLOW_FILE_WRITES=true
WISP_ALLOW_COMMANDS=true
```

The full list is in [operations.md](operations.md).
