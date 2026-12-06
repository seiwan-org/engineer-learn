---
type: Plan
status: implementing-in-progress
---

## 実装ステータス

- [x] [01-git-foundation.md](01-git-foundation.md) — 各サブフォルダとルートを Git 管理下に置き、サブモジュール化する
- [x] [02-common-baseline.md](02-common-baseline.md) — 3リポジトリ共通の最低限の規約（共通ベースライン）を決め、concepts をそれに揃える
- [ ] [03-leet.md](03-leet.md) — leet を「個人の作業は Git 外、ベストプラクティスだけ Git 管理」に作り替える
- [ ] [04-design.md](04-design.md) — design を「読み物」と「練習」に分け、練習を自由回答＋AI フィードバック形式にする
- [ ] [05-root-readme.md](05-root-readme.md) — ルートの README / AGENTS.md でリポジトリ全体を説明する

# engineer-learn 再編プラン - 概要

## 要件

- `concepts`・`design`・`leet` をそれぞれ独立したサブモジュールにする。サブフォルダ単体で開いて作業できること（`.claude/`・`AGENTS.md` はサブフォルダ直下に置く）。
- 3リポジトリに最低限の統一性を持たせる。特に **leet・design で、Git 管理しているファイルの作成者が分かる**こと。
- leet: 各自の作業（問題文・方針・解答・講評）は Git 外に置き、残すべきベストプラクティスだけを Git 管理にする。
- design: 読み物と練習を明確に分ける。練習は回答指針を細かく決めず、ユーザーが自由に回答し、AI がその都度フィードバック・追加課題を出す形にする。
- ルートの README でリポジトリ全体の概要を軽く説明する。

## 現状（調査結果の要約）

| フォルダ | 現状 | 主な問題 |
| --- | --- | --- |
| `concepts/` | 最も新しく整っている。README（人）/ AGENTS.md（エージェント）/ `CLAUDE.md`=`@./AGENTS.md`、`knowledge/`（長期）と `scratch/`（短期）の分離、frontmatter `authors`/`author`、`just lint`（`tools/lint_repo.py`）、`.claude/skills/` の自作スキル、`plans/` 導入済み | `.agents/skills` のシンボリックリンクがテキストファイルになっている |
| `leet/` | `leet2md.py` で問題フォルダを作り、`problem.md`/`approach.md`/`solution-*.py` に AI 講評を日付追記。`notes/` に共通ノート | 個人の作業（`problems/`）と共有ノートが同じ Git 管理下。作成者情報が一切ない。lint・スキルなし |
| `design/` | quiz / walkthroughs / builds / spotlights / docs の5分類。書式の正本が**フォルダ外**の `core/applied-quiz`（AI-templates リポジトリ）にあり、lint も外部スクリプト | 単体では規約が読めない・検査できない。回答指針（設問・ヒント・見出し・status）が細かく、解くのが負担。読み物と練習が混在。作成者情報なし。`.agents/skills` が外部の絶対パスへのリンク。`docs/` が concepts の `knowledge/db` と役割重複 |
| ルート | Git 未初期化（サブフォルダも全て未初期化）。`plans/` はテンプレートをそのままコピーしたもの | README なし |

## 実装ステップ

1. [01-git-foundation.md](01-git-foundation.md) — 作業履歴を失わないため、最初に各サブフォルダを現状のままコミットし、ルートにサブモジュールとして登録する
2. [02-common-baseline.md](02-common-baseline.md) — concepts のやり方を基準に共通ベースラインを決め、concepts の小さなずれを直す。共通スキル（`web-lookup`・`diagram`）を leet・design に配る
3. [03-leet.md](03-leet.md) — `problems/` を Git 外の作業場にし、Git 管理の `solutions/` と `notes/` に作成者 frontmatter を付ける。講評・昇格のスキルと lint を足す
4. [04-design.md](04-design.md) — `reading/`（読み物）と `practice/`（練習のお題）と Git 外の `workspace/`（自分の回答）に再編し、外部の `core/applied-quiz` 依存を切る
5. [05-root-readme.md](05-root-readme.md) — ルート README・AGENTS.md・plans の後片付け

ステップ 3 と 4 は互いに独立しており、順不同で進めてよい（どちらもステップ 2 の共通ベースラインに依存する）。

## 主要な決定事項

| 決定 | 理由 |
| --- | --- |
| 統一の基準は concepts の仕組みにする | 3つの中で最も新しく、作成者の記録・人とエージェント向け文書の分離・lint が揃っている |
| 統一は「最低限」にとどめ、各リポジトリの中身の構成は独自のままにする | 学ぶ対象（概念・設計・アルゴリズム）で活動の形が違う。揃えるのは入口ファイル・作成者・Git 外の作業場・AI フィードバックの書き方・lint の呼び方だけ |
| 共通ベースラインの正本はルートに置かず、各サブリポジトリの AGENTS.md にそれぞれ書く | サブフォルダ単体で開く運用なので、ルートのファイルはエージェントに読まれない。ルート README には一覧として要約だけ載せる |
| 作成者は「人ごとのフォルダ」ではなく frontmatter の `authors` で残す。値は `git config user.name` | concepts と同じ。フォルダで分けると共有物が人ごとに散らばる |
| 個人の作業は各リポジトリ内の Git 管理外フォルダに置く（leet は `problems/`、design は `workspace/`）。共有する価値があるものだけ「昇格」して Git 管理の場所へ書き直す | ユーザーの「各自の作業は Git 外・ベストプラクティスだけ Git 管理」の徹底。Git 外なら作成者の区別も不要になる |
| concepts の `scratch/` は Git 管理のまま残す（例外） | 作成者・日付付きで共有し、git 履歴に残してから消す設計になっている |
| design の `docs/`（技術そのものの解説）は concepts の `knowledge/` へ移す | 「技術の概念の解説」は concepts の役割。design はシステム設計に絞る |
| concepts は既存 `seiwan-org/concepts` の履歴を引き継ぐ。design・leet は新規の初回コミットから始める | concepts は作業履歴を失わないため。design・leet の旧 `fdshg693/*` はユーザーが削除するので引き継がない（2026-12-06 ユーザー指示） |
| LeetCode / NeetCode の問題文は Git に入れない。Git 管理側は問題へのリンクと要約だけ | 問題文は第三者の著作物。`leet2md.py` で各自がいつでも取得できる |
| design の練習の正本は「お題（状況・要件・規模）」だけにし、設問・回答の型・status 管理はやめる | 回答指針が細かいことが解く負担になっている。観点が欲しい人向けには折りたたみのヒントだけ残す |

## 変更/新規ファイル一覧

（詳細・読むべきファイルは各ステップを参照）

### 新規

- GitHub: `seiwan-org/design`・`seiwan-org/leet`・`seiwan-org/engineer-learn`（public）
- ルート: `.git/`、`.gitmodules`、`.gitignore`、`README.md`、`AGENTS.md`、`CLAUDE.md`
- 各サブフォルダ: `.git/`（`concepts`・`design`・`leet`）
- leet: `.gitignore`、`justfile`、`tools/lint_repo.py`、`solutions/`（`README.md`・`AGENTS.md`・`CLAUDE.md`・昇格した解法）、`.claude/skills/{leet-review,leet-promote,web-lookup,diagram}/`、`.agents/skills`
- design: `reading/`、`practice/`、`justfile`、`tools/lint_repo.py`、`.claude/skills/{design-practice,web-lookup,diagram}/`
- concepts: `knowledge/` 配下に design の `docs/` から移すトピック

### 変更

- leet: `README.md`、`AGENTS.md`、`CLAUDE.md`、`leet2md.py`（必要なら）、`notes/**/*.md`（frontmatter 追加）
- design: `README.md`、`AGENTS.md`、`.gitignore`、`.agents/skills`、`.claude/skills/marp-deck/`（パス参照の確認）
- concepts: `README.md`、`AGENTS.md`、`.agents/skills`、`knowledge/README.md`・分野の `topics.yaml`
- ルート `plans/`: `README.md`（テンプレート用なので削除）、`AGENTS.md`（「導入先固有の運用」節）

### 削除・移動

- design: `quiz/`・`builds/`・`spotlights/`・`walkthroughs/`・`docs/`（中身は `reading/`・`practice/`・`workspace/`・concepts へ移す。詳細は Step 4 の振り分け表）

## ルール更新ポイント

- 各サブリポジトリの `AGENTS.md`（Step 2〜4）: 「共通ベースライン」節を同じ文面で置く。差分は各リポジトリ固有の節に書く
- `leet/solutions/AGENTS.md`（Step 3, 新規）・`design/reading/AGENTS.md`・`design/practice/AGENTS.md`（Step 4, 新規）: フォルダごとの書き方
- 各リポジトリの `tools/lint_repo.py`（Step 2〜4）: AGENTS.md の規約を機械検査する。規約とスクリプトは同じコミットで直す（concepts の既存ルール）
- ルート `AGENTS.md`・`plans/AGENTS.md`「導入先固有の運用」（Step 5）

## ユーザー確認済みの事項（2026-12-06）

1. **リモート**: `https://github.com/seiwan-org/{フォルダ名}`、すべて public。ルートは `seiwan-org/engineer-learn`。
   - 調査で判明: `seiwan-org/concepts` は既に存在（31コミット）。ローカル `concepts/` はその最新コミット `197ce94` に手元の追記（`knowledge/db/index/02-clustered.md`・`06-lsm-tree.md` の加筆、`scratch/2026-12/`）が乗った状態。
   - 旧リポジトリ `fdshg693/design`（1コミット・旧構成）・`fdshg693/leet`（1コミット）が存在。ユーザーが削除するため引き継がない（2026-12-06 ユーザー指示）。
2. **concepts の `scratch/`**: Git 管理のまま残す（推奨どおり）。
3. **design の `docs/`**: concepts の `knowledge/` へ移す（推奨どおり）。
4. **既存ファイルの `authors`**: すべてユーザー本人。値は concepts の既存表記に合わせて `seiwan`。
5. **履歴**: design の初回コミットに学習者の答えが入ってよい。

## 進め方

- **TODO化**: ステップ一覧の各項目を1つの TODO にする。Step 3・4 は中の「やること」の箇条書きを1コミット単位の TODO に分ける。実行主体・粒度は各ステップファイルの「進め方」に書く。
- **Git の使い方**: Step 1 以降、各「やること」が終わるたびにそのサブリポジトリでコミットする。移動は `git mv` で行い、履歴を追えるようにする。
- **着手条件**: [プランレビュー](../guides/plan-writing.md#プランレビューサブエージェントに1回依頼する必須)を1回受けてから `ready` にし、`snapshot/` を取る。
