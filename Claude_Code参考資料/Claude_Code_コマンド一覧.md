# Claude Code コマンド一覧

> 最終更新: 2026-06-15 | バージョン: 2.1.170+

---

## 目次

1. [スラッシュコマンド](#1-スラッシュコマンド)
2. [キーボードショートカット](#2-キーボードショートカット)
3. [CLI フラグ](#3-cli-フラグ)
4. [CLI コマンド（シェルから）](#4-cli-コマンドシェルから)
5. [特別な構文](#5-特別な構文)
6. [よく使うコマンド組み合わせ](#6-よく使うコマンド組み合わせ)

---

## 1. スラッシュコマンド

チャット入力欄で `/` から始めて呼び出す。`/` だけ入力するとコマンド一覧が表示される。

### セッション管理

| コマンド | 説明 |
|---|---|
| `/clear [名前]` | 新しい会話を開始（コンテキストをリセット） |
| `/resume [セッションID]` | 過去のセッションを再開 |
| `/rename [名前]` | 現在のセッションに名前をつける |
| `/branch [名前]` | 現在の会話を分岐させる |
| `/fork <指示>` | フォークしたサブエージェントを生成 |
| `/background [プロンプト]` | セッションをバックグラウンドで実行 |
| `/cd <パス>` | 作業ディレクトリを変更 |
| `/exit` | CLI を終了 |

### コード編集・レビュー

| コマンド | 説明 |
|---|---|
| `/plan [説明]` | プランモードに入る（大規模変更の前に確認） |
| `/diff` | インタラクティブな diff ビューアーを開く |
| `/code-review [レベル] [--fix]` | コードレビューを実行（レベル: low/medium/high） |
| `/security-review` | セキュリティ問題を分析 |
| `/simplify [対象]` | コードを簡潔化・クリーンアップ |
| `/verify` | 変更が正しく動作するか確認 |
| `/run` | プロジェクトアプリを起動して動作確認 |

### コンテキスト管理

| コマンド | 説明 |
|---|---|
| `/compact [指示]` | 会話を要約してコンテキストを節約 |
| `/context [all]` | コンテキスト使用状況を可視化 |
| `/rewind` | 以前のチェックポイントに戻す |
| `/recap` | セッションの一行要約を生成 |

### モデル・設定

| コマンド | 説明 |
|---|---|
| `/model [モデル名]` | AIモデルを切り替え |
| `/effort [レベル]` | 努力レベルを設定（low/medium/high/xhigh/max） |
| `/fast [on\|off]` | ファストモードをトグル（Opus高速化） |
| `/advisor [モデル\|off]` | アドバイザーツールを有効/無効化 |
| `/config` | 設定インターフェースを開く |
| `/theme` | カラーテーマを変更 |
| `/tui [default\|fullscreen]` | ターミナルUIのレンダリングモードを設定 |

### プロジェクト初期化・管理

| コマンド | 説明 |
|---|---|
| `/init` | プロジェクトを初期化（CLAUDE.md を作成） |
| `/memory` | メモリファイル（CLAUDE.md）を編集 |
| `/mcp [reconnect\|enable\|disable]` | MCPサーバー接続を管理 |
| `/permissions` | 許可/拒否ルールを管理 |
| `/agents` | エージェント設定を管理 |

### 並列処理・自動化

| コマンド | 説明 |
|---|---|
| `/batch <指示>` | 大規模変更を並列で実行 |
| `/tasks` | バックグラウンドタスクを表示・管理 |
| `/loop [間隔] [プロンプト]` | プロンプトを繰り返し実行 |
| `/goal [条件\|clear]` | 達成目標を設定 |
| `/schedule [説明]` | 定期実行ルーチンをスケジュール |

### 高度な機能

| コマンド | 説明 |
|---|---|
| `/deep-research <質問>` | 複数の Web 検索を展開して深く調査 |
| `/ultraplan <プロンプト>` | 大規模計画の立案・レビュー・実行 |
| `/code-review ultra [PR番号]` | 多エージェントによる深いコードレビュー |
| `/btw <質問>` | 履歴に残さずサイドの質問をする |

### ユーティリティ

| コマンド | 説明 |
|---|---|
| `/help` | ヘルプとコマンド一覧を表示 |
| `/usage` | セッションのコスト・活動統計を表示 |
| `/status` | バージョン・モデル・アカウント情報を表示 |
| `/copy [N]` | 最後のレスポンスをクリップボードにコピー |
| `/export [ファイル名]` | 会話をテキストファイルにエクスポート |
| `/doctor` | インストール状態を診断 |
| `/feedback` | フィードバックを送信・バグ報告 |
| `/hooks` | フック設定を表示 |
| `/keybindings` | キーバインディング設定を編集 |
| `/skills` | 利用可能なスキルを一覧表示 |

### IDE・統合

| コマンド | 説明 |
|---|---|
| `/ide` | IDE統合（VSCode/JetBrains）を管理 |
| `/remote-control` | claude.ai からのリモート制御を有効化 |
| `/desktop` | Desktop アプリでセッションを続行 |
| `/teleport` | Web セッションをターミナルに引き込む |
| `/install-github-app` | GitHub Actions 連携を設定 |
| `/install-slack-app` | Slack アプリをインストール |

---

## 2. キーボードショートカット

### 一般操作

| ショートカット | 説明 |
|---|---|
| `Ctrl+C` | 実行を中断 / 入力をクリア |
| `Ctrl+D` | Claude Code を終了 |
| `Ctrl+L` | 画面を再描画 |
| `Ctrl+O` | トランスクリプトビューアーをトグル |
| `Ctrl+R` | コマンド履歴を逆方向検索 |
| `Ctrl+T` | タスクリストをトグル |
| `Ctrl+B` | 実行中のタスクをバックグラウンドへ |
| `Ctrl+X Ctrl+K` | バックグラウンドのサブエージェントをすべて停止 |
| `Shift+Tab` | パーミッションモードを順に切り替え |
| `Esc` | Claude の応答を中断 |
| `Esc Esc` | 入力をクリア / 直前の入力を復元 |

### テキスト編集

| ショートカット | 説明 |
|---|---|
| `Ctrl+A` | 行頭に移動 |
| `Ctrl+E` | 行末に移動 |
| `Ctrl+K` | カーソル以降を削除 |
| `Ctrl+U` | カーソル以前を削除 |
| `Ctrl+W` | 直前の単語を削除 |
| `Ctrl+Y` | 削除したテキストをペースト |
| `Alt+B` | 一単語後退 |
| `Alt+F` | 一単語前進 |
| `Ctrl+G` または `Ctrl+X Ctrl+E` | 外部エディタで編集 |
| `Ctrl+V` または `Alt+V` | クリップボードの画像をペースト |

### 複数行入力

| 方法 | 説明 |
|---|---|
| `\ + Enter` | 改行を挿入（クイック） |
| `Shift+Enter` | 改行を挿入 |
| `Ctrl+J` | 改行を挿入 |
| `Option+Enter`（Mac） | 改行を挿入 |

### モデル操作

| ショートカット | 説明 |
|---|---|
| `Alt+P`（Mac: `Option+P`） | モデルを切り替え |
| `Alt+T`（Mac: `Option+T`） | 拡張思考モードをトグル |
| `Alt+O`（Mac: `Option+O`） | ファストモードをトグル |

### Vim モード（`/config` で有効化）

**モード切替:**

| キー | 動作 |
|---|---|
| `Esc` | NORMAL モードへ |
| `i`, `a`, `o` | INSERT モードへ |
| `v` | VISUAL モードへ |

**NORMAL モードの主要操作:**

| キー | 動作 |
|---|---|
| `h/j/k/l` | 左/下/上/右 移動 |
| `w`, `b`, `e` | 次の単語 / 前の単語 / 単語末尾 |
| `0`, `$` | 行頭 / 行末 |
| `dd`, `D` | 行を削除 / 行末まで削除 |
| `cc`, `C` | 行を変更 / 行末まで変更 |
| `yy` | 行をヤンク（コピー） |
| `p`, `P` | 後ろ / 前にペースト |
| `u` | アンドゥ |
| `x` | 1文字削除 |

---

## 3. CLI フラグ

ターミナルで `claude` コマンド起動時に指定するオプション。

### セッション管理

| フラグ | 説明 | 例 |
|---|---|---|
| `--continue`, `-c` | 直近の会話を再開 | `claude -c` |
| `--resume`, `-r` | IDまたは名前でセッションを再開 | `claude -r auth-fix` |
| `--name`, `-n` | セッションに名前をつける | `claude -n "photo-task"` |
| `--worktree`, `-w` | 独立した git worktree で開始 | `claude -w feature-x` |
| `--add-dir` | 追加の作業ディレクトリを指定 | `claude --add-dir ../lib` |

### 実行モード

| フラグ | 説明 | 例 |
|---|---|---|
| `--print`, `-p` | 非インタラクティブで応答を出力して終了 | `claude -p "説明して"` |
| `--bg` | バックグラウンドエージェントとして起動 | `claude --bg "テスト実行"` |
| `--safe-mode` | カスタマイズを無効にして起動 | `claude --safe-mode` |
| `--bare` | 最小モード（自動検出スキップ） | `claude --bare -p "query"` |

### モデル・推論

| フラグ | 説明 | 例 |
|---|---|---|
| `--model` | モデルを指定 | `claude --model claude-opus-4-8` |
| `--effort` | 努力レベルを指定 | `claude --effort high` |
| `--advisor` | アドバイザーモデルを有効化 | `claude --advisor opus` |

### パーミッション

| フラグ | 説明 |
|---|---|
| `--permission-mode <モード>` | パーミッションモードを指定（default/acceptEdits/plan/auto/bypassPermissions） |
| `--allowedTools "Tool(...)"` | 特定ツールを事前承認 |
| `--disallowedTools "Tool(...)"` | 特定ツールを拒否 |
| `--dangerously-skip-permissions` | パーミッション確認をすべてスキップ（自動化用） |

### 出力・フォーマット

| フラグ | 説明 | 例 |
|---|---|---|
| `--output-format` | 出力形式（text/json/stream-json） | `claude -p --output-format json "q"` |
| `--verbose` | 詳細ターン出力を有効化 | `claude --verbose` |
| `--max-turns` | エージェントターン数の上限 | `claude -p --max-turns 5 "q"` |
| `--max-budget-usd` | 最大使用コストを設定 | `claude -p --max-budget-usd 1.00 "q"` |

### システムプロンプト

| フラグ | 説明 |
|---|---|
| `--system-prompt "..."` | システムプロンプトを上書き |
| `--append-system-prompt "..."` | デフォルトプロンプトに追記 |
| `--system-prompt-file <ファイル>` | ファイルからシステムプロンプトを読み込み |

### その他

| フラグ | 説明 |
|---|---|
| `--mcp-config <ファイル>` | MCPサーバー設定をJSONから読み込み |
| `--chrome` | Chrome ブラウザ統合を有効化 |
| `--ide` | 起動時にIDEへ自動接続 |
| `--debug` | デバッグモードを有効化 |
| `--version`, `-v` | バージョン番号を出力 |

---

## 4. CLI コマンド（シェルから）

ターミナルで直接実行するサブコマンド。

| コマンド | 説明 | 例 |
|---|---|---|
| `claude` | インタラクティブセッションを開始 | `claude` |
| `claude "質問"` | 初期プロンプトつきで起動 | `claude "このコードを説明して"` |
| `claude -p "質問"` | 応答を出力して即終了 | `claude -p "バージョンは？"` |
| `cat file \| claude -p "..."` | パイプ経由でファイルを処理 | `cat log.txt \| claude -p "要約して"` |
| `claude update` | 最新バージョンに更新 | `claude update` |
| `claude auth login` | ログイン | `claude auth login` |
| `claude auth logout` | ログアウト | `claude auth logout` |
| `claude auth status` | 認証状態を確認 | `claude auth status` |
| `claude agents` | エージェントビューを開く | `claude agents` |
| `claude attach <ID>` | バックグラウンドセッションに接続 | `claude attach 7c5dcf5d` |
| `claude logs <ID>` | バックグラウンドセッションのログを表示 | `claude logs 7c5dcf5d` |
| `claude stop <ID>` | バックグラウンドセッションを停止 | `claude stop 7c5dcf5d` |
| `claude rm <ID>` | バックグラウンドセッションを削除 | `claude rm 7c5dcf5d` |
| `claude mcp` | MCP サーバーを設定 | `claude mcp` |
| `claude plugin` | プラグインを管理 | `claude plugin install name@marketplace` |
| `claude project purge [パス]` | Claude のローカル状態を削除 | `claude project purge . --dry-run` |
| `claude remote-control` | リモートコントロールサーバーを起動 | `claude remote-control --name "MyPC"` |
| `claude daemon status` | バックグラウンドデーモンの状態確認 | `claude daemon status` |

---

## 5. 特別な構文

### `@` ファイル参照

チャット入力で `@` に続けてファイル名やディレクトリを指定すると、コンテキストに追加される。

```
@app.js          ← 特定のファイルを参照
@src/            ← ディレクトリを参照
@.               ← 現在のディレクトリを参照
```

→ `@` を入力するとオートコンプリートが表示される。Tab で補完。

### `!` シェルモード

チャット入力の先頭に `!` をつけると、シェルコマンドを直接実行してその出力をコンテキストに追加できる。

```
! git status
! npm test
! ls -la
```

→ `Ctrl+B` でバックグラウンド実行に切り替えられる。

### `#` 行番号参照

ファイルパスに `#行番号` を指定して特定行を参照：

```
src/app.js#42        ← 42行目
src/app.js#10-20     ← 10〜20行目
```

### パーミッションモード一覧（`Shift+Tab` で切替）

| モード | 説明 |
|---|---|
| `default` | ツールごとに確認 |
| `acceptEdits` | ファイル編集を自動承認 |
| `plan` | 実行前にプランを表示 |
| `auto` | スマート自動判定 |
| `bypassPermissions` | すべての確認をスキップ |

---

## 6. よく使うコマンド組み合わせ

### ファイルを渡してレビューしてもらう

```bash
cat src/app.js | claude -p "バグを見つけて修正案を出して"
```

### 大規模リファクタリング（安全に）

```
/plan React から Vue に移行したい
```
→ プランを確認してから実行

### コンテキストが溢れそうなとき

```
/compact 直近の変更に集中して要約して
```

### CI/CD で自動実行

```bash
claude -p --bare --max-turns 3 --permission-mode bypassPermissions "テストを実行して結果を報告して"
```

### 重い作業をバックグラウンドで

```bash
claude --bg "全ファイルのコメントを日本語に翻訳して"
# 後で確認:
claude attach <ID>
```

### セッション履歴を保存

```
/export 作業ログ_2026-06-15.txt
```

---

## パーミッションモードのアイコン（プロンプトバーに表示）

| 表示 | モード |
|---|---|
| `◇` | default（デフォルト） |
| `✎` | acceptEdits（編集自動承認） |
| `☰` | plan（プランモード） |
| `⚡` | auto（自動） |
| `⚠` | bypassPermissions（全スキップ） |

---

## モデル一覧（`/model` または `--model`）

| モデルID | 特徴 |
|---|---|
| `claude-opus-4-8` | 最高性能（Opus 4.8） |
| `claude-sonnet-4-6` | バランス型（デフォルト） |
| `claude-haiku-4-5-20251001` | 高速・軽量 |
| `claude-fable-5` | Fable 5 |

短縮名 `opus`, `sonnet`, `haiku`, `fable` でも指定可。

---

> **公式ドキュメント:** https://docs.anthropic.com/claude/docs/claude-code
> このファイルは参考情報です。最新情報は公式ドキュメントを確認してください。
