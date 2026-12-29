# Changelog

## 1.6.0 - 2026-12-29

- new license: Apache 2.0 instead of PolyForm Noncommercial, so commercial use is allowed
- `scripts/host_bundle.py`: hosting companies can make a copy of the Claude extension with their panel address and name filled in
- a page for hosting companies, in English and French

The tools themselves are the same as in 1.5.0.

## 1.5.0 - 2026-12-28

Fixed:

- show the AI why a tool failed; recent versions of the MCP library replaced every message, including "capability disabled", with a generic one
- never send a change twice after a gateway error; a console command or a toggle could run twice
- report a panel redirect as an error instead of a success
- make `doctor` fail when the address answers with something other than the WISP API
- refuse console commands containing a line break, and refuse to delete the server root
- keep the API key out of error messages even when a long message is cut in the middle of it
- create the configuration file as private from the start, and check the panel address before saving it
- say so when the configuration file can't be read, or the address or key can't be valid
- warn that a change may have been applied after any interrupted connection or server error, and when an edit was sent but couldn't be checked
- report a web page answered by a wrong address as an error instead of a result
- refuse to edit a file whose characters can't be read as UTF-8, and to move the server root
- `find_in_file`: exact position after letters such as "ß", and an excerpt that shows the match in very long lines
- `read_log_tail`: never return more than 100000 characters
- `lock_backup`: tell the AI that it can also remove the protection
- `list_databases`: hide the passwords
- `compatibility`: accept the answer format of the WISP documentation
- `setup.ps1`: work without the `py` launcher and stop at the first failure
- `install-vps.sh`: install `python3-venv` when missing, take the tunnel files from the installed release, keep the previous version when an update fails, and no longer depend on GitHub's API limits
- `wisp-mcp-openai-setup`: keep the runtime key out of the process list, and apply a new key when the tunnel already runs
- `compose.yml`: make the container reachable when `.env` comes from `.env.example`

Changed:

- the Claude extension ships with the library versions it was tested with
- describe every tool and parameter for the AI, and correct the annotations of the two toggle tools
- shorter README and docs, in English and French
- full text of the PolyForm Noncommercial 1.0.0 license, same terms
- the onboarding website is gone; the documentation lives in this repository

## 1.4.1 - 2026-08-15

- clarify that large-file context optimization is adaptive and must never trade correctness for token savings

## 1.4.0 - 2026-08-15

- add a maintained French README and a `/fr/` beginner guide with shared visual assets
- add reciprocal `hreflang` metadata and a bilingual sitemap for the GitHub Pages site

- test the supported Python range on 3.11 and 3.14 in CI
- add Mypy and Bandit to blocking CI quality checks
- add a weekly dependency vulnerability audit with `pip-audit`

- add paginated server, directory, backup, and database listings
- add bounded `read_file_chunk`, literal `find_in_file`, and `file_fingerprint` tools for large files
- add SHA-256 guarded `safe_write_file` and targeted `replace_in_file` with post-write verification
- include SHA-256 and continuation metadata in regular text-file reads

## 1.3.0 - 2026-08-15

- add a read-only live WISP API compatibility probe that detects route or response-shape breakage
- add Dependabot coverage for Python dependencies and GitHub Actions

## 1.2.2 - 2026-08-15

- ensure the OpenAI tunnel parent directory is owned by the Wisp service account before profile initialization
- use local WISP client/admin screenshots in the beginner recognition guide and README

## 1.2.1 - 2026-08-15

- make all public positioning and install examples hosting-provider agnostic
- add visual WISP panel recognition and beginner-focused GitHub Pages onboarding
- document ChatGPT, Claude Code, stdio, Streamable HTTP, and MCP Bundle client paths
- correct source-available terminology for the PolyForm Noncommercial license

## 1.2.0 - 2026-08-15

- add MCP Bundle distribution for one-click compatible clients
- add automated publication to the official MCP Registry with GitHub OIDC
- add an indexable GitHub Pages landing page, sitemap, and repository discovery metadata
- improve WISP Panel, game-server, Rust, and Minecraft discovery terms without tying the project to a hosting provider
- clarify the PolyForm Noncommercial license in the README

## 1.1.2 - 2026-08-15

- fix Linux VPS installer permissions so the dedicated `wisp-mcp` service account can execute the installed virtual environment

## 1.1.1 - 2026-08-15

- report the installed package version from the MCP runtime and health endpoint

## 1.1.0 - 2026-08-15

- add a one-line hardened Linux VPS installer
- add guided OpenAI Secure MCP Tunnel setup
- add a copyable assistant onboarding prompt and VPS sizing guide
- support pytest 9 in development environments

## 1.0.0

- Generic Wisp Client API support.
- Local stdio and Streamable HTTP transports.
- Read-only server, file, audit, backup and database tools.
- Opt-in file, console, power, backup, database and server-setting operations.
- Separate destructive capability gate.
- Interactive setup and connection doctor.
