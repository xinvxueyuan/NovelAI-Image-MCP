# NovelAI Image MCP

## 语言

| English | 简体中文 | 日本語 |
|---|---|---|
| [English](../../README.md) | [简体中文](README-zh.md) | [日本語](README-ja.md) |

[![CI][ci-badge]][ci-workflow]
[![Docs][docs-badge]][docs]
[![License: MIT][mit-badge]][license]
[![uv][uv-badge]][uv]
[![Python 3.13 | 3.14][python-badge]][python]
[![REUSE status][reuse-badge]][reuse]
[![DeepWiki][deepwiki-badge]][deepwiki]
[![skills.sh][skills-badge]][skills-sh]

[![NovelAI Image MCP - MCP server for integrating NovelAI Image generation into AI | Product Hunt][product-hunt-badge]][product-hunt] [![Featured on Lifto][lifto-badge]][lifto]

一个 [MCP（模型上下文协议）][mcp] 服务端，把 **NovelAI 图像生成** 能力暴露给
AI 智能体（Claude Desktop、Cline、自定义 Agent、远程客户端）；同时提供同步 CLI，
以及三个 [skills.sh][skills-site] 技能包，教这些智能体如何驱动上面两种入口。

服务端基于 FastMCP 4（MCP SDK v2 `mcp>=2.3.0` 之上的 fastmcp 框架）构建，
覆盖文生图 / 图生图 / 局部重绘、4× 放大、Director 工具（线稿、表情、去背景……）、
ControlNet 标注、标签建议、Vibe 编码与账户订阅查询，全部走标准 MCP 工具接口。

> 📖 **在线文档**：[xinvxueyuan.github.io/NovelAI-Image-MCP][docs]

## 立即运行

```bash
uvx -p 3.14 novelai-image-mcp@latest serve
```

无需 clone、无需虚拟环境、无需构建。把这条命令加入 MCP host 并设置
`NOVELAI_TOKEN`，智能体就能生成图像。详见[快速开始](#快速开始)或
[两分钟上手][quickstart-docs]。

## 三种使用方式

三者都封装同一个异步 `NovelAIClient`，区别只在调用方式。

- **MCP 工具** —— 交互式智能体会话（Claude Desktop、Cline 等），Agent 能看到
  base64 `Image` 内容块。
- **CLI** —— Shell 脚本、CI 任务、一次性命令；保存 PNG 并打印路径，不返回图像块。
- **智能体技能** —— 可移植的指令，告诉智能体如何使用前两者；Agent 是否可见图像
  取决于技能驱动的入口。

## 特性

- **11 个 MCP 工具**，覆盖 NovelAI 图像 API 全部能力。
- **2 个 prompt + 3 个资源 + 1 个资源模板**：`novelai_prompt_writer` /
  `novelai_image_workflow` 提供提示词与工具编排范本；`novelai://models`、
  `novelai://samplers`、`novelai://defaults`、`novelai://outputs/{name}`
  暴露模型与采样器词表、当前默认值，并可回读已生成的 PNG。
- **三个智能体技能**（`novelai-cli`、`novelai-mcp-tools`、
  `novelai-workflows`），按 CLI / MCP Tools / Workflows 分组，一条
  `npx skills add` 命令即可安装。
- **同步 `typer` CLI**：六个子命令，用于在 MCP 宿主之外编写脚本。
- **双传输**：stdio（本地 Agent）+ HTTP（远程 / 多客户端），HTTP 支持可选
  Bearer Token（`MCP_AUTH_TOKEN`）。
- **路由与审计默认开启**：每次调用都会获得按路由划分的输出目录、按路由命名的 logger，
  以及 append-only 的 JSONL 审计流水（prompt 与凭证绝不落原文）。客户端发送
  `X-MCP-Insiders: false` 即可回到扁平、无审计的行为；运维侧也可全局关闭。详见
  [内测头、路由与审计][insiders-docs]。
- **结构化结果**：枚举校验的工具 schema、MCP 工具注解、预期失败统一抛 `ToolError`。
- **图像双返回**：base64 `Image` 内容块（Agent 能“看到”图）**同时** 保存 PNG 到磁盘
  （返回路径）。
- **单体仓库**：uv workspace（Python）+ pnpm workspace（Node 工具链）由 Turbo 编排；
  MIT 许可，Docker 就绪，GitHub Pages 文档。

## 快速开始

不需要克隆任何东西。`uvx` 会直接运行已发布包，并固定受支持的 Python。

### 1. 用 uvx 运行

```bash
uvx -p 3.14 novelai-image-mcp@latest serve
```

无需 clone、无需虚拟环境、无需构建。如果找不到 `uvx`，请先安装
[uv](https://docs.astral.sh/uv/)。

### 2. 加入你的 MCP host

Claude Desktop 的 `claude_desktop_config.json`（Cline、Cursor、Continue、
Windsurf、Codex CLI 的片段见[接入 Agent](#接入-agent)）：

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

### 3. 或持久安装

```bash
pip install novelai-image-mcp
export NOVELAI_TOKEN=pst-...
novelai-image-mcp serve
```

### 从源码安装（贡献者）

只有修改代码、运行测试或构建文档时才需要：

```bash
# 1. Clone
git clone https://github.com/xinvxueyuan/NovelAI-Image-MCP.git
cd NovelAI-Image-MCP

# 2. Sync the uv workspace with a supported interpreter (choose one)
uv sync --python 3.13   # minimum supported
# uv sync --python 3.14 # latest supported

# 3. Configure credentials
cp .env.example .env
#   set NOVELAI_TOKEN=...  (preferred)
#   or  NOVELAI_USERNAME + NOVELAI_PASSWORD

# 4. Run (stdio — for local agents)
uv run python -m novelai_image_mcp serve

# 5. Or over HTTP
MCP_TRANSPORT=http uv run python -m novelai_image_mcp serve
#   → http://127.0.0.1:8000/mcp
```

### 可选：智能体技能

```bash
npx skills add --yes --global xinvxueyuan/novelai-image-mcp
```

`--yes` 跳过交互式选择；`--global` 安装到 `~/.agents/skills/`，
本机所有项目都能用。去掉 `--global` 则安装到当前项目的 `.agents/skills/`。
各技能覆盖的内容见[智能体技能](#智能体技能)。

### 可选：Node 工具链（贡献者）

若要参与贡献，请通过 pnpm 安装横切 Node 工具链（turbo、husky、markdownlint）：

```bash
corepack enable pnpm      # one-time
pnpm install --frozen-lockfile
```

该步骤会挂载 husky 的 pre-commit / commit-msg 钩子，并提供 `turbo` /
`markdownlint-cli2`。MCP 服务端 **不依赖** 任何 Node 运行时——此步骤仅面向贡献者。

## 接入 Agent

MCP 服务端在 `mcpServers` 下支持两种传输（stdio + http）：

### stdio（本地 Agent —— Claude Desktop / Cline）

`claude_desktop_config.json`：

```json
{
  "mcpServers": {
    "novelai-image": {
      "command": "uvx",
      "args": ["-p", "3.14", "novelai-image-mcp@latest", "serve"],
      "env": {
        "NOVELAI_TOKEN": "${input:novelai_token}"
      }
    }
  }
}
```

请在宿主 `env` 块中设置 `NOVELAI_TOKEN`（或 `NOVELAI_USERNAME` +
`NOVELAI_PASSWORD`）；`uvx` 通过 `-p 3.14` 固定解释器。

#### 备选：源码检出（开发）

仅用于本地工作副本。让宿主指向源码目录而不是 `uvx`：

```json
{
  "mcpServers": {
    "novelai-image": {
      "type": "stdio",
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/path/to/NovelAI-Image-MCP",
        "python",
        "-m",
        "novelai_image_mcp",
        "serve"
      ],
      "env": { "NOVELAI_TOKEN": "pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" }
    }
  }
}
```

### http（远程 / Docker 部署）

执行 `docker compose up --build` 后（服务端监听 `http://HOST:8000/mcp`）：

```json
{
  "mcpServers": {
    "novelai-image-http": {
      "type": "http",
      "url": "http://127.0.0.1:8000/mcp",
      "headers": {
        "Authorization": "Bearer pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
      }
    }
  }
}
```

将 `http://127.0.0.1:8000/mcp` 替换为自部署的端点（例如
`https://mcp.example.com/mcp`，前置 TLS 终止的反向代理）。若宿主支持密钥
引用（Claude Desktop、Cline 等通过各自的密钥管理 UI 暴露），可将字面量
token 占位符替换为宿主定义的密钥引用。

### 标准 FastMCP 入口

仓库自带 [`fastmcp.json`](../../fastmcp.json)（source 指向
`apps/server/mcp_server.py`），因此也可以直接使用 FastMCP 官方命令
（在仓库根执行，先 `uv sync`）：

```bash
uv run fastmcp run fastmcp.json                     # stdio server
uv run fastmcp inspect                              # list tools/prompts/resources
uv run --directory apps/server fastmcp dev inspector mcp_server.py   # Inspector
```

`fastmcp.json` 有意不写 `environment` 块：workspace 虚拟环境里已安装本包，
写了反而会让 FastMCP 每次额外建一个临时环境。

## CLI（同步，用于脚本）

CLI 提供六个子命令：`serve`、`generate`、`upscale`、`director`、
`annotate`、`info`。

```bash
# Run the MCP server (stdio by default; -t http for the HTTP transport)
novelai-image-mcp serve

# Text-to-image — prints one absolute PNG path per generated image
novelai-image-mcp generate --prompt "a cat, masterpiece" --width 832 --height 1216

# 4x upscale (V5 model only)
novelai-image-mcp upscale --image ./in.png --factor 4

# Director tools: lineart | sketch | bg-removal | declutter | colorize | emotion
novelai-image-mcp director lineart ./photo.png --defry 5

# ControlNet annotation: hed | midas | fake_scribble | mlsd | uniformer
novelai-image-mcp annotate ./photo.png --model hed

# Subscription / Anlas balance
novelai-image-mcp info

novelai-image-mcp --help
```

安装方式：`pip install novelai-image-mcp`；临时运行：
`uvx -p 3.14 novelai-image-mcp@latest <command>`；在单体仓库内：
`uv run --directory apps/server novelai-image-mcp <command>`。
每个产图命令都会把 PNG 保存到 `NOVELAI_OUTPUT_DIR`（默认 `outputs`）
并打印其路径；`-o` / `--output-dir` 可只对本次调用覆盖目录。完整参数列表见
[`novelai-cli` 技能][skills-docs]。

## 智能体技能

`skills/` 下有三个 [skills.sh][skills-site] 技能包，教 AI 智能体
（Claude Code、Codex、GitHub Copilot、Cursor 等）驱动 CLI 与 MCP 工具，
无需把文档粘进对话。

```bash
npx skills add --yes --global xinvxueyuan/novelai-image-mcp
```

```mermaid
graph TD
    Q{How will you drive NovelAI?}
    Q -->|"Interactive session with an MCP host"| MCP["MCP tools<br/>11 tools over stdio / http"]
    Q -->|"Shell script, CI job, one-off command"| CLI["CLI<br/>novelai-image-mcp generate ..."]
    Q -->|"Let an agent pick the right one"| SK["Agent skills<br/>novelai-cli / novelai-mcp-tools / novelai-workflows"]
    SK --> MCP
    SK --> CLI
```

| 技能 | 分组 | 内容 |
|---|---|---|
| `novelai-cli` | CLI | 用于 Shell 脚本的 Typer CLI 命令（serve、generate、upscale、director、annotate、info） |
| `novelai-mcp-tools` | MCP Tools | 11 个 MCP 工具：模型选择、参数、返回结构与 Anlas 消耗 |
| `novelai-workflows` | Workflows | 多步骤创作流程（文生图→放大、标注→图生图、Director 编辑） |

技能与 CLI/MCP 工具互为补充，不是二选一：三个都装上，智能体会按任务挑合适的方式。
每个技能只指向另外两个，不重复它们的内容。分组说明与入口对比表见
[智能体技能文档][skills-docs]。

## 仓库结构

这是一个 **uv + pnpm 单体仓库**：

```text
NovelAI-Image-MCP/
├── apps/
│   ├── server/                 # MCP server (the installable PyPI package)
│   │   ├── src/novelai_image_mcp/   # 11 MCP tools + NovelAI HTTP client
│   │   ├── tests/
│   │   ├── docker/              # smoke-test entrypoint
│   │   ├── Dockerfile           # built with repo root as context
│   │   └── pyproject.toml       # ruff / pyright / pytest config
│   └── docs/                    # Sphinx documentation site
│       ├── source/              # MyST Markdown + conf.py
│       ├── Makefile
│       └── pyproject.toml
├── skills/                      # skills.sh packages (novelai-cli, ...)
├── skills.sh.json               # skill groupings for skills.sh
├── .github/                     # workflows, CODEOWNERS, issue templates
├── pyproject.toml               # uv workspace root (virtual)
├── uv.lock                      # single shared lockfile
├── pnpm-workspace.yaml          # pnpm workspace declaration
├── pnpm-lock.yaml               # Node toolchain lockfile
├── turbo.json                   # cross-workspace task graph
├── package.json                 # root scripts + dev toolchain
└── docker-compose.yml           # local container orchestration
```

完整开发指南见 [`CONTRIBUTING.md`][contributing]，文档源码见
[`apps/docs/source/`][docs-source]。

## 工具列表

| 工具 | 说明 |
|---|---|
| `generate_image` | 文生图（V3 / V4 / V4.5 / V5 模型，角色提示；Vibe 仅 V4/V4.5） |
| `image_to_image` | 图生图（strength / noise） |
| `inpaint` | 局部重绘（需 inpaint 模型 + mask） |
| `upscale_image` | 4× 放大（V5 模型） |
| `director_tool` | 线稿 / 草图 / 去背景 / 去杂物 / 上色 / 表情 |
| `annotate_image` | ControlNet 标注（hed, midas, scribble, mlsd, uniformer） |
| `suggest_tags` | 标签建议 |
| `encode_vibe` | 将参考图编码为 vibe token |
| `get_subscription` | 账户订阅 + Anlas 余额 |
| `get_user_data` | 账户信息 |
| `estimate_anlas_cost` | 估算生图 Anlas 消耗（不调用 API） |

工具参数与示例见文档站
[工具参考][tools-docs]。

## 配置

全部通过环境变量配置（见 `.env.example`）。关键项：

| 变量 | 默认值 | 说明 |
|---|---|---|
| `NOVELAI_TOKEN` | — | 持久 API token（推荐认证方式） |
| `NOVELAI_USERNAME` / `NOVELAI_PASSWORD` | — | access-key 登录（argon2id） |
| `NOVELAI_OUTPUT_DIR` | `outputs` | 生成 PNG 的保存目录 |
| `NOVELAI_DEFAULT_MODEL` | `nai-diffusion-4-5-full` | 工具调用未指定模型时使用的模型 id |
| `NOVELAI_DEFAULT_WIDTH` / `NOVELAI_DEFAULT_HEIGHT` | `832` / `1216` | 默认图像尺寸 |
| `NOVELAI_DEFAULT_STEPS` | `28` | 默认采样步数（1–50） |
| `NOVELAI_DEFAULT_SCALE` | `5.0` | 默认 CFG scale（≤20） |
| `NOVELAI_DEFAULT_SAMPLER` | `k_euler_ancestral` | 默认采样器 |
| `NOVELAI_UPSCALE_MODEL` | `nai-diffusion-5-full` | 独立 4× 放大器使用的模型（仅 V5 系列） |
| `NOVELAI_TIMEOUT` | `120` | HTTP 超时（秒） |
| `NOVELAI_IMAGE_BASE_URL` | `https://image.novelai.net` | 生成与账户端点的统一 API 主机 |
| `NOVELAI_LEGACY_IMAGE_BASE_URL` | `https://api.novelai.net` | Primary API 主机；仅 `/ai/annotate-image` 仍在使用 |
| `MCP_TRANSPORT` | `stdio` | `stdio` 或 `http`（`streamable-http` 为兼容别名） |
| `MCP_HOST` / `MCP_PORT` / `MCP_PATH` | `127.0.0.1` / `8000` / `/mcp` | HTTP 传输用 |
| `MCP_AUTH_TOKEN` | — | 设置后 HTTP 传输要求 `Authorization: Bearer <token>` |
| `MCP_ROUTE_TOKENS` | — | JSON `{"<route>": "<token>"}`，按路由绑定的 Bearer Token（路由不匹配返回 401） |
| `MCP_INSIDERS_HEADER` | `X-MCP-Insiders` | 客户端 opt-in 用的头名（仅 HTTP） |
| `MCP_MODEL_HEADERS` / `MCP_AGENT_HEADERS` / `MCP_CLIENT_HEADERS` | see below | JSON 列表，路由候选头，首个非空者生效 |
| `MCP_INSIDERS_DISABLED_FEATURES` | `[]` | 运维侧强制关闭开关（JSON 列表），优先级高于客户端 |
| `MCP_ROUTE_SCOPED_OUTPUT` | `true` | 路由生效时把图像写到 `<output>/<route>/` |
| `MCP_AUDIT_LOG_PATH` | `<output>/audit.jsonl` | append-only JSONL 审计流水 |
| `MCP_LOG_LEVEL` | — | `DEBUG`/`INFO`/`WARNING`/`ERROR`/`CRITICAL` |

list / dict 类型的配置按 **JSON** 读取：`MCP_MODEL_HEADERS='["X-MCP-Model"]'` 可用，
写成 `A,B` 会报配置错误，空值也不是合法 JSON。

路由候选头的默认值（JSON 列表，首个非空头生效）：

- `MCP_MODEL_HEADERS` —— `["X-MCP-Model", "X-MCP-Model-Name"]`
- `MCP_AGENT_HEADERS` —— `["X-MCP-Agent-ID", "X-MCP-Agent", "X-MCP-Agent-Source"]`
- `MCP_CLIENT_HEADERS` —— `["X-MCP-Client", "X-MCP-Client-Session-Id"]`

### 内测头与路由

路由**默认开启**。客户端声明该请求属于哪条路由、哪个模型、哪个 Agent 与哪个会话：

```text
X-MCP-Agent-ID: team-a
X-MCP-Model: nai-diffusion-5-full
```

服务端随后把该请求的图像写到 `<NOVELAI_OUTPUT_DIR>/team-a/`，向
`novelai_image_mcp.audit.team-a` logger 输出一行，并向审计 JSONL 追加一条记录
（记录只保留 prompt 的长度与截断的 SHA-256，绝不保留 prompt 原文，也绝不写入凭证头或
图像载荷）。未声明路由的请求会归属到 MCP 客户端自报的名称。

发送 `X-MCP-Insiders: false` 可关闭整个面 —— 扁平输出目录、不写审计文件、
`director_tool` 的 `emotion` / `emotion_level` 抛 `ToolError`；只想关闭路由则用
`model-routing=false`。运维侧可用
`MCP_INSIDERS_DISABLED_FEATURES='["model-routing"]'` 强制相同效果。路由头由客户端提供、
可以伪造，因此依赖其内容前请置于可信网关之后。

完整契约：[内测头、路由与审计][insiders-docs]。

NovelAI API 文档：[image.novelai.net/docs][nai-docs]

## 开发

本项目为 uv + pnpm 单体仓库，由 Turbo 编排。完整设置见
[`CONTRIBUTING.md`][contributing]，简版如下：

```bash
uv sync                              # Python workspace (server + docs + dev)
pnpm install --frozen-lockfile       # Node toolchain (turbo + husky + markdownlint)

pnpm check                           # lint + typecheck + test (all workspaces)
pnpm docs:build                       # build the docs site
pnpm server:serve                     # run the MCP server
pnpm docs:serve                       # sphinx-autobuild with live reload
```

单成员命令（通过 uv）：

```bash
uv run --directory apps/server ruff check src tests    # lint
uv run --directory apps/server -m pyright              # typecheck
uv run --directory apps/server -m pytest               # tests
```

### Docker

```bash
docker compose up --build      # builds and runs the server (HTTP transport)
```

Dockerfile 位于 [`apps/server/Dockerfile`][dockerfile]，但构建上下文为
仓库根目录（这样 uv 能解析 workspace 图）。详见
[`docker-compose.yml`][docker-compose]。

## 文档

Sphinx 文档站点使用 Furo + MyST Markdown 构建，每次推送到 `main` 时自动部署到
GitHub Pages：

- **在线站点**：[xinvxueyuan.github.io/NovelAI-Image-MCP][docs]
- **源码**：[`apps/docs/source/`][docs-source]
- **本地构建**：`pnpm docs:serve`

## 许可证

MIT —— 见 [LICENSE][license]。逐文件 SPDX 标注见
[REUSE.toml][reuse-toml]。提交即表示你同意
[Developer Certificate of Origin][dco]（`commit-msg`
钩子会自动添加 `Signed-off-by`）。

## 链接

[ci-badge]: https://github.com/xinvxueyuan/NovelAI-Image-MCP/actions/workflows/ci.yml/badge.svg
[ci-workflow]: https://github.com/xinvxueyuan/NovelAI-Image-MCP/actions/workflows/ci.yml
[docs-badge]: https://github.com/xinvxueyuan/NovelAI-Image-MCP/actions/workflows/docs.yml/badge.svg
[mit-badge]: https://img.shields.io/badge/License-MIT-blue.svg
[python-badge]: https://img.shields.io/badge/python-3.13%20%7C%203.14-blue.svg
[uv-badge]: https://img.shields.io/badge/uv-managed-261230.svg
[reuse-badge]: https://api.reuse.software/badge/github.com/xinvxueyuan/NovelAI-Image-MCP
[deepwiki-badge]: https://img.shields.io/badge/DeepWiki-Ask%20DeepWiki-blue
[skills-badge]: https://www.skills.sh/b/xinvxueyuan/novelai-image-mcp
[product-hunt-badge]: https://api.producthunt.com/widgets/embed-image/v1/featured.svg?post_id=1206099&theme=light&t=1784973837616
[lifto-badge]: https://liftoapp.com/badges/featured-light.svg

[docs]: https://xinvxueyuan.github.io/NovelAI-Image-MCP/
[quickstart-docs]: https://xinvxueyuan.github.io/NovelAI-Image-MCP/quickstart.html#uvx
[reuse]: https://api.reuse.software/info/github.com/xinvxueyuan/NovelAI-Image-MCP
[python]: https://www.python.org/downloads/
[uv]: https://docs.astral.sh/uv/
[deepwiki]: https://deepwiki.com/xinvxueyuan/NovelAI-Image-MCP
[skills-sh]: https://www.skills.sh/xinvxueyuan/novelai-image-mcp
[product-hunt]: https://www.producthunt.com/products/novelai-image-mcp?embed=true&utm_source=badge-featured&utm_medium=badge&utm_campaign=badge-novelai-image-mcp
[lifto]: https://liftoapp.com/product/novelai-image-mcp
[mcp]: https://modelcontextprotocol.io/
[contributing]: ../../CONTRIBUTING.md
[docs-source]: ../../apps/docs/source/
[skills-site]: https://www.skills.sh
[skills-docs]: https://xinvxueyuan.github.io/NovelAI-Image-MCP/skills.html
[tools-docs]: https://xinvxueyuan.github.io/NovelAI-Image-MCP/tools/index.html
[insiders-docs]: https://xinvxueyuan.github.io/NovelAI-Image-MCP/development/insiders-and-routing.html
[nai-docs]: https://image.novelai.net/docs/index.html
[dockerfile]: ../../apps/server/Dockerfile
[docker-compose]: ../../docker-compose.yml
[license]: ../../LICENSE
[reuse-toml]: ../../REUSE.toml
[dco]: https://developercertificate.org/

<!-- mcp-name: io.github.xinvxueyuan/novelai-image-mcp -->
