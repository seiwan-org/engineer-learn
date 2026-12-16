---
type: Plan Step
status: implementing-done
---

# Step 5: 学習スキルとルートの案内

## やること

- ルートにスキル `learning` を作り、次の流れを AI が少ない読み込みで回せるようにする。
  - 「読んだ」→ `read`・`level`・`last_studied` を更新し、学習ログに追記
  - 「テストして」→ トピック共通の問題集を優先して使い、足りなければ教材本文から作って、個人記録の `## テスト` に出題（3〜5問、記述式）
  - 「採点して」→ 回答を採点し、`## AI 講評` に追記、`level`・`last_score`・`next_review` を更新、良い設問と多い誤りをトピック共通 README に書き足す
  - 「次なに読む？」「今どこまで？」→ `learn.py next`・`status` の出力から答える
- ルート `README.md`・`AGENTS.md` に学習システムを載せる。

## 読むべきファイル・実行推奨Grep

**スキルの書き方をそろえるため（優先度: 高）**

- 読む: `design/.claude/skills/design-practice/SKILL.md` — 頼まれ方の一覧・フィードバックの書き方・模範解答を先に出さない、の前例
- 読む: `concepts/.claude/skills/knowledge-topic/SKILL.md` — 短い手順型スキルの粒度
- 読む: `concepts/AGENTS.md`「共通ベースライン」8 — スキルの置き場所（`.claude/skills/` と `.agents/skills` の相対リンク）

**出題の材料の場所（優先度: 中）**

- 読む: Step2・3 後の `concepts/knowledge/{分野}/{単元}/{トピック}/README.md` の目次と、design の `reading/.../01-design.md` 末尾の「問い」

## 触るファイル

### 新規

- `.claude/skills/learning/SKILL.md`（ルート）
- `.agents/skills` → `../.claude/skills` の相対シンボリックリンク（ルート）
- `.gitignore`（ルート）— `.skill-tools/` を足す（共通ベースライン 8 にそろえる）

### 変更

- `README.md`（ルート）— 「学習システム」の節と `learning/` の行。「ルール・スキル・検査はすべてサブモジュールの中」「人ごとのフォルダは作らない」の記述に、学習システムだけはルートにあり人ごとのファイルを持つことを書き足す
- `AGENTS.md`（ルート）— 学習システムを使うときに読むもの（`learning/AGENTS.md`・スキル）

## 決定事項・注意点／落とし穴

| 決定 | 理由 |
| --- | --- |
| スキルは最初にスクリプト（`learn.py status/next --json`）を叩き、教材本文は出題・採点のときに対象の章だけ開く | 「大きなコストをかけない」要件。全体把握に本文を読まない |
| 出題は問題集の再利用を優先し、新規の設問は良いものだけ問題集に戻す | トピックごとに出題コストが下がっていく |
| 採点は本人の回答を書き換えず、間違いにはヒントから返す（求められたら答え） | 共通ベースライン 5 |
| level 3（応用）は design のお題への回答（`design/answers/{分野}/{単元}/{slug}/*.md` または `design/workspace/{slug}/answer.md`。Step3 後のパス）で上げる。concepts だけのトピックは level 2 が上限でもよい | 「説明できる」と「使える」を分ける。判定は AI が講評時に根拠を書いて行う |
| サブモジュール単体で開いているときは使えない旨を README に書く | 記録と正本はルートにある |

- 注意（Step3 で判明。2026-12-16）: design のトピックの教材は `design/reading/{分野}/{単元}/{slug}/`・`design/practice/{分野}/{単元}/{slug}.md` で、規模は正本の `scale`。正本に未登録のお題・読み物は `design/practice/inbox/`・`design/reading/inbox/` にあり得る（記録の対象外）。concepts の本文には design の旧パス（`reading/system/...`）が文字列で 15 か所残っているので、出題・提案でそれを辿らない（修正するかはユーザー判断待ち。03「実行中に判明した変更」）。
- 注意（Step4 で判明。2026-12-16）: 記録の書式・追記の作法の正本は `learning/AGENTS.md`（スキルには重複して書かずリンクする）。`learn.py` は `start`・`status`・`next`・`due`・`lint` に加えて `review {正答数/問題数}`（復習日と level を上げてよいかを出す。間隔の定数は `learn.py` の `REVIEW_INTERVALS`）を持つので、「採点して」の手順では `next_review` を手で計算せずこれを使う。`status`・`next`・`due` は `--json`・`--learner`・`--date` を受け付け、`just next --json` のように just からも JSON を取れる（レシピは echo しない）。全員分は `learn.py status --all`。
- 注意（Step4 で判明）: 「読んだ」で level 1 にする条件の「全章」は、concepts が `NN-*.md`、design の読み物が `01-design.md`、お題だけのトピック（`materials: [practice]`）はお題ファイル `{slug}.md`。記録が無いトピックで「読んだ」と言われたら先に `learn.py start {トピック ID}` で記録を作る（プロフィールも無ければ作られる）。
- 注意（Step4 で判明）: サンプル記録 `learning/topics/concepts/db/fundamentals/index/learners/seiwan.md`（level 0・本文は空）がある。最後の通し試験（読んだ → テスト → 採点 → next）はこのトピックで行える。プロフィール `learning/learners/seiwan.md` の `focus` は空。
- 注意: 複数人が同じ問題集 README を同時に書き足すと競合する。追記は末尾に足すだけにし、並べ替えはしない。

## 実行中に判明した変更

- 通し試行（`concepts/db/fundamentals/index`、試行の記録は戻した）で、読みかけ（level 0）の途中テストの扱い・トピック ID の引き方・level を上げない理由の書き方をスキルに足した。採点の正答数は ○ の数（△ は数えない）とした。
- 詳細: [progress/05-implementation-notes.md](progress/05-implementation-notes.md)

## ルール更新ポイント

- ルート `AGENTS.md`: 「学習システム」節（読むもの: `learning/AGENTS.md`・`learning` スキル）
- ルート `README.md`: 人向けの使い方（ルートを開いて「次なに読む？」「テストして」と頼む）

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: 「スキル」「README・AGENTS」の2項目。最後に1トピックで「読んだ → テスト → 採点 → next」を通しで試す。
