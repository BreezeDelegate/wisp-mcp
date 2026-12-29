# You run a hosting company?

[En français](hosts.fr.md)

If your customers use the WISP panel, you can give them Wisp MCP. They ask Claude why their server crashed, and it reads the logs for them.

It's free, commercial use included, under the [Apache 2.0](../LICENSE) licence. You don't have to ask.

## Give your customers a version with your address in it

1. Download the `.mcpb` file from [Releases](https://github.com/BreezeDelegate/wisp-mcp/releases/latest), and [host_bundle.py](../scripts/host_bundle.py). You need Python 3.11 or newer.
2. Run this with your address and your name:

   ```bash
   python host_bundle.py wisp-mcp-X.Y.Z.mcpb https://panel.example.com --name "Example Host"
   ```

3. Put the new file, which ends in `-host.mcpb`, on your site or in your help pages.

Your customer installs it as explained in the [README](../README.md), and only has to paste their own key. Never put a key in the file you hand out.

The file doesn't update itself. When a new version comes out, make a new one.

## What it does on your side

- It runs on your customer's computer and talks to your panel with your customer's key. It can't do more than that key allows.
- Nothing goes through a server of ours. What the AI reads goes to the AI service your customer uses.
- It starts read-only. Your customer turns on each kind of change, see [the switches](operations.md#switches).
- It uses the WISP Client API. If you limit requests or block API keys, it follows those limits.

Try it on a test server first. `wisp-mcp compatibility` checks that your panel answers as expected, without changing anything.

## What we ask

Keep the `LICENSE` and `NOTICE` files, and say so if you changed the code. That's what the licence asks for. A link to this page is welcome, not required.

You can say that your extension is based on Wisp MCP. Don't present it as an official WISP product: this project isn't affiliated with WISP.

There is no warranty and no guaranteed support. If you need something adapted, [open an issue](https://github.com/BreezeDelegate/wisp-mcp/issues) and tell us what your customers need.
