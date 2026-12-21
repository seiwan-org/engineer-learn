---
type: Plan Step
status: planning-breakdown
---

# Step 5: ブラウザのランタイムを learning/ へ移し、章とテストの画面を足す

> [00-overview.md](00-overview.md) の続き。表示手段は [01-research-markdown-rendering.md](01-research-markdown-rendering.md)、DB と CLI は [04-db-and-cli.md](04-db-and-cli.md) を前提にする。

## やること

`.claude/skills/interactive-learning/` の `scripts/`・`web/`・`tests/`・`examples/` を `learning/app/`（静的ファイルは `learning/app/web/`）・`learning/tests/` へ移し、次を足す。

- **カリキュラム画面**（ライブラリの既定画面）: concepts の分野 > 単元 > トピック > 章の木。章ごとに読了・最後の正答・次の復習、トピックごとに「未執筆」「更新あり」。`next` の候補を上に出す。
- **章の画面**: 章の Markdown を表示（Step1 の方式）、`## 用語` の語をクリックで定義表示（既存の用語ダイアログを流用）、前後の章へのリンク、「読了にする」で章の読了を DB に記録。トピックの `index.html`・`assets/` は読み取り専用で配信。
- **テスト画面**: `learn.py test create` で作ったテストを開き、設問ごとに資料・作業を表示、小問ごとに記述の解答欄。「提出」で答案を DB に保存（提出後は編集不可）。採点後は ○/△/× と講評（ヒント）を表示し、正解は学習者が「答えを見る」を押したときだけ出す。
- **既存の JSON 教材**（`reading`・`quiz`）と `register`/`result`/`search`/`attempts`/`open`/`retry`/`library` はそのまま使えるようにする（補足説明や復習の小教材として）。CLI は `learn.py lesson {register|result|...}` と `learn.py serve|stop` に統合し、入口は `uv run learning/tools/learn.py` だけにする（概要の決定事項）。補助教材の DB は `learning/.local/lessons.sqlite3`、章とテストの記録は Step4 の `progress.sqlite3`（サーバは `app.db` 経由で書く）。

## 読むべきファイル・実行推奨Grep

**移すものの構造を確認するため（優先度: 高）**

- 読む: `.claude/skills/interactive-learning/scripts/learning.py` — CLI・HTTP ハンドラ・サーバの起動/再利用・Host/Origin 検査
- 読む: `.claude/skills/interactive-learning/scripts/storage.py`・`material.py` — 教材版・セッションのテーブルと検証
- 読む: `.claude/skills/interactive-learning/web/app.js`・`reading.js`・`library.js` — 表示部品の分け方。章画面・テスト画面は同じ作法で足す
- 読む: `.claude/skills/interactive-learning/references/material-format.txt`「3. 画面用 HTTP API」— API の命名・エラー形式・セキュリティ条件（POST の Origin 必須など）

**テストを確認するため（優先度: 中）**

- 読む: `.claude/skills/interactive-learning/tests/test_runtime.py` — 移したあとも通ること、新しい API のテストの書き方

## 触るファイル

### 新規（移動を含む）

- `learning/app/server.py`・`storage.py`・`material.py`（旧 `scripts/` から移動）
- `learning/app/chapters.py` — 章の取り込み（Markdown・用語節・ハッシュ）と配信用のパス解決
- `learning/app/web/`（旧 `web/` から移動）+ `chapter.js`・`test.js`・カリキュラム画面
- `learning/app/web/vendor/` — Step1 で同梱すると決めたライブラリ（ライセンス表記を同じ場所に置く）
- `learning/tests/test_runtime.py`（移動）+ 章・テスト画面の API テスト
- `learning/examples/lesson.json`（移動）

### 削除

- `.claude/skills/interactive-learning/scripts/`・`web/`・`tests/`・`examples/`

### 変更

- `justfile` — `just learn`（サーバ起動・カリキュラム画面の URL を出す）を追加

## 決定事項・注意点／落とし穴

- 保存先は `learning/.local/`。旧既定の `~/.interactive-learning` と macOS の旧保存先からの自動移行は消す（過去分は捨ててよい）。サーバの状態ファイル（ポート・PID）も `learning/.local/` に置く。
- 教材の配信は `concepts/knowledge/` 配下に限り、`..` や シンボリックリンクで外へ出るパスは 404。ループバックのみ・POST に Origin 必須という既存のセキュリティ条件を崩さない。
- `index.html` はローカルで JS を実行する教材なので、同じオリジンから配信すると API を叩けてしまう。別パス配下に置き、CSP かサンドボックス付き iframe で API へのアクセスを防ぐ。既存の CSP（`frame-ancestors 'none'`、`style-src` 未指定で `default-src 'self'`）は iframe と Mermaid を妨げるので、Step1 の結論どおりルートごとに CSP を分ける。
- 移動するだけでもパスの修正が要る（`learning.py` の `parents[1] / "web"`、`test_runtime.py` の `parents[1] / "scripts"`）。
- 常駐サーバは `RUNTIME_VERSION` が同じなら再利用される。ルートの追加・DB の変更のたびに `RUNTIME_VERSION` を上げ、古いプロセスが新しい DB に対して動き続けないようにする。
- 常駐プロセスは `sys.executable` で自分を起動し直すので、`uv run` で起動した環境（pyyaml 入り）がそのまま引き継がれることをテストで確かめる。
- 採点前のテストの API は、正解・誤答メモを応答に含めない（既存の quiz が `correct_choice_id` を除くのと同じ扱い）。
- 「読了にする」は章単位。スクロール位置などでの自動読了はしない（明示操作だけを記録する既存方針を保つ）。
- 答案の自動採点はしない。採点は AI が `learn.py grade` で書き込む。画面は採点待ちの表示を出す。

## ルール更新ポイント

- `learning/AGENTS.md`（Step6）: `learning/app/` の置き場所と、画面の API を変えたら仕様（`references/` の形式ファイル）とテストを同時に直すこと。

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: (1) 移動だけ（既存テストが通る）、(2) 保存先の変更と CLI 入口の統合、(3) カリキュラム画面、(4) 章画面、(5) テスト画面。各1コミット。
