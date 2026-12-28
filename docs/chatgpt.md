# ChatGPT

ChatGPT can't start a program on your computer, so Wisp MCP runs on a [Linux server that stays on](vps.md) and connects through OpenAI's Secure MCP Tunnel. The tunnel only makes outgoing connections, so you don't open any port.

What you can use depends on your ChatGPT plan and workspace settings. Check [OpenAI's page on custom MCP servers](https://help.openai.com/en/articles/12584461) first.

1. On the server, install Wisp MCP with the tunnel client:

   ```bash
   curl -fsSL https://raw.githubusercontent.com/BreezeDelegate/wisp-mcp/main/install-vps.sh -o install-vps.sh
   less install-vps.sh
   sudo bash install-vps.sh --with-openai
   ```

2. In your OpenAI account, create a tunnel and a runtime API key for it. [OpenAI explains how](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels).

3. Back on the server, enter both in the terminal, never in a chat:

   ```bash
   sudo wisp-mcp-openai-setup
   ```

4. When it says the tunnel is ready, add a custom MCP server in ChatGPT, choose Tunnel as the connection and pick yours.

OpenAI moves these menus around. If something doesn't match, trust their page.
