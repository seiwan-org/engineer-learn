---
type: Plan
status: planning-research
---

## 実装ステータス

- [ ] [01-research-markdown-rendering.md](01-research-markdown-rendering.md) — ブラウザで concepts の Markdown（表・コード・Mermaid・画像）をオフライン表示する方法の調査
- [ ] [02-concepts-format.md](02-concepts-format.md) — concepts のトピック・章の形式を固定し、lint で検査し、既存の教材を合わせる（concepts サブモジュール）
- [ ] [03-question-format.md](03-question-format.md) — 設問（問題集）の形式を決め、パーサと検査を作る
- [ ] [04-db-and-cli.md](04-db-and-cli.md) — 学習結果のローカル DB（Git 外）と、章単位の進捗・テスト・採点・次の題材・書き出しの CLI
- [ ] [05-browser-runtime.md](05-browser-runtime.md) — ブラウザ画面: 章を読む・読了にする・テストに答える・採点を見る・カリキュラムの一覧
- [ ] [06-skill-and-docs.md](06-skill-and-docs.md) — learning スキルを interactive-learning へ統合し、旧記録・旧スクリプトを消し、ルールと README を直す

# concepts の学習を interactive-learning + ローカル DB で回す — 概要

## 要件

- concepts の教材（`knowledge/{分野}/{単元}/{トピック}/`）のフォルダ構造と Markdown 形式を固定し、interactive-learning がそのまま「読む教材」として取り込める（JSON への手作業の変換をしない）。
- 設問の形式を決め、スキルとスクリプトが解釈して出題・採点できる（ブラウザで解答できる）。
- 進捗は**章（`NN-{slug}.md`）単位**で持つ（読んだ・テストした・正答・次の復習）。トピックの状態は章から集計する。
- 学習結果はルート内のローカル SQLite（Git 管理外）に保存し、必要なときだけ Markdown / JSON に書き出す。クローンごとに分離され、ワークツリー間の共有はしない。
- `learning` スキルは interactive-learning に吸収統合する。design・leet は対象外。これまでの学習記録（`learning/topics/`・`learning/learners/`）は捨てる。

## 実装ステップ

1. [01-research-markdown-rendering.md](01-research-markdown-rendering.md) — 調査。Markdown → HTML と Mermaid をオフラインで描く手段（同梱する JS ライブラリか Python 側の変換か）を決める。
2. [02-concepts-format.md](02-concepts-format.md) — concepts サブモジュール。章ファイルの必須要素（H1・対象・ゴール・任意の用語節）と README の目次表の形を固定し、`tools/lint_repo.py` で検査、既存の不適合（対象/ゴール欠け 19 章、未執筆トピック 15 件の扱い）を直す。
3. [03-question-format.md](03-question-format.md) — `learning/questions/` に設問の Markdown 形式を決め、パーサ・検査を書く。既存の問題集（`learning/topics/.../README.md`）を新形式へ移して見本にする。
4. [04-db-and-cli.md](04-db-and-cli.md) — `learning/.local/progress.sqlite3` のスキーマと `learn.py` の全面書き換え（`status`/`next`/`due`/`read`/`test`/`grade`/`export`/`lint`）。
5. [05-browser-runtime.md](05-browser-runtime.md) — interactive-learning のランタイム（サーバ・画面・DB）を `learning/` へ移し、章を読む画面・テスト画面・カリキュラム一覧を足す。既存の JSON 教材（reading / quiz）は補助教材として残す。
6. [06-skill-and-docs.md](06-skill-and-docs.md) — SKILL.md を1本に統合、`learning` スキル・旧記録・旧 `learn.py` の記録処理を削除、`learning/AGENTS.md`・`learning/README.md`・ルートの `AGENTS.md`/`README.md`/`justfile`/`.gitignore` を直す。

順序: 01 → 02 と 03（並行可）→ 04 → 05 → 06。02 は concepts サブモジュール内の作業で、ほかはルート。

## 主要な決定事項

| 決定 | 理由 |
| --- | --- |
| 対象は `learning/curriculum.yaml` の `repos.concepts` だけ。正本と `curriculum.py`（design への sync を含む）はそのまま残す | design・leet は対象外。正本は design の一覧生成にも使っているので消せない |
| 進捗の単位は章。章 ID は `{トピック ID}/{slug}`（`NN-` を除いたファイル名）。番号の付け替えで記録が切れない | 章の並べ替え・挿入は起こりやすく、番号を ID にすると記録が孤立する |
| 学習結果は `learning/.local/`（`.gitignore`）の SQLite。学習者名の概念をなくす | 1クローン = 1学習者。Git 外にすれば人ごとのファイル（共通ベースライン 3 の例外）が不要になる |
| 設問（問題集）は Git 管理の共有物として `learning/questions/` に置き、結果だけ DB に入れる | 良い設問は人をまたいで再利用したい。答案・点数は個人のもの |
| ランタイムのコード（サーバ・画面・DB）は `learning/` に移し、スキルは手順だけにする | ルート AGENTS.md で `learning/` を学習システムの置き場所と決めている。`just`・lint から同じ場所を呼べる |
| interactive-learning はこのリポジトリ専用にフォークする（上流との互換・汎用配布はしない）。保存先の既定 `~/.interactive-learning` は使わない | 教材の取り込み元・DB の置き場所がこのリポジトリ前提になるため |
| テストは「資料 → 作業 → 短い答え」の記述式をブラウザで解答し、採点は AI が CLI（`grade`）で書き込む。選択式の quiz はテストに使わない | `learning` スキルの設問方針（選択式・説明文を出さない）を引き継ぐ。短答でも表記ゆれがあり自動採点は誤判定しやすい |
| 旧記録は移行しない。`learning/topics/` の問題集だけは新形式へ移す | 依頼で記録は捨ててよいとされている。問題集は記録ではなく再利用する共有物で、形式の見本にもなる |
| concepts サブモジュールに入っている上流版の `interactive-learning`（skill-tools で導入、保存先 `~/.interactive-learning`）は削除する。ルートのフォークは `meta` にフォークである旨を書き、skill-tools で入れ直さない | 同名で中身の違うスキルが2つあると、どちらが使われるか分からない。学習はルートを開いて行う前提 |
| DB ファイルは2つに分ける: 学習進捗 `learning/.local/progress.sqlite3`（Step4 の `db.py` が持ち主）と、補助教材 `learning/.local/lessons.sqlite3`（既存 `storage.py` が持ち主） | 両方が `PRAGMA user_version` でマイグレーションするので、同じファイルだと互いに壊す。持ち主を分ければ Step4 と Step5 を独立に進められる |
| 入口は `uv run learning/tools/learn.py ...` に一本化する（サーバ起動も `learn.py serve`）。`learning/app/` はパッケージにし、`learn.py` が `sys.path` にルートの `learning/` を足して import する | 正本の読み込みに pyyaml が要る。`uv run` 経由なら常駐プロセス（`sys.executable` で再起動）も同じ環境で動く |
| design の学習の追跡（読み物・お題・level 3）はやめる | 依頼で design は対象外。旧 `learning` スキルより機能は後退するが、正本の design 部分と design 側の一覧生成は残る |
| 移行中（Step4〜6 の間）は旧 `learning` スキルが動かない手順を案内する状態を許容する | 旧記録は捨てる前提で、一時的な不整合の実害が小さい。Step6 で解消する |

## 変更/新規ファイル一覧

（各ファイルの役割・読むべき既存ファイルは各ステップを参照）

### 新規

- `learning/app/`（サーバ・DB・教材の取り込み・画面の静的ファイル）
- `learning/questions/{分野}/{単元}/{トピック}.md`
- `learning/tests/`（ランタイム・DB・パーサのテスト）、`learning/examples/`（補助教材の見本 JSON）
- `learning/.local/`（Git 外。DB とサーバの状態）

### 変更

- `learning/tools/learn.py`（全面書き換え）、`learning/AGENTS.md`、`learning/README.md`
- `.claude/skills/interactive-learning/SKILL.md`・`references/material-format.txt`・`references/usage.txt`
- `concepts/knowledge/AGENTS.md`、`concepts/tools/lint_repo.py`、`concepts/knowledge/**`（不適合の章・README）、`concepts/.claude/skills/knowledge-topic/SKILL.md`、`concepts/README.md`、`concepts/plans/AGENTS.md`
- `design/AGENTS.md`（正本の理由「学習記録とつなぐため」の文言）
- ルートの `AGENTS.md`・`README.md`（学習システムの説明、「learning だけ例外」の記述）・`justfile`・`.gitignore`

### 削除

- `.claude/skills/learning/`、`learning/topics/`、`learning/learners/`
- `.claude/skills/interactive-learning/scripts/`・`web/`・`tests/`・`examples/`（`learning/` へ移す）
- `concepts/.claude/skills/interactive-learning/`（上流版）

## ルール更新ポイント

- `concepts/knowledge/AGENTS.md`・`concepts/.claude/skills/knowledge-topic/SKILL.md`（Step2）: 章ファイル・README 目次表・用語節・未執筆トピックの形式（「README だけでよい」の廃止）。
- `concepts/README.md`・`concepts/plans/AGENTS.md`（Step6）: 上流版 `interactive-learning` の削除と、学習はルートで行う旨。
- `design/AGENTS.md`（Step6）: 正本を持つ理由から「学習記録とつなぐため」を外す。
- `learning/AGENTS.md`（Step3・4・6）: 設問ファイルの形式、DB の置き場所と書き出し、検査コマンド。旧「個人の記録」「プロフィール」「人ごとのファイルを持つ例外」の節を削る。
- `.claude/skills/interactive-learning/SKILL.md`（Step6）: 読む → 読了 → テスト → 採点 → 次、の手順。
- ルート `AGENTS.md`（Step6）: 「学習システム」節のスキル名・コマンド。
- `plans/AGENTS.md`「導入先固有の運用」には変更なし。

## 進め方

- **TODO化**: ステップ一覧の各項目を1つの TODO にする。各ステップの実行主体・粒度は各ステップファイルの「進め方」節に書く。
- **コミット**: Step2 は concepts でコミット・push してからルートで参照を更新してコミットする（ルート AGENTS.md「サブモジュールの扱い」）。ほかはルートで、ステップごとにコミットする。
