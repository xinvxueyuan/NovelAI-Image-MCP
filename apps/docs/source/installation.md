# Installation options

NovelAI Image MCP needs Python 3.13 or 3.14. You do **not** need to clone this
repository to use it; pick the lightest option below. The source checkout is
only for contributors.

## Step 0: install uv

`uvx` and `uv tool` ship with [uv](https://docs.astral.sh/uv/). Install it once:

=== "Unix / macOS"

    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

=== "Windows (PowerShell)"

    ```powershell
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    ```

=== "pip / pipx"

    ```bash
    pipx install uv
    ```

Verify the install:

```bash
uv --version
```

## Step 1: set your NovelAI token

Create a persistent API token at <https://novelai.net> → **Account** → **API**,
then export it in the shell (or put it in your MCP host's `env` block):

```bash
export NOVELAI_TOKEN=pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

```powershell
$env:NOVELAI_TOKEN = "pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

`NOVELAI_USERNAME` + `NOVELAI_PASSWORD` works too. Every command below exits
with a credentials error until one of those is set.

## Option A: uvx (no install, recommended)

Best for first-time users and MCP hosts. `uvx` downloads the published package
on demand, caches it, and `-p 3.14` pins a supported interpreter.

```bash
uvx -p 3.14 novelai-image-mcp@latest info    # verify credentials
uvx -p 3.14 novelai-image-mcp@latest serve   # start the server
```

The same command goes into your MCP host config:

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

## Option B: persistent install

Install the console script once with `uv tool`:

```bash
uv tool install --python 3.14 novelai-image-mcp
novelai-image-mcp info
novelai-image-mcp serve
```

Or use `pip` with Python 3.13 or 3.14 (the package requires `>=3.13,<3.15`;
`python3.12 -m pip install` and `python3.15 -m pip install` are rejected):

```bash
python3.14 -m pip install novelai-image-mcp
```

The `novelai-image-mcp` command is then available without `uvx`.

## Option C: Docker

The Docker path runs from a repository checkout, because the build context and
`docker-compose.yml` live at the repo root.

```bash
git clone https://github.com/xinvxueyuan/NovelAI-Image-MCP.git
cd NovelAI-Image-MCP
cp .env.example .env        # set NOVELAI_TOKEN in .env
docker compose up --build
```

The image builds from
[`apps/server/Dockerfile`](https://github.com/xinvxueyuan/NovelAI-Image-MCP/blob/main/apps/server/Dockerfile)
and exposes the streamable-http transport on port `8000` by default. See
[Transports → streamable-http](transports/http.md) for advanced configuration.

## Option D: source checkout (contributors)

Only needed if you want to modify the code, run the tests, or build the docs.

```bash
git clone https://github.com/xinvxueyuan/NovelAI-Image-MCP.git
cd NovelAI-Image-MCP
uv sync --python 3.14   # or 3.13 for the minimum supported interpreter
cp .env.example .env    # set NOVELAI_TOKEN in .env
uv run python -m novelai_image_mcp serve
```

This installs the server runtime, the Sphinx documentation toolchain, and the
shared dev tools into one `.venv/` at the repo root.

:::{tip}
To install only what is needed to run the server:

```bash
uv sync --no-dev --all-extras
```
:::

For the full contributor workflow, see [Development](development/index.md).

## Verify

```bash
uvx -p 3.14 novelai-image-mcp@latest info
```

If `info` returns JSON with your account `tier` and Anlas balance, you're ready
to [generate your first image](quickstart.md).

## Next steps

- [Quick start](quickstart.md) — generate your first image
- [Agent hosts](transports/agent-hosts.md) — Claude Desktop, Cline, Cursor, Continue, Windsurf, Codex CLI
- [Tools reference](tools/index.md) — every MCP tool
- [Transports](transports/index.md) — stdio vs streamable-http
