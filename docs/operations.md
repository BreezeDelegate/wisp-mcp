# Settings and operations

## Switches

Reading needs no switch. Everything else is off until you set one of these to `true`.

| Variable | Allows |
| --- | --- |
| `WISP_ALLOW_COMMANDS` | Console commands |
| `WISP_ALLOW_FILE_WRITES` | Creating, writing, copying, renaming, compressing and extracting files |
| `WISP_ALLOW_POWER` | Start, stop, restart |
| `WISP_ALLOW_BACKUPS` | Creating backups, locking and unlocking them |
| `WISP_ALLOW_DATABASES` | Creating databases |
| `WISP_ALLOW_SERVER_SETTINGS` | Switching monitoring and support access |
| `WISP_ALLOW_DESTRUCTIVE` | See below |

`WISP_ALLOW_DESTRUCTIVE` does nothing alone. Together with the matching switch above, it allows deleting files, backups and databases, restoring a backup, rotating a database password, force-killing and updating the server.

It doesn't protect you from a console command or a file edit. Those can do damage with their own switch only.

In the Claude app these are the switches in the extension settings.

## Other settings

| Variable | Default | |
| --- | --- | --- |
| `WISP_PANEL_URL` | | HTTPS address of the panel, without a path |
| `WISP_API_TOKEN` | | Client API key |
| `WISP_SERVER_ID` | empty | Server used when none is named |
| `WISP_TIMEOUT` | `30` | Seconds, from 1 to 120 |
| `WISP_MAX_WRITE_BYTES` | `2000000` | Largest file it may write |
| `WISP_CONFIG_FILE` | empty | Another file to read these settings from |

## Editing files

`replace_in_file` and `safe_write_file` check that the file hasn't changed since the AI read it, and read it again afterwards. `write_file` overwrites without checking. The AI is told to prefer the first two.

They refuse a file with characters that can't be read as UTF-8, because saving it would lose them.

This isn't a lock. Someone saving the same file at the same second can still be overwritten.

When a change times out or ends in a gateway error, it isn't sent again, because the panel may already have applied it. Look at the server before retrying.

## Over HTTP

`wisp-mcp serve` listens on `127.0.0.1:8000`. To listen elsewhere, it refuses to start without `WISP_MCP_AUTH_TOKEN` (24 characters or more) and `WISP_MCP_ALLOWED_HOSTS`. Put TLS in front of it.

| Variable | Default |
| --- | --- |
| `WISP_MCP_HOST` | `127.0.0.1` |
| `WISP_MCP_PORT` | `8000` |
| `WISP_MCP_AUTH_TOKEN` | empty |
| `WISP_MCP_ALLOWED_HOSTS` | empty, for example `mcp.example.com` |
| `WISP_MCP_ALLOWED_ORIGINS` | empty |
| `WISP_ALLOW_UNAUTHENTICATED_REMOTE` | `false`, leave it that way |

With Docker, copy `.env.example` to `.env`, fill it in, set the token and allowed hosts (`localhost:*` for a local try), then run `docker compose up -d`.

## Checks

`wisp-mcp doctor` checks the key and the default server. `wisp-mcp compatibility` checks that the panel still answers in the format this version expects. Both only read.
