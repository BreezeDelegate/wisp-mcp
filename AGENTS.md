# Agent instructions

Wisp MCP is a public Python MCP server for the WISP panel client API. Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing it, and run the checks listed there.

- Never test against a real panel or game server without the owner's explicit agreement. Use the fake panel in `tests/smoke`, or a mocked HTTP transport as in `tests/test_panel_answers.py`.
- Reproduce a bug with a test before fixing it.
- Every tool that changes something stays behind its `WISP_ALLOW_*` switch, off by default. Deletions and restores also need `WISP_ALLOW_DESTRUCTIVE`.
- Never print, log or commit an API key, a password or a private address.
- Tool descriptions are read by the AI that uses the tool: keep them exact, including what can go wrong.
- Keep `README.md` and `README.fr.md` in step, short, and readable by someone who never opens a terminal.
- A `v*` tag publishes a release and an entry in the public MCP registry. Only the owner decides that.

If you work in the owner's own environment, load its private workspace rules first. They don't belong in this repository.
