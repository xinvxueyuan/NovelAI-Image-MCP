# Quick start

The fastest way to use NovelAI Image MCP is `uvx`. You do **not** need to clone
the repository, create a virtualenv, or install the package globally.

(uvx)=

## Run with uvx (recommended)

```bash
uvx -p 3.14 novelai-image-mcp@latest serve
```

`uvx` is part of [uv](https://docs.astral.sh/uv/). If the command is not found,
[install uv](installation.md) first. The `-p 3.14` flag pins a
supported Python; `@latest` selects the newest published release.

:::{note}
`serve` starts the **stdio** server. It reads MCP JSON-RPC from stdin and writes
responses to stdout, so you normally launch it from an MCP host rather than a
terminal. For a shell test, use the CLI commands below.
:::

## 1. Set your NovelAI token

Create a persistent API token at <https://novelai.net> → **Account** → **API**.
Then export it in the shell that launches the server:

```bash
export NOVELAI_TOKEN=pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

```powershell
$env:NOVELAI_TOKEN = "pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

For an MCP host, put the token in the host's `env` block instead (next step).

## 2. Add the server to your MCP host

Claude Desktop (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "novelai-image": {
      "command": "uvx",
      "args": ["-p", "3.14", "novelai-image-mcp@latest", "serve"],
      "env": { "NOVELAI_TOKEN": "pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" }
    }
  }
}
```

Restart the host. You should see a `novelai-image` server with 11 tools. Ask the
agent to *"generate a watercolor painting of a fox"* and watch it call
`generate_image`.

For Cline, Cursor, Continue, Windsurf, and Codex CLI, copy the matching snippet
from [Agent hosts](transports/agent-hosts.md).

## 3. Generate an image from the CLI

No MCP host required — run the same package as a one-shot CLI:

```bash
uvx -p 3.14 novelai-image-mcp@latest generate \
  --prompt "a cat sitting on a windowsill, masterpiece, best quality" \
  --width 832 \
  --height 1216
```

The CLI prints the path to the saved PNG:

```text
outputs/generate-YYYYMMDD-HHMMSS-NNN.png
```

## 4. Optional: serve over HTTP

For remote clients or a long-lived service:

```bash
MCP_TRANSPORT=streamable-http uvx -p 3.14 novelai-image-mcp@latest serve
```

```powershell
$env:MCP_TRANSPORT = "streamable-http"
uvx -p 3.14 novelai-image-mcp@latest serve
```

The server listens at <http://127.0.0.1:8000/mcp> by default. Override with
`MCP_HOST` / `MCP_PORT` / `MCP_PATH`. See [HTTP transport](transports/http.md)
for auth and deployment details.

## 5. Verify your account

```bash
uvx -p 3.14 novelai-image-mcp@latest info
```

This returns your tier and Anlas balance without spending Anlas. You can also
call the `get_subscription` MCP tool from your agent.

## Prefer a different install path?

- **Persistent CLI install** — `uv tool install` / `pip install` / Docker:
  [Installation options](installation.md)
- **Source checkout** — clone, edit, test, and contribute:
  [Development](development/index.md)
- **Agent skills** — teach your coding agent the CLI and tool parameters:
  [Agent skills](skills.md)

## Troubleshooting

:::{admonition} `uvx: command not found`
:class: warning

Install uv first: [Install uv](installation.md).
:::

:::{admonition} Credentials error
:class: warning

If you see:

```text
RuntimeError: NovelAI credentials are not configured: set NOVELAI_TOKEN or
NOVELAI_USERNAME + NOVELAI_PASSWORD (see .env.example).
```

Make sure `NOVELAI_TOKEN` is set in the environment that launches `uvx` (or in
the MCP host's `env` block) and starts with `pst-`. The `info` subcommand is the
cheapest way to verify auth without spending Anlas.
:::

:::{admonition} First run is slow
:class: tip

The first `uvx` run downloads the package and its dependencies. Later runs use
uv's cache. Behind a corporate proxy, set `UV_HTTP_TIMEOUT=300` (seconds).
:::

:::{admonition} Image not saved
:class: warning

Check `NOVELAI_OUTPUT_DIR` (default: `outputs`). The directory must be writable
by the user running the server. In Docker, the directory is `/app/outputs` and
is backed by a named volume (`novelai-outputs`).
:::
