# stdio 传输

默认且最常用的传输方式。服务器从 stdin 读取 JSON-RPC 消息，并把响应写到
stdout。适合与本地 MCP host（Claude Desktop、Cline、自定义智能体）紧密集成。

stdio **不需要**源码检出。`uvx` 会直接运行已发布包。

## 运行

```bash
uvx -p 3.14 novelai-image-mcp@latest serve
# 或显式指定：
MCP_TRANSPORT=stdio uvx -p 3.14 novelai-image-mcp@latest serve
```

服务器以前台进程运行。按 `Ctrl+C` 退出。

## Agent 配置

### Claude Desktop

编辑 `claude_desktop_config.json`：

- **macOS**：`~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**：`%APPDATA%\Claude\claude_desktop_config.json`
- **Linux**：`~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "novelai-image": {
      "command": "uvx",
      "args": ["-p", "3.14", "novelai-image-mcp@latest", "serve"],
      "env": { "NOVELAI_TOKEN": "${input:novelai_token}" }
    }
  }
}
```

`${input:novelai_token}` 会解析为 host 管理的秘密。一次性测试时，也可以直接
内联字面量 token（`"pst-..."`）。

重启 Claude Desktop。你会看到一个名为 `novelai-image`、带有 11 个工具的
MCP 服务器。

### Cline（VS Code）

添加到 `cline_mcp_settings.json`：

```json
{
  "mcpServers": {
    "novelai-image": {
      "type": "stdio",
      "command": "uvx",
      "args": ["-p", "3.14", "novelai-image-mcp@latest", "serve"],
      "env": { "NOVELAI_TOKEN": "pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" },
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

### 自定义 Python 智能体

```python
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params = StdioServerParameters(
        command="uvx",
        args=["-p", "3.14", "novelai-image-mcp@latest", "serve"],
        env={"NOVELAI_TOKEN": "pst-..."},
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print([t.name for t in tools])

asyncio.run(main())
```

### 源码检出（开发）

只有在你修改服务器代码时才需要。让 host 指向源码目录而不是 `uvx`：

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

## 为什么用 stdio？

- **没有网络开销** —— 没有 TCP 握手，也没有 HTTP 分帧。
- **没有端口冲突** —— 服务器不绑定任何端口。
- **进程生命周期自动管理** —— 智能体拥有该进程；智能体退出，服务器也退出。
- **stdin/stdout** 在所有 MCP SDK 中都受支持。

## 限制

- **只支持单客户端。** 两个智能体不能共享同一个 stdio 服务器。
- **服务器的 stderr 会被智能体捕获**为日志。诊断信息请使用 `logging`
  （配置到 stderr）；不要向 stdout 打印任何内容（会破坏 JSON-RPC 流）。

## 日志

MCP 运行时会把所有日志写到 **stderr**。想在另一个终端查看：

```bash
uvx -p 3.14 novelai-image-mcp@latest serve 2>server.log
```

要把日志转发给智能体（例如 Claude Desktop 的 “MCP logs” 面板），请按 MCP SDK
文档配置运行时的 logging handler。

## 另见

- [streamable-http 传输](http.md)
- [配置](../configuration.md)
- [快速开始](../quickstart.md)
