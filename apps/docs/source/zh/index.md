# NovelAI Image MCP

```{image} ../_static/logo.svg
:alt: NovelAI Image MCP
:width: 120px
:align: center
```

**让你的 AI 智能体直接生成 NovelAI 图像 —— 无需克隆仓库。**

NovelAI Image MCP 把 txt2img、img2img、局部重绘、放大、Director 工具、
ControlNet 标注、标签建议、Vibe 编码与账户查询暴露为标准 MCP 工具。
既可以在本地通过 stdio 运行，也可以远程通过 streamable HTTP 提供服务。

## 用 uvx 开始

```bash
uvx -p 3.14 novelai-image-mcp@latest serve
```

无需 clone、无需虚拟环境、无需构建。`uvx` 会下载已发布包、固定 Python 3.14，
并启动 stdio 服务器。设置 `NOVELAI_TOKEN`，把命令加入你的 MCP host，
智能体就能生成图像。

- [**快速开始（2 分钟）**](quickstart.md) —— uvx、token、host 配置、第一张图
- [Agent host 配置](transports/agent-hosts.md) —— Claude Desktop、Cline、Cursor、Continue、Windsurf、Codex CLI
- [CLI 参考](tools/index.md) —— 在 shell 中调用同一套工具

## 选择你的路径

| 我想要…… | 从这里开始 | 需要准备 |
|---|---|---|
| 2 分钟内用起来 | [快速开始](quickstart.md) | `uv` + NovelAI token |
| 持久安装 | [安装选项](installation.md) | `uv` 或 `pip` |
| 接入我的 agent host | [Agent hosts](transports/agent-hosts.md) | `uvx` |
| 远程部署或 Docker | [HTTP 传输](transports/http.md) | Docker 或一台主机 |
| 开发或贡献代码 | [开发](development/index.md) | Git + Python 3.13/3.14 |

## 它能做什么

- **11 个 MCP 工具**，覆盖 NovelAI 图像 API：生成、图生图、局部重绘、放大、
  Director、标注、标签、Vibe、账户。
- **两种传输方式**：本地智能体用 stdio，远程 / 多客户端用 streamable HTTP。
- **智能体看得到图像**：返回 base64 `Image` 内容块，同时把 PNG 保存到磁盘。
- **异步工具 + 同步 CLI**：既可以从 MCP host 调用，也可以在 shell 脚本里使用。
- **Agent 技能**：可选的 [skills.sh](https://www.skills.sh) 包，教会编码智能体 CLI 与工具参数。

## 文档

```{toctree}
:maxdepth: 2
:caption: 从这里开始
:hidden:

quickstart
```

```{toctree}
:maxdepth: 2
:caption: 安装与配置
:hidden:

installation
configuration
```

```{toctree}
:maxdepth: 2
:caption: 使用
:hidden:

tools/index
tutorials/index
transports/index
skills
```

```{toctree}
:maxdepth: 1
:caption: 开发
:hidden:

development/index
```

```{toctree}
:maxdepth: 1
:caption: API 参考
:hidden:

api/index
```

```{toctree}
:maxdepth: 1
:caption: 关于
:hidden:

about/license
about/changelog
about/tool-validation
```

## 项目链接

- **源码**: <https://github.com/xinvxueyuan/NovelAI-Image-MCP>
- **Issues**: <https://github.com/xinvxueyuan/NovelAI-Image-MCP/issues>
- **License**: [MIT](about/license.md)
- **Changelog**: [Keep a Changelog](about/changelog.md)
- **NovelAI API 文档**: <https://image.novelai.net/docs/index.html>
