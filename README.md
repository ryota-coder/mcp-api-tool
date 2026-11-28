# mcp-api-tool

HTTP の API エンドポイント（メソッドとパス）の書式をチェックする、最小構成の MCP Server です。

## 目的

- MCP Server を自分で作り、Claude Code から呼び出せるようにする流れを一通り体験する
- そのための題材として、「API エンドポイントの書式が正しいか」を判定するツールを 1 つだけ実装する

## MCP Server とは

MCP（Model Context Protocol）は、Claude などの AI アプリと外部のツールやデータをつなぐための共通の規格です。

MCP Server は、AI から呼び出せる「ツール」を提供するプログラムです。Claude Code に登録しておくと、Claude が会話の中で必要に応じてそのツールを呼び出し、結果を受け取って回答に使います。

このリポジトリの MCP Server は stdio（標準入出力）で通信します。Claude Code がサーバーを子プロセスとして起動するので、自分でサーバーを常駐させておく必要はありません。

## validate_api_endpoint ツールの役割

HTTP メソッドとパスを受け取り、書式が正しいかを判定します。

| 引数 | 内容 |
|---|---|
| `method` | HTTP メソッド。`GET` `POST` `PUT` `PATCH` `DELETE` `HEAD` `OPTIONS` のどれか（**大文字のみ**） |
| `path` | パス。`/` で始まり、空白を含まないこと |

戻り値:

| フィールド | 内容 |
|---|---|
| `valid` | 正しければ `true`、そうでなければ `false` |
| `method` | 受け取ったメソッド（そのまま返す） |
| `path` | 受け取ったパス（そのまま返す） |
| `errors` | ダメだった理由の一覧。正しいときは空のリスト `[]` |

## ファイル構成

```
mcp-api-tool/
├── server.py          # MCP Server 本体（validate_api_endpoint ツールを定義）
├── requirements.txt   # 依存パッケージ（mcp）
├── .gitignore         # Git の管理から外すファイル（.venv など）
└── README.md          # このファイル
```

`.venv/`（Python の仮想環境）はセットアップ手順で自分で作ります。Git には含まれません。

## セットアップ手順

前提: Python 3.10 以上と Claude Code がインストール済みであること（動作確認は Python 3.14.2、mcp 2.3.0 で行いました）。

```bash
# 1. リポジトリを取得
git clone https://github.com/ryota-coder/mcp-api-tool.git
cd mcp-api-tool

# 2. 仮想環境を作成
python3 -m venv .venv

# 3. 依存パッケージをインストール
.venv/bin/pip install -r requirements.txt
```

インストールできたかは、次のコマンドで確認できます（エラーが出なければ OK）。

```bash
.venv/bin/python -c "import server; print('ok')"
```

## Claude Code への MCP 登録方法

`mcp-api-tool` ディレクトリの中で次のコマンドを実行します。パスは絶対パスで指定する必要があるので、`$(pwd)` を使っています。

```bash
claude mcp add api-tool -- "$(pwd)/.venv/bin/python" "$(pwd)/server.py"
```

- `api-tool` … Claude Code 上でのサーバー名
- `--` より後ろ … サーバーを起動するコマンド（仮想環境の Python で `server.py` を実行）

登録できたかを確認します。

```bash
claude mcp list
```

`api-tool` が表示され、`✓ Connected` になっていれば成功です。Claude Code を起動中の場合は、`/mcp` コマンドでも接続状態を確認できます。

> `server.py` を書き換えたときは、Claude Code の `/mcp` で `api-tool` を再接続（または Claude Code を再起動）しないと変更が反映されません。

## 使い方

`mcp-api-tool` ディレクトリで Claude Code を起動し、普通の言葉で頼むだけです。

```bash
claude
```

```
> GET /users/123 が正しいエンドポイントか validate_api_endpoint で確認して
```

Claude が `validate_api_endpoint` を呼び出し、結果を説明してくれます。初回はツールの実行許可を求められるので、許可してください。

## 実行例

| method | path | 結果 |
|---|---|---|
| `GET` | `/users/123` | `{"valid": true, "method": "GET", "path": "/users/123", "errors": []}` |
| `get` | `users list` | `{"valid": false, ..., "errors": ["method must be uppercase: use \"GET\" instead of \"get\"", "path must start with \"/\"", "path must not contain whitespace"]}` |
| `FETCH` | `/a` | `{"valid": false, ..., "errors": ["unknown method \"FETCH\": must be one of DELETE, GET, HEAD, OPTIONS, PATCH, POST, PUT"]}` |
| `POST` | `/a b` | `{"valid": false, ..., "errors": ["path must not contain whitespace"]}` |

Claude Code を使わずに、Python から関数を直接呼んで確かめることもできます。

```bash
.venv/bin/python -c 'from server import validate_api_endpoint as v; print(v("get", "users list"))'
```

## 今回の MVP 範囲

やったこと:

- MCP Server（stdio）を Python で作成
- `validate_api_endpoint` ツールを 1 つ実装
  - メソッドが許可された 7 種類（大文字）のどれかかを判定
  - パスが `/` で始まり、空白を含まないかを判定
  - ダメな理由を `errors` で返す（複数あれば全部）
- Claude Code に登録し、会話から呼び出せることを確認

## Parking Lot

今回は見送り、あとで検討するもの:

- 小文字のメソッド（`get` など）を受け付けるかどうか（現状は弾いて、大文字の候補を `errors` で返す）
- パスのチェックを厳しくする（`//` の連続、`?` 以降のクエリ、`{id}` のようなパラメータ表記の扱い）
- OpenAPI（Swagger）ファイルを読み込み、エンドポイントが定義されているか調べるツール
- 実際に HTTP リクエストを送ってレスポンスを確認するツール
- pytest によるテスト
