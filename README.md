<img src="docs/assets/banner.en.webp" alt="Wisp MCP" width="100%">

Talk to your game server from Claude. You ask "why did the server crash last night?", it opens the logs and tells you what it found.

It works with hosts that use the WISP panel, for Rust, Minecraft or any other game. Hosts often change the logo and the colours, so if you have a doubt, see [how to recognise WISP](docs/panel-recognition.md).

## Install it in Claude

This is for the Claude app on Windows. You don't need a terminal.

1. Download the `.mcpb` file from [Releases](https://github.com/BreezeDelegate/wisp-mcp/releases/latest).
2. In Claude, open Settings, then Desktop app. Next to Extensions, choose Manage, then Advanced settings, then Install Extension, and pick the file.
3. Fill in the address of your panel and your key.

The first start can take a minute, because Python and a few libraries have to be downloaded.

## Your address and your key

The address is the start of what your browser shows when the panel is open, for example `https://panel.example.com`. Leave out everything after that.

For the key, click your profile in the panel and open Security Controls. Create a key there and copy it straight away, it may only be shown once. If you can't find it, ask your host how to create a WISP Client API key.

Treat the key like a password. Put it in the extension settings, never in the chat.

The server ID is optional. It's the short code after `/server/` in the address.

## Then just ask

- "Is my server running fine? Check the memory and the CPU."
- "Read the latest logs and tell me why this plugin won't load."
- "Change the server name in the config, and keep a copy of the file first."

The first two work right away. The third one needs you to allow file changes.

## What it can break

At first it can only look. It can't change anything until you turn on a switch in the extension settings: file changes, console commands, power, backups, databases or server settings.

Deleting a file, restoring a backup, changing a database password, force-killing or updating the server also need a second switch, "Allow destructive operations". Leave it off most of the time.

That second switch doesn't cover everything. With file changes on, it can overwrite a config. With console commands on, it can run any command your console accepts, including one that wipes data. Make a backup first.

Whatever the AI reads goes into your conversation, including passwords written in config files.

## ChatGPT, Claude Code and the rest

It also works with [other AI apps](docs/clients.md), or from [a small Linux server that stays on](docs/vps.md). All the settings are in [operations](docs/operations.md).

The full list of tools is on [Glama](https://glama.ai/mcp/servers/BreezeDelegate/wisp-mcp).

## You run a hosting company?

You can give your customers a version with your panel address already filled in. See [the page for hosts](docs/hosts.md).

## A problem?

[Write it here](https://github.com/BreezeDelegate/wisp-mcp/issues), with the message you see. Hide your key and your passwords first.

---

[Lire en français](README.fr.md). Free, commercial use included, under the [Apache 2.0](LICENSE) licence. Unofficial tool, not affiliated with WISP.
