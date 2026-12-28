# Connect an AI client

Any client that speaks MCP over stdio or Streamable HTTP can use Wisp MCP.

## Claude app

Install the `.mcpb` file from the [latest release](https://github.com/BreezeDelegate/wisp-mcp/releases/latest), as explained in the [README](../README.md).

The app is expected to provide `uv`, the program that downloads Python and the libraries. If the extension log says `uv` can't be found, install it from [docs.astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/) and restart Claude.

## Claude Code

On the same machine, use the path printed by the [setup script](getting-started.md):

```bash
claude mcp add --scope user wisp -- /full/path/to/wisp-mcp stdio
```

With Wisp MCP on a [Linux server](vps.md), SSH can carry the connection and no port has to be opened:

```bash
claude mcp add --scope user wisp -- ssh user@your-vps /usr/local/bin/wisp-mcp-stdio
```

Use an SSH key, since nobody will be there to type a password. The configuration is only readable by root and the `wisp-mcp` group, so add your user to that group once, then log in again:

```bash
sudo usermod -aG wisp-mcp user
```

Members of that group can read the WISP key.

Check with `claude mcp get wisp`. See also the [Claude Code MCP documentation](https://code.claude.com/docs/en/mcp).

## ChatGPT

See [chatgpt.md](chatgpt.md).

## Over HTTP

`wisp-mcp serve` starts a Streamable HTTP server on `127.0.0.1:8000`, at `/mcp`. Read [operations.md](operations.md) before making it reachable from anywhere else.
