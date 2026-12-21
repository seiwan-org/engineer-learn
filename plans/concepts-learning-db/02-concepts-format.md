---
type: Plan Step
status: planning-breakdown
---

# Step 2: concepts のトピック・章の形式を固定する（concepts サブモジュール）

> [00-overview.md](00-overview.md) の続き。[01-research-markdown-rendering.md](01-research-markdown-rendering.md) の結論（用語節の要否、使ってよい Markdown 要素）を前提にする。

## やること

`knowledge/{分野}/{単元}/{トピック}/` を、ランタイムが機械的に「トピック = 章の並び」として読めるように形式を固定し、`tools/lint_repo.py` で検査し、既存の教材を合わせる。

固定する形（初版の案。Step1 の結果で調整）:

- **章ファイル** `NN-{slug}.md`: 1行目が H1（章の表示名）。直後に `対象:`・`ゴール:` の行（ゴールはテストの範囲を決める手がかりになる）。本文の節は `## ` 見出し。任意で章末に `## 用語`（`- **{語}**: {定義}` の箇条書き。ランタイムがクリックできる用語にする）。frontmatter は付けない（トピック README だけが持つ）。
- **章 ID**: `{slug}`（`NN-` を除いた部分）。トピック内で一意。番号の付け替えは自由、slug の変更は「記録が切れる変更」として扱う（[04-db-and-cli.md](04-db-and-cli.md) の `rename-chapter` で DB を追従）。
- **トピック README**: frontmatter（`authors`/`created`/`updated`）・H1・1〜2文の説明・目次表（`| 順番 | ドキュメント | 内容 |`）。目次表のリンク先と、フォルダ内の `NN-*.md` が過不足なく一致する。
- **未執筆のトピック**: 章ファイルが0件のトピック（現在 linux の 15 件。README に「（未執筆）」の予定表だけある）は形式として認め、ランタイムは「未執筆」として学習対象から外す。予定表の行はリンクを持たない。
- **README だけで完結するトピック**（現規約で許している「1ファイルで足りるトピックは README だけ」）は廃止し、本文は必ず `01-*.md` に置く。章が無いトピックは未執筆扱いになるため。

## 読むべきファイル・実行推奨Grep

**現行の規約と検査を確認するため（優先度: 高）**

- 読む: `concepts/knowledge/AGENTS.md` — トピックフォルダ・本文の書き方の現行規約
- 読む: `concepts/tools/lint_repo.py` — トピックの中身の検査（213 行付近の許可ファイル一覧）と、規約変更時に同じコミットで直す場所
- 読む: `concepts/AGENTS.md`「共通ベースライン」— 共通ベースラインの文面は変えない（変える必要が出たら4リポジトリ揃える）

**不適合を洗い出すため（優先度: 高）**

- 実行: `for f in concepts/knowledge/*/*/*/[0-9][0-9]-*.md; do grep -q '^対象:' "$f" && grep -q '^ゴール:' "$f" || echo "$f"; done` — 対象/ゴール欠け（計画時点で 19 章。`db/fundamentals/paging`・`db/postgres/overview` など）
- 実行: 章ファイルが無いトピックの列挙（計画時点で linux の 15 件、すべて未執筆の予定表）
- Grep: `^# ` の数が章ごとに1つか、`対象:`/`ゴール:` の書式ゆれ（全角コロン、太字）
- Grep: README の目次表の見出しが `| 順番 | ドキュメント | 内容 |` でないもの（計画時点で `db/postgres/overview`・`db/redis/internals`・`db/redis/valkey`・`infra/container/ecs-task` の4件）
- 確認: 不適合ファイルのトピック README の `authors`（`db/fundamentals/paging` は `authors: [Se4ki6]`）

**同じ規約を書いているスキルを確認するため（優先度: 高）**

- 読む: `concepts/.claude/skills/knowledge-topic/SKILL.md` — 「1ファイルで足りるなら README だけでよい」（38 行付近）。規約と同じコミットで直す

**取り込み側との整合のため（優先度: 中）**

- 読む: `concepts/tools/build_index.py` — README の一覧生成が目次表を壊さないか

## 触るファイル

### 変更

- `concepts/knowledge/AGENTS.md` — 「トピックフォルダ」「本文の書き方」に上記の形式を書く（README だけで完結するトピックの許可を消す、未執筆トピックの書き方、用語節、章 ID と slug 変更の扱い）
- `concepts/tools/lint_repo.py` — 章の H1・対象・ゴール・用語節の書式、章 slug のトピック内での一意性、README 目次表と章ファイルの一致、未執筆トピックの判定を検査する
- `concepts/.claude/skills/knowledge-topic/SKILL.md` — 「README だけでよい」を消し、章ファイルの形式（対象・ゴール・用語節）に合わせる
- `concepts/knowledge/**/NN-*.md`（不適合の約 19 章）— 対象・ゴールを足す。中身の書き換えはしない
- `concepts/knowledge/**/README.md`（目次表が不一致のもの）— 表を直す
- `concepts/README.md` — 人向けに「学習はルートの interactive-learning で読める」旨を1行（必要なら）

## 決定事項・注意点／落とし穴

- 既存の章を大きく書き換えない。対象・ゴールを足すのは機械的な追記に留める。
- `db/fundamentals/paging`（8 章）は `authors: [Se4ki6]` で、作業者（seiwan）と違う。共通ベースライン 3 に従い、追記の前に依頼者へ確認する。確認が取れるまでは paging を触らず、lint の対象/ゴール欠けは「警告」にとどめる（全件直したらエラーに上げる）。
- `updated` を更新するかは「中身の更新」かどうかで決める。対象・ゴールの追記は更新扱いにする。
- concepts を単体で開いたときもこの形式で書けるよう、ルールは concepts 側の AGENTS.md に書く（ルートには書かない）。
- `QA.md`・`index.html`・`assets/` は章ではない。ランタイムは `NN-*.md` だけを章として数える。
- `inbox/` のトピックは正本に無いので学習対象外（現行どおり）。

## ルール更新ポイント

- `concepts/knowledge/AGENTS.md`（このステップ）: 上記の形式。規約と `lint_repo.py` を同じコミットで直す（共通ベースライン 7）。
- `concepts/.claude/skills/knowledge-topic/SKILL.md`（このステップ）: 同じ形式で書くように直す。

## 進め方

- **実行主体**: concepts サブモジュール内の作業として、メインエージェントかサブエージェント1つ（同時に concepts へ書き込まない）。
- **TODO化**: (1) 規約と lint、(2) 既存教材の修正、の2コミット。concepts で `just lint` が0エラーになってから push し、ルートで参照を更新してコミット。
