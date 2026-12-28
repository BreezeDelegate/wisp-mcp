# On a Linux server that stays on

You need this for ChatGPT, or if you want to reach your game server from several computers. The Claude app doesn't need it.

This machine doesn't host your game, that stays with your host. Wisp MCP is light, so the smallest server of any provider is enough for it alone.

On Debian 12, Ubuntu 24.04 or newer:

```bash
curl -fsSL https://raw.githubusercontent.com/BreezeDelegate/wisp-mcp/main/install-vps.sh -o install-vps.sh
less install-vps.sh
sudo bash install-vps.sh
```

The second line is there so you can read the script before running it as root. Add `--with-openai` at the end for [ChatGPT](chatgpt.md).

It installs the latest release, creates a `wisp-mcp` system user, asks for your panel address and key, and checks that they work. The settings are in `/etc/wisp-mcp/config.env` and start read-only.

To update, run it again. It asks for the address and key again, and turns every switch back off. If the update fails, the previous version and its settings stay in place.

Next: [connect your AI client](clients.md).
