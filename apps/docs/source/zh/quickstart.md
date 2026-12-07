# 快速开始

使用 NovelAI Image MCP 最快的方式是 `uvx`。你**不需要**克隆仓库、创建虚拟环境
或全局安装这个包。

(uvx)=

## 用 uvx 运行（推荐）

```bash
uvx -p 3.14 novelai-image-mcp@latest serve
```

`uvx` 随 [uv](https://docs.astral.sh/uv/) 提供。如果找不到命令，请先
[安装 uv](installation.md)。`-p 3.14` 固定受支持的 Python 版本，
`@latest` 选择最新发布版本。

:::{note}
`serve` 启动 **stdio** 服务器。它从 stdin 读取 MCP JSON-RPC，并把响应写到
stdout，所以通常由 MCP host 启动，而不是直接在终端里运行。想在 shell 里测试，
请使用下面的 CLI 命令。
:::

## 1. 设置 NovelAI token

在 <https://novelai.net> → **账户** → **API** 创建持久 API token，然后在启动
服务器的 shell 中导出：

```bash
export NOVELAI_TOKEN=pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

```powershell
$env:NOVELAI_TOKEN = "pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

如果使用 MCP host，请把 token 放进 host 的 `env` 块（下一步）。

## 2. 把服务器加入 MCP host

Claude Desktop（`claude_desktop_config.json`）：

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

重启 host。你应该会看到一个名为 `novelai-image`、带有 11 个工具的服务器。
让智能体 *“生成一幅狐狸的水彩画”*，观察它调用 `generate_image`。

Cline、Cursor、Continue、Windsurf 与 Codex CLI 的配置见
[Agent hosts](transports/agent-hosts.md)。

## 3. 从 CLI 生成图像

不需要 MCP host —— 直接把同一个包当作一次性 CLI 使用：

```bash
uvx -p 3.14 novelai-image-mcp@latest generate \
  --prompt "a cat sitting on a windowsill, masterpiece, best quality" \
  --width 832 \
  --height 1216
```

CLI 会打印保存的 PNG 路径：

```text
outputs/generate-YYYYMMDD-HHMMSS-NNN.png
```

## 4. 可选：通过 HTTP 提供服务

用于远程客户端或长期运行的服务：

```bash
MCP_TRANSPORT=streamable-http uvx -p 3.14 novelai-image-mcp@latest serve
```

```powershell
$env:MCP_TRANSPORT = "streamable-http"
uvx -p 3.14 novelai-image-mcp@latest serve
```

服务器默认监听 <http://127.0.0.1:8000/mcp>。可通过 `MCP_HOST` / `MCP_PORT` /
`MCP_PATH` 覆盖。认证与部署细节见 [HTTP 传输](transports/http.md)。

## 5. 验证账户

```bash
uvx -p 3.14 novelai-image-mcp@latest info
```

这会返回你的档位与 Anlas 余额，且不会消耗 Anlas。也可以从智能体调用
`get_subscription` MCP 工具。

## 想换一种安装方式？

- **持久 CLI 安装** —— `uv tool install` / `pip install` / Docker：
  [安装选项](installation.md)
- **源码检出** —— clone、修改、测试与贡献：
  [开发](development/index.md)
- **Agent 技能** —— 教会编码智能体 CLI 与工具参数：
  [Agent 技能](skills.md)

## 故障排查

:::{admonition} 找不到 `uvx`
:class: warning

请先安装 uv：[安装 uv](installation.md)。
:::

:::{admonition} 凭据错误
:class: warning

如果你看到：

```text
RuntimeError: NovelAI credentials are not configured: set NOVELAI_TOKEN or
NOVELAI_USERNAME + NOVELAI_PASSWORD (see .env.example).
```

请确认启动 `uvx` 的环境（或 MCP host 的 `env` 块）里设置了以 `pst-` 开头的
`NOVELAI_TOKEN`。`info` 子命令是验证认证且不消耗 Anlas 的最廉价方式。
:::

:::{admonition} 首次运行较慢
:class: tip

首次 `uvx` 会下载包及其依赖，后续运行会复用 uv 缓存。在公司代理后面可以设置
`UV_HTTP_TIMEOUT=300`（秒）。
:::

:::{admonition} 图像未保存
:class: warning

检查 `NOVELAI_OUTPUT_DIR`（默认：`outputs`）。该目录必须可被运行服务器的用户
写入。在 Docker 中目录是 `/app/outputs`，由命名卷 `novelai-outputs` 支持。
:::
