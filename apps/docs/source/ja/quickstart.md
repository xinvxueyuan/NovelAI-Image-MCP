# クイックスタート

NovelAI Image MCP を最も手早く使う方法は `uvx` です。リポジトリの clone、
仮想環境の作成、グローバルインストールは**不要**です。

(uvx)=

## uvx で実行（推奨）

```bash
uvx -p 3.14 novelai-image-mcp@latest serve
```

`uvx` は [uv](https://docs.astral.sh/uv/) に同梱されています。コマンドが
見つからない場合は、先に [uv をインストール](installation.md) して
ください。`-p 3.14` は対応 Python を固定し、`@latest` は最新の公開リリースを
選びます。

:::{note}
`serve` は **stdio** サーバーを起動します。stdin から MCP JSON-RPC を読み、
stdout に応答を書き込むため、通常はターミナルではなく MCP host から起動します。
シェルで試す場合は、以下の CLI コマンドを使ってください。
:::

## 1. NovelAI token を設定する

<https://novelai.net> → **アカウント** → **API** で永続 API token を作成し、
サーバーを起動するシェルでエクスポートします：

```bash
export NOVELAI_TOKEN=pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

```powershell
$env:NOVELAI_TOKEN = "pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

MCP host を使う場合は、host の `env` ブロックに入れてください（次の手順）。

## 2. MCP host にサーバーを追加する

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

host を再起動します。`novelai-image` という 11 個のツールを持つサーバーが
表示されるはずです。エージェントに *「狐の水彩画を生成して」* と頼み、
`generate_image` が呼ばれることを確認してください。

Cline、Cursor、Continue、Windsurf、Codex CLI の設定は
[Agent hosts](transports/agent-hosts.md) を参照してください。

## 3. CLI から画像を生成する

MCP host は不要です。同じパッケージをワンショット CLI として実行します：

```bash
uvx -p 3.14 novelai-image-mcp@latest generate \
  --prompt "a cat sitting on a windowsill, masterpiece, best quality" \
  --width 832 \
  --height 1216
```

CLI は保存した PNG のパスを表示します：

```text
outputs/generate-YYYYMMDD-HHMMSS-NNN.png
```

## 4. 任意：HTTP で提供する

リモートクライアントや常駐サービス向け：

```bash
MCP_TRANSPORT=streamable-http uvx -p 3.14 novelai-image-mcp@latest serve
```

```powershell
$env:MCP_TRANSPORT = "streamable-http"
uvx -p 3.14 novelai-image-mcp@latest serve
```

サーバーは既定で <http://127.0.0.1:8000/mcp> をリッスンします。
`MCP_HOST` / `MCP_PORT` / `MCP_PATH` で上書きできます。認証とデプロイの詳細は
[HTTP トランスポート](transports/http.md) を参照してください。

## 5. アカウントを確認する

```bash
uvx -p 3.14 novelai-image-mcp@latest info
```

Anlas を消費せずに、プランと Anlas 残高を返します。エージェントから
`get_subscription` MCP ツールを呼ぶこともできます。

## 別のインストール方法

- **常設 CLI インストール** — `uv tool install` / `pip install` / Docker：
  [インストールオプション](installation.md)
- **ソースチェックアウト** — clone、編集、テスト、コントリビュート：
  [開発](development/index.md)
- **エージェントスキル** — コーディングエージェントに CLI とツールパラメータを
  教える：[Agent スキル](skills.md)

## トラブルシューティング

:::{admonition} `uvx` が見つからない
:class: warning

先に uv をインストールしてください：[uv をインストール](installation.md)。
:::

:::{admonition} 認証情報エラー
:class: warning

次のエラーが出る場合：

```text
RuntimeError: NovelAI credentials are not configured: set NOVELAI_TOKEN or
NOVELAI_USERNAME + NOVELAI_PASSWORD (see .env.example).
```

`uvx` を起動する環境（または MCP host の `env` ブロック）に、`pst-` で始まる
`NOVELAI_TOKEN` が設定されているか確認してください。`info` サブコマンドは
Anlas を消費せずに認証を確認できる最も安価な方法です。
:::

:::{admonition} 初回実行が遅い
:class: tip

初回の `uvx` はパッケージと依存関係をダウンロードします。2 回目以降は uv の
キャッシュを使います。社内プロキシ環境では `UV_HTTP_TIMEOUT=300`（秒）を
設定してください。
:::

:::{admonition} 画像が保存されない
:class: warning

`NOVELAI_OUTPUT_DIR`（既定：`outputs`）を確認してください。サーバーを実行する
ユーザーが書き込める必要があります。Docker では `/app/outputs` で、名前付き
ボリューム `novelai-outputs` に保存されます。
:::
