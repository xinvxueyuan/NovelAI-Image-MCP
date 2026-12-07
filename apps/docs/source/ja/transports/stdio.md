# stdio トランスポート

既定かつ最も一般的なトランスポートです。サーバーは stdin から JSON-RPC
メッセージを読み、stdout に応答を書き込みます。ローカルの MCP host
（Claude Desktop、Cline、カスタムエージェント）との密結合に向いています。

stdio にソースチェックアウトは**不要**です。`uvx` が公開パッケージを直接
実行します。

## 実行

```bash
uvx -p 3.14 novelai-image-mcp@latest serve
# 明示する場合：
MCP_TRANSPORT=stdio uvx -p 3.14 novelai-image-mcp@latest serve
```

サーバーはフォアグラウンドで動作します。`Ctrl+C` で終了します。

## エージェント設定

### Claude Desktop

`claude_desktop_config.json` を編集します：

- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`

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

`${input:novelai_token}` は host が管理するシークレットに解決されます。
一時的なテストでは、リテラルの token（`"pst-..."`）を直接書いても構いません。

Claude Desktop を再起動すると、11 個のツールを持つ `novelai-image` MCP
サーバーが登録されます。

### Cline（VS Code）

`cline_mcp_settings.json` に追加します：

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

### カスタム Python エージェント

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

### ソースチェックアウト（開発）

サーバーを編集する場合だけ使います。host を `uvx` ではなくチェックアウトに
向けます：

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

## なぜ stdio か

- **ネットワークオーバーヘッドなし** — TCP ハンドシェイクも HTTP フレーミングも
  ありません。
- **ポート競合なし** — サーバーは何もバインドしません。
- **プロセスライフサイクルが自動** — エージェントがプロセスを所有し、
  エージェントが終了するとサーバーも終了します。
- **stdin/stdout** はすべての MCP SDK でサポートされています。

## 制限

- **単一クライアントのみ。** 2 つのエージェントが 1 つの stdio サーバーを
  共有することはできません。
- **サーバーの stderr はエージェントにログとして捕捉されます。** 診断には
  `logging`（stderr 向け）を使い、stdout には絶対に出力しないでください
  （JSON-RPC ストリームが壊れます）。

## ログ

MCP ランタイムはすべてのログを **stderr** に書きます。別のターミナルで見るには：

```bash
uvx -p 3.14 novelai-image-mcp@latest serve 2>server.log
```

ログをエージェント（Claude Desktop の "MCP logs" パネルなど）に転送するには、
MCP SDK のドキュメントに従ってランタイムの logging handler を設定してください。

## 関連

- [streamable-http トランスポート](http.md)
- [設定](../configuration.md)
- [クイックスタート](../quickstart.md)
