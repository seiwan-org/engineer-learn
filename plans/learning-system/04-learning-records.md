---
type: Plan Step
status: implementing-done
---

# Step 4: 学習記録の書式と learn.py

## やること

- ルートの `learning/` に記録の置き場所を作り、書式を `learning/AGENTS.md` に定める。
- `learning/tools/learn.py` を作る。記録フォルダを作り（start）、frontmatter だけを読んで現状（status）・次の題材（next）・復習期限（due）を出し、記録の形（lint）を検査する。
- ルート `justfile` に `just status`・`just next`・`just due` を足し、`just lint` に記録の検査を加える。
- 自分（seiwan）の記録をサンプルとして1トピック分作り、スクリプトの出力を確かめる。

## 読むべきファイル・実行推奨Grep

**書式の前例を合わせるため（優先度: 高）**

- 読む: `concepts/AGENTS.md`「共通ベースライン」5（AI フィードバックは末尾に日付見出しで追記・ヒントから）
- 読む: `leet/README.md`「解答記録」と `leet/.claude/skills/neetcode/scripts/neetlog.py` — 自信度から復習日を決める既存の前例（間隔の決め方をそろえる）
- 読む: `learning/tools/curriculum.py`（Step1） — 正本の読み込みを共通化する

## 触るファイル

### 新規

- `learning/README.md` — 人向け: 何があり、どう使うか（「次なに読む？」「テストして」と頼むだけ、等）
- `learning/AGENTS.md`・`learning/CLAUDE.md` — エージェント向けルール（記録の書式・追記の作法）
- `learning/learners/{user}.md` — 学習者ごとのプロフィール。frontmatter `learner`・`focus`（重点の分野・単元の ID 配列）、本文に目標
- `learning/topics/{repo}/{分野}/{単元}/{トピック}/README.md` — トピック共通の記録（問題集・よくあるつまずき）
- `learning/topics/{repo}/{分野}/{単元}/{トピック}/learners/{user}.md` — 個人の記録
- `learning/tools/learn.py` — PEP 723・`uv run`

### 変更

- `justfile`（ルート）

## 決定事項・注意点／落とし穴

個人の記録 `learners/{user}.md` の frontmatter（スクリプトが読むのはここだけ）:

| キー | 値 | 意味 |
| --- | --- | --- |
| `learner` | `git config user.name` を英小文字ケバブケースにしたもの | ファイル名と一致（lint）。英数字とハイフン以外は lint でエラー |
| `topic` | トピック ID | フォルダのパスと一致（lint） |
| `level` | `0`〜`3` | 0 未着手・1 読んだ・2 テストで説明できた・3 応用できた（design のお題に回答した等） |
| `read` | 読了したファイル名の配列（文字列。例: `["01-basics.md"]`） | 全章（concepts は `NN-*.md`、design の読み物は `01-design.md`）で level 1。数値の `01` は YAML で 1 と読まれるので使わない |
| `last_studied` | YYYY-MM-DD | 最後に読んだ・テストした日 |
| `last_score` | `正答数/問題数` | 最後のテストの結果 |
| `next_review` | YYYY-MM-DD か空 | 復習の期限。テスト結果から決める |

| 決定 | 理由 |
| --- | --- |
| 本文は `## 学習ログ`（本人の感想・疑問）・`## テスト`（`### YYYY-MM-DD` ごとに設問と本人の回答欄）・`## AI 講評`（末尾。日付見出しで追記）の3節 | 共通ベースライン 5 と同じ作法。本人の文面は書き換えない |
| トピック共通 README は `authors`・`created`・`updated` と `## 問題集`・`## よくあるつまずき` | 一度作った設問を次の人が使い回せる（出題コストを下げる）。個人記録から一般化して書き足す |
| 記録フォルダは学び始めたときに `learn.py start {topic}` で作る（無いトピックは level 0 扱い） | 全トピック分の空ファイルを置かない |
| `next` の規則: (1) 期限切れの復習 (2) 途中まで読んだもの (3) level 1 でテスト未実施 (4) design で level 2 のまま練習していないもの (5) 前提を満たした未着手トピック。前提は `requires` に加え「同じ単元の直前のトピック」を暗黙に含み、どちらも level 1 以上で満たす。(5) は `learners/{user}.md` の `focus`（重点の分野・単元）を優先し、残りは正本の並び順。各3件まで、理由付きで出す | 前提が空のトピックで候補が正本の先頭に偏らない。AI は本文を開かずに提案できる |
| 復習間隔: テストの正答率 100% → 21日後、60% 以上 → 7日後、それ未満 → 2日後で level は上げない | leet の前例に近い単純な規則。後で調整しやすいよう定数にまとめる |
| 出力は人向けの表が既定、`--json` で AI 向け | AI がスクリプトの出力だけで状況を把握できる |
| `learn.py lint` は frontmatter のキー・値、`topic` が正本に存在すること、パスと `topic`・ファイル名と `learner` の一致を見る | 正本の変更（Step2・3 の改名）で記録が孤立するのを検出する |

- 注意（Step3 で判明。2026-12-16）: 正本の `former`（移動の対応表）は Step3 で消したが、`curriculum.py` は `former` キーを受け付けたまま（生成コピーには出さない）。改名の補助を作るなら、`former` に旧 ID を書いて記録フォルダを移す形にすると Step2・3 のリンク書き換えと同じ考え方で済む。ルートの `just lint` は Step3 で `curriculum.py check --paths`・`sync --check` を足したので、記録の検査はその後ろに足す。
- 注意: 正本でトピックを改名・移動したときは記録フォルダも移す必要がある。`curriculum.py` に「改名」の補助を足すか、lint で孤立記録を必ずエラーにする（後者を最低限とする）。
- 注意: 共通ベースラインの「人ごとのフォルダは作らない」はルートには適用されないが、`learning/AGENTS.md` に「ここだけ人ごとのファイルを持つ。理由: 理解度は人ごとのものだから」と書いて例外を明示する。
- 注意: 他人の個人記録は書き換えない（読むのはよい）。

## 実行中に判明した変更

- `learn.py` に `review {正答数/問題数}` を足した（復習間隔の定数を使う場所。Step5 の採点で `next_review` と level を上げてよいかを出す）。`status --all` で全員分。05 の注意点に反映。
- 「全章」の定義に、お題だけの design トピックはお題ファイル `{slug}.md` を足した（読み物が無いと level 1 の条件が決まらないため）。05 に反映。
- トピック共通 README の `authors` は学習者名ではなく `git config user.name` そのまま（共通ベースライン 3 に合わせる）。サンプル記録は `concepts/db/fundamentals/index` に `start` で作った level 0 のもの（本文は空）。
- 詳細: [progress/04-implementation-notes.md](progress/04-implementation-notes.md)

## ルール更新ポイント

- `learning/AGENTS.md`（新規）: 上の書式、置き場所、追記の作法、他人の記録を書き換えない、正本の改名時に記録も移す
- ルート `AGENTS.md`: `learning/` の役割と `learning/AGENTS.md` への導線、「置き場所」節に `learning/`

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: 「書式とルール（README・AGENTS）」「learn.py（start / status / next / due / lint）」「justfile とサンプル記録で動作確認」の3項目。
