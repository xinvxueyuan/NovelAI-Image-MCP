# インストールオプション

NovelAI Image MCP には Python 3.13 または 3.14 が必要です。リポジトリを
clone する必要は**ありません**。以下から最も軽い方法を選んでください。
ソースチェックアウトはコントリビューター専用です。

## ステップ 0: uv をインストールする

`uvx` と `uv tool` は [uv](https://docs.astral.sh/uv/) に同梱されています。
一度だけインストールします：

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

インストールを確認：

```bash
uv --version
```

## ステップ 1: NovelAI token を設定する

<https://novelai.net> → **アカウント** → **API** で永続 API token を作成し、
シェルにエクスポートします（または MCP host の `env` ブロックに入れます）：

```bash
export NOVELAI_TOKEN=pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

```powershell
$env:NOVELAI_TOKEN = "pst-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

`NOVELAI_USERNAME` + `NOVELAI_PASSWORD` も使えます。どちらの認証情報もない場合、
以下のコマンドはすべて認証情報エラーで終了します。

## オプション A：uvx（インストール不要、推奨）

初めて使う人と MCP host に最適です。`uvx` は公開パッケージを必要時に
ダウンロードしてキャッシュし、`-p 3.14` で対応インタープリターを固定します。

```bash
uvx -p 3.14 novelai-image-mcp@latest info    # 認証情報を検証
uvx -p 3.14 novelai-image-mcp@latest serve   # サーバーを起動
```

MCP host の設定でも同じコマンドを使います：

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

## オプション B：常設インストール

`uv tool` で console script を一度だけインストールします：

```bash
uv tool install --python 3.14 novelai-image-mcp
novelai-image-mcp info
novelai-image-mcp serve
```

または Python 3.13 / 3.14 で `pip` を使います（パッケージは
`>=3.13,<3.15` を要求するため、`python3.12 -m pip install` と
`python3.15 -m pip install` は拒否されます）：

```bash
python3.14 -m pip install novelai-image-mcp
```

以降は `uvx` なしで `novelai-image-mcp` を直接実行できます。

## オプション C：Docker

Docker の方法はリポジトリのチェックアウトが必要です。ビルドコンテキストと
`docker-compose.yml` がリポジトリのルートにあります。

```bash
git clone https://github.com/xinvxueyuan/NovelAI-Image-MCP.git
cd NovelAI-Image-MCP
cp .env.example .env        # .env に NOVELAI_TOKEN を設定
docker compose up --build
```

イメージは [`apps/server/Dockerfile`](https://github.com/xinvxueyuan/NovelAI-Image-MCP/blob/main/apps/server/Dockerfile)
からビルドされ、既定でポート `8000` に streamable-http を公開します。
詳細は [トランスポート → streamable-http](transports/http.md) を参照してください。

## オプション D：ソースチェックアウト（コントリビューター）

コードを変更する、テストを実行する、ドキュメントをビルドする場合だけ必要です。

```bash
git clone https://github.com/xinvxueyuan/NovelAI-Image-MCP.git
cd NovelAI-Image-MCP
uv sync --python 3.14   # または 3.13（最低サポート）
cp .env.example .env    # .env に NOVELAI_TOKEN を設定
uv run python -m novelai_image_mcp serve
```

サーバーランタイム、Sphinx ドキュメントツールチェーン、共有開発ツールが
リポジトリルートの `.venv/` にインストールされます。

:::{tip}
サーバーの実行に必要な依存関係だけをインストールする場合：

```bash
uv sync --no-dev --all-extras
```
:::

コントリビュートの完全な手順は [開発](development/index.md) を参照してください。

## 確認

```bash
uvx -p 3.14 novelai-image-mcp@latest info
```

`info` がアカウントの `tier` と Anlas 残高を含む JSON を返せば、
[最初の画像生成](quickstart.md) に進めます。

## 次のステップ

- [クイックスタート](quickstart.md) — 最初の画像を生成する
- [Agent hosts](transports/agent-hosts.md) — Claude Desktop、Cline、Cursor、Continue、Windsurf、Codex CLI
- [ツールリファレンス](tools/index.md) — すべての MCP ツール
- [トランスポート](transports/index.md) — stdio と streamable-http
