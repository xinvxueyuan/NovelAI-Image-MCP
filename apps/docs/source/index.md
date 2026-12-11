# NovelAI Image MCP

```{image} _static/logo.svg
:alt: NovelAI Image MCP
:width: 120px
:align: center
```

**Give your AI agent NovelAI image generation — without cloning a repository.**

NovelAI Image MCP exposes txt2img, img2img, inpaint, upscale, Director tools,
ControlNet annotation, tag suggestions, vibe transfer, and account queries as
standard MCP tools. Run it locally over stdio or remotely over streamable HTTP.

## Start with uvx

```bash
uvx -p 3.14 novelai-image-mcp@latest serve
```

No clone, no virtualenv, no build step. `uvx` downloads the published package,
pins Python 3.14, and starts the stdio server. Set `NOVELAI_TOKEN`, add the
command to your MCP host, and your agent can generate images.

- [**Quick start (2 minutes)**](quickstart.md) — uvx, token, host config, first image
- [Agent host configs](transports/agent-hosts.md) — Claude Desktop, Cline, Cursor, Continue, Windsurf, Codex CLI
- [CLI reference](tools/index.md) — run the same tools from a shell

## Choose your path

| I want to… | Start here | You'll need |
|---|---|---|
| Use it in 2 minutes | [Quick start](quickstart.md) | `uv` + a NovelAI token |
| Install it permanently | [Installation options](installation.md) | `uv` or `pip` |
| Connect my agent host | [Agent hosts](transports/agent-hosts.md) | `uvx` |
| Deploy remotely or in Docker | [HTTP transport](transports/http.md) | Docker or a host |
| Build or contribute | [Development](development/index.md) | Git + Python 3.13/3.14 |

## What it does

- **11 MCP tools** covering the NovelAI image API: generate, img2img, inpaint,
  upscale, Director, annotate, tags, vibe, account.
- **Two transports**: stdio for local agents and streamable HTTP for remote or
  multi-client deployments.
- **Images the agent can see**: base64 `Image` content blocks plus PNG files on
  disk.
- **Async tools + sync CLI**: use it from an MCP host or a shell script.
- **Agent skills**: optional [skills.sh](https://www.skills.sh) packages that teach coding agents the CLI
  and tool parameters.

## Documentation

```{toctree}
:maxdepth: 2
:caption: Start here
:hidden:

quickstart
```

```{toctree}
:maxdepth: 2
:caption: Install & configure
:hidden:

installation
configuration
```

```{toctree}
:maxdepth: 2
:caption: Use it
:hidden:

tools/index
tutorials/index
transports/index
skills
```

```{toctree}
:maxdepth: 1
:caption: Develop
:hidden:

development/index
```

```{toctree}
:maxdepth: 1
:caption: API reference
:hidden:

api/index
```

```{toctree}
:maxdepth: 1
:caption: About
:hidden:

about/license
about/changelog
about/tool-validation
```

## Project links

- **Source**: <https://github.com/xinvxueyuan/NovelAI-Image-MCP>
- **Issues**: <https://github.com/xinvxueyuan/NovelAI-Image-MCP/issues>
- **License**: [MIT](about/license.md)
- **Changelog**: [Keep a Changelog](about/changelog.md)
- **NovelAI API docs**: <https://image.novelai.net/docs/index.html>
