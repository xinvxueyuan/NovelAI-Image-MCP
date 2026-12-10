# NovelAI Image MCP

```{image} ../_static/logo.svg
:alt: NovelAI Image MCP
:width: 120px
:align: center
```

**AI エージェントに NovelAI 画像生成を — リポジトリを clone せずに。**

NovelAI Image MCP は、txt2img、img2img、インペイント、アップスケール、
Director ツール、ControlNet アノテーション、タグ提案、Vibe エンコード、
アカウント照会を標準 MCP ツールとして公開します。ローカルでは stdio、
リモートでは streamable HTTP で実行できます。

## uvx で始める

```bash
uvx -p 3.14 novelai-image-mcp@latest serve
```

clone も仮想環境もビルドも不要です。`uvx` が公開パッケージをダウンロードし、
Python 3.14 を固定して stdio サーバーを起動します。`NOVELAI_TOKEN` を設定し、
コマンドを MCP host に追加すれば、エージェントが画像を生成できます。

- [**クイックスタート（2 分）**](quickstart.md) — uvx、token、host 設定、最初の画像
- [Agent host 設定](transports/agent-hosts.md) — Claude Desktop、Cline、Cursor、Continue、Windsurf、Codex CLI
- [CLI リファレンス](tools/index.md) — 同じツールをシェルから実行

## 目的別の入口

| やりたいこと | ここから | 必要なもの |
|---|---|---|
| 2 分で使い始める | [クイックスタート](quickstart.md) | `uv` + NovelAI token |
| 常設インストール | [インストールオプション](installation.md) | `uv` または `pip` |
| agent host に接続 | [Agent hosts](transports/agent-hosts.md) | `uvx` |
| リモート / Docker で運用 | [HTTP トランスポート](transports/http.md) | Docker またはホスト |
| 開発・コントリビュート | [開発](development/index.md) | Git + Python 3.13/3.14 |

## できること

- **11 個の MCP ツール** — NovelAI 画像 API の生成、img2img、インペイント、
  アップスケール、Director、アノテーション、タグ、Vibe、アカウント。
- **2 種類のトランスポート** — ローカルエージェント向け stdio と、
  リモート / マルチクライアント向け streamable HTTP。
- **エージェントが画像を認識** — base64 `Image` コンテンツブロックと、
  ディスクに保存された PNG の両方を返します。
- **非同期ツール + 同期 CLI** — MCP host からもシェルスクリプトからも利用可能。
- **エージェントスキル** — コーディングエージェントに CLI とツールパラメータを
  教える任意の [skills.sh](https://www.skills.sh) パッケージ。

## ドキュメント

```{toctree}
:maxdepth: 2
:caption: はじめに
:hidden:

quickstart
```

```{toctree}
:maxdepth: 2
:caption: インストールと設定
:hidden:

installation
configuration
```

```{toctree}
:maxdepth: 2
:caption: 使う
:hidden:

tools/index
tutorials/index
transports/index
skills
```

```{toctree}
:maxdepth: 1
:caption: 開発
:hidden:

development/index
```

```{toctree}
:maxdepth: 1
:caption: API リファレンス
:hidden:

api/index
```

```{toctree}
:maxdepth: 1
:caption: について
:hidden:

about/license
about/changelog
about/tool-validation
```

## プロジェクトリンク

- **ソース**: <https://github.com/xinvxueyuan/NovelAI-Image-MCP>
- **Issues**: <https://github.com/xinvxueyuan/NovelAI-Image-MCP/issues>
- **License**: [MIT](about/license.md)
- **Changelog**: [Keep a Changelog](about/changelog.md)
- **NovelAI API ドキュメント**: <https://image.novelai.net/docs/index.html>
