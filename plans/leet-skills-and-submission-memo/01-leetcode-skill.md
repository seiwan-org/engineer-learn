---
type: Plan Step
status: implementing-done
---

# Step 1: `leetcode` スキルに統合する

## やること

`leet2md.py`・`leet-review`・`leet-promote` を `leet/.claude/skills/leetcode/` にまとめ、旧ファイルを消す。取得スクリプトは LeetCode 専用にし（NeetCode は Step2 へ）、サイトに依存しない雛形生成を `scaffold.py` に切り出す。参照しているドキュメントを新しいパスに直す。旧ファイルを消す前に、Step1・Step2 の比較に使う基準の出力を取る。

## 読むべきファイル・実行推奨Grep

**移す中身を把握するため（優先度: 高）**

- 読む: `leet/leet2md.py` — 関数の行き先を決める（下の「決定事項」の表）。`to_markdown` が `content`（HTML）とヒントを `markdownify` で変換している点、`find_snippet`・`display_title`・`folder_name` が `questionFrontendId is None` で NeetCode を分岐し、`find_snippet` が `NEETCODE_LANGS` を参照している点に注意
- 読む: `leet/.claude/skills/leet-review/SKILL.md`・`leet-promote/SKILL.md` — frontmatter の `description`（統合後の description に両方のトリガー語を残す）、起動時情報（`!` 付きの `date`・`git config user.name`）、`../../../` で始まる相対リンク

**参照元を洗い出すため（優先度: 高）**

- Grep（leet 内）: `leet2md|leet-review|leet-promote` — `AGENTS.md`・`README.md`・`solutions/AGENTS.md` が該当する。ルートでは `plans/AGENTS.md`

**規約を確認するため（優先度: 中）**

- 読む: leet `AGENTS.md`「共通ベースライン」8（スキルの置き場所）・「ガードレール」（`temp/` は参照専用）
- 読む: `leet/tools/lint_repo.py` の `check_links` — `.claude/` は検査対象外。`leetcode`・`neetcode` の `*.md` を対象に足す

## 触るファイル

### 新規

- `.claude/skills/leetcode/SKILL.md` — 振り分けだけ: 取得 → `fetch.md`、講評 → `review.md`、昇格 → `promote.md`。起動時情報（今日・`git config user.name`）はここに1回だけ
- `.claude/skills/leetcode/fetch.md` — 取得スクリプトの使い方と、GraphQL・`<sup>` 置換・有料問題の注意（今の AGENTS.md「leet2md.py」節の LeetCode 部分だけ。NeetCode 部分は Step2 の `neetcode/fetch.md` へ）
- `.claude/skills/leetcode/review.md` — 旧 leet-review の本文
- `.claude/skills/leetcode/promote.md` — 旧 leet-promote の本文
- `.claude/skills/leetcode/scripts/fetch.py` — LeetCode の取得・HTML から Markdown への変換・CLI（PEP 723。依存 `markdownify`）
- `.claude/skills/leetcode/scripts/scaffold.py` — 雛形生成と Markdown 化（標準ライブラリだけ。`fetch.py` から import）

### 変更

- leet `AGENTS.md`・`README.md`・`solutions/AGENTS.md` — コマンド例とスキルへのリンク
- `justfile` — `just lc {slug-or-url} *args`（`-o problems` 付きで `fetch.py` を呼ぶ）を足す
- `tools/lint_repo.py` — `.claude/skills/leetcode/`・`neetcode/` の `*.md` の相対リンクを検査する（`neetcode/` はまだ無ければ飛ばす）。docstring の Checks も直す
- ルート `plans/AGENTS.md` — 「使えるスキル」

### 削除

- `leet2md.py`・`.claude/skills/leet-review/`・`.claude/skills/leet-promote/`

## 決定事項・注意点／落とし穴

関数の行き先:

| 行き先 | 関数・定数 |
| --- | --- |
| `leetcode/scripts/fetch.py` | `QUERY`・`GRAPHQL_URL`・`fetch_question`・`extract_slug`（LeetCode のみ）・`<sup>`/`<sub>` 置換と `markdownify` 変換・`main` |
| `leetcode/scripts/scaffold.py` | `LANGS`・`AI_REVIEW_*`・`display_title`・`folder_name`・`find_snippet`・`to_markdown`・`approach_template`・`solution_template`・`write_if_absent`・`scaffold` |
| Step2 の `neetcode/scripts/fetch.py` | `NEETCODE_API_URL`・`fetch_neetcode`・`NEETCODE_LANGS`（starterCode のキーを LeetCode の langSlug に直すのに使う） |

| 決定・注意 | 理由 |
| --- | --- |
| `scaffold.py` が受け取る question dict は「本文もヒントも Markdown 済み」に揃える。LeetCode の `fetch.py` が `content`・`hints` を Markdown に変換して `contentMarkdown` に入れてから渡す | `scaffold.py` を `markdownify` に依存させず、NeetCode 側に依存を持ち込まない |
| `scaffold.py` にサイトの分岐を持たせない。`find_snippet` は langSlug をそのまま引く（NeetCode 側が Step2 でキーを `python3`・`golang` に直して渡す）。`display_title`・`folder_name` は `questionFrontendId` の有無で決める今の形を保つ（サイト名ではなくデータで分かれる） | 作業場の書式を1か所で決める |
| `fetch.py` は NeetCode の URL・`--neetcode` を受けたら「neetcode スキルの fetch を使う」とエラーにする | 黙って LeetCode で探すと別問題を取る（スラッグが別物） |
| 出力・フォルダ名・「AI 講評」欄の書式は今の `leet2md.py` と変えない | 既存の `problems/` と `solutions/` のフォルダ名対応（solutions/AGENTS.md）を崩さない |
| `fetch.py` から `scaffold.py` は「スクリプトのあるフォルダを `sys.path` に足して import」する | `uv run` の PEP 723 スクリプトはパッケージではないので、同じフォルダでも cwd 次第で import できない |
| 統合後の `description` には「講評して」「昇格して」「問題を取得」の両系統のトリガーを入れ、「NeetCode の問題（`nc-*`・neetcode.io）と提出は neetcode スキル」と書く | 1つにまとめるとトリガーが痩せる。NeetCode との取り合いを防ぐ |
| 基準の出力: 旧ファイルを消す前に、`mktemp -d` の一時ディレクトリへ旧 `leet2md.py` で `two-sum` と `two-integer-sum --neetcode` の標準出力と `-o` 出力を取る。Step1 は LeetCode 分を diff、NeetCode 分は Step2 で使う | 書式を変えない決定の検証。leet の `temp/` は参照専用なので使わない |
| スキル内のリンクは `../../../solutions/AGENTS.md` のような相対パスのまま（スキルフォルダ直下に置くので深さは変わらない）。`scripts/` 内からはリンクしない | リンク切れ防止。`just lint` で検査できるようにする |

## ルール更新ポイント

- leet `AGENTS.md`: 「作業ごとに読むもの」の取得・講評・昇格の行を `leetcode` スキルへ。「leet2md.py」節は消して `fetch.md` へ移し、「問題を取得する」行から指す。「ガードレール」の「`leet2md.py` でいつでも取得できる」を取得スクリプトに。「当てはめ」4・5 のリンク
- leet `solutions/AGENTS.md`: 「昇格の手順は leet-promote スキル」→ `leetcode` スキルの `promote.md`、`leet2md.py` → 取得スクリプト
- leet `README.md`: 学習の流れのコマンド例（`just lc`）と「エージェント用スキル」の表（旧スキル名が使えなくなる旨）
- leet `tools/lint_repo.py` の docstring（検査対象の追加）
- ルート `plans/AGENTS.md`: 「使えるスキル」

## 実行中に判明した変更

- leet `AGENTS.md` の「leet2md.py」節は丸ごと消さず、NeetCode 部分を「NeetCode の問題の取得（neetcode スキルへ移すまでの記録）」節として残した。Step2 で `neetcode/fetch.md` へ移して節を消す（Step2 に反映済み）
- `just lc` は `lint` の後ろに置いた（justfile の先頭レシピが `just` の既定になるため）
- 検証: 新 `fetch.py` の標準出力（言語指定あり・なし）と `-o` 出力が旧 `leet2md.py` の `two-sum` と完全一致。NeetCode の URL・`--neetcode` はエラーになる。`just lint` 0 エラー、スキルの `*.md` のリンク切れを検出することを確認

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: (1) 基準の出力を取る、(2) スキル作成と基準との diff、(3) 旧ファイル削除・参照の書き換え・lint の拡張・`just lint`。コミットは (3) の後に1回（push は Step2 の後。概要の「進め方」）。
