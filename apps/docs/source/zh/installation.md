# 安装选项

NovelAI Image MCP 需要 Python 3.13 或 3.14。使用它**不需要**克隆本仓库；
从下面选择最轻量的方式即可。源码检出只面向贡献者。

## 第 0 步：安装 uv

`uvx` 与 `uv tool` 都随 [uv](https://docs.astral.sh/uv/) 提供。安装一次：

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

验证安装：

```bash
uv --version
```

## 第 1 步：设置 NovelAI token

在 <https://novelai.net> → **账户** → **API** 创建持久 API token，然后导出到
shell（或放进 MCP host 的 `env` 块）：

```bash
export NOVELAI_TOKEN=pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

```powershell
$env:NOVELAI_TOKEN = "pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

也可以使用 `NOVELAI_USERNAME` + `NOVELAI_PASSWORD`。在设置任一凭据之前，
下面的所有命令都会以凭据错误退出。

## 方案 A：uvx（无需安装，推荐）

最适合首次使用和 MCP host。`uvx` 会按需下载并缓存已发布包，`-p 3.14` 固定受支持
的解释器。

```bash
uvx -p 3.14 novelai-image-mcp@latest info    # 验证凭据
uvx -p 3.14 novelai-image-mcp@latest serve   # 启动服务器
```

MCP host 配置中使用同一条命令：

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

## 方案 B：持久安装

用 `uv tool` 安装一次 console script：

```bash
uv tool install --python 3.14 novelai-image-mcp
novelai-image-mcp info
novelai-image-mcp serve
```

或用 Python 3.13 / 3.14 执行 `pip`（包要求 `>=3.13,<3.15`；
`python3.12 -m pip install` 与 `python3.15 -m pip install` 会被拒绝）：

```bash
python3.14 -m pip install novelai-image-mcp
```

之后不需要 `uvx`，直接运行 `novelai-image-mcp`。

## 方案 C：Docker

Docker 路径需要仓库检出，因为构建上下文与 `docker-compose.yml` 都在仓库根目录。

```bash
git clone https://github.com/xinvxueyuan/NovelAI-Image-MCP.git
cd NovelAI-Image-MCP
cp .env.example .env        # 在 .env 中设置 NOVELAI_TOKEN
docker compose up --build
```

镜像基于 [`apps/server/Dockerfile`](https://github.com/xinvxueyuan/NovelAI-Image-MCP/blob/main/apps/server/Dockerfile)
构建，默认在 `8000` 端口暴露 streamable-http 传输方式。高级配置见
[传输方式 → streamable-http](transports/http.md)。

## 方案 D：源码检出（贡献者）

只有需要修改代码、运行测试或构建文档时才需要。

```bash
git clone https://github.com/xinvxueyuan/NovelAI-Image-MCP.git
cd NovelAI-Image-MCP
uv sync --python 3.14   # 或 3.13（最低支持版本）
cp .env.example .env    # 在 .env 中设置 NOVELAI_TOKEN
uv run python -m novelai_image_mcp serve
```

这会把服务器运行时、Sphinx 文档工具链和共享开发工具安装到仓库根目录的
`.venv/`。

:::{tip}
如果只想安装运行服务器所需的依赖：

```bash
uv sync --no-dev --all-extras
```
:::

完整贡献流程见 [开发](development/index.md)。

## 验证

```bash
uvx -p 3.14 novelai-image-mcp@latest info
```

如果 `info` 返回包含账户 `tier` 与 Anlas 余额的 JSON，就可以
[生成第一张图像](quickstart.md) 了。

## 后续步骤

- [快速开始](quickstart.md) —— 生成你的第一张图像
- [Agent hosts](transports/agent-hosts.md) —— Claude Desktop、Cline、Cursor、Continue、Windsurf、Codex CLI
- [工具参考](tools/index.md) —— 每一个 MCP 工具
- [传输方式](transports/index.md) —— stdio 与 streamable-http
