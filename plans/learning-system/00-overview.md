---
type: Plan
status: implementing-in-progress
---

## 実装ステータス

- [x] [01-curriculum-ssot.md](01-curriculum-ssot.md) — 階層 YAML（SSOT）の形と分類案を決め、検査・配布スクリプトを作る
- [x] [02-concepts-reorg.md](02-concepts-reorg.md) — concepts の knowledge を「分野 > 単元 > トピック」の3段に再編する
- [x] [03-design-reorg.md](03-design-reorg.md) — design の reading・practice・answers を同じ3段に再編する
- [x] [04-learning-records.md](04-learning-records.md) — ルートに learning/ を作り、学習記録の書式と現状把握・次の題材提案のスクリプトを作る
- [ ] [05-learning-skill.md](05-learning-skill.md) — 理解度テスト・採点・次の題材提案を AI が回すスキルとルールを書く

# 学習システム導入 実装プラン - 概要

## 要件

- 読み物中心の教材（concepts の解説・design の読み物とお題）に対し、少ないコストで「理解度のテスト」と「次に読むものの提案」ができるようにする。
- 記録は Markdown とその frontmatter だけで持つ（SQLite などは使わない）。AI はスクリプトで frontmatter を集計して現状と次の題材を把握する。
- トピックの階層（分野 > 単元 > トピック）と順序・前提をルートの YAML 1つで定義し（SSOT）、concepts・design のフォルダ構造をそれに合わせる。
- 学習記録はルートの `learning/` に、トピックごとのフォルダを切って置く。中にトピック共通の記録と、ユーザーごとの独立したファイルを持つ。

## 実装ステップ

1. [01-curriculum-ssot.md](01-curriculum-ssot.md) — `learning/curriculum.yaml` の形・分類案（ユーザー確認）・検査と配布（生成コピー）のスクリプト
2. [02-concepts-reorg.md](02-concepts-reorg.md) — concepts の再編（フォルダ移動・リンク書き換え・`build_index.py`/`lint_repo.py`・ルール・スキル）
3. [03-design-reorg.md](03-design-reorg.md) — design の再編（規模 system/code を YAML 属性へ・一覧の生成化・`lint_repo.py`・ルール・スキル）
4. [04-learning-records.md](04-learning-records.md) — `learning/` の記録の書式と `learn.py`（start / status / next / due / lint）・ルートの `justfile`
5. [05-learning-skill.md](05-learning-skill.md) — ルートのスキル `learning`（読了の記録・テスト出題・採点・提案）とルート README・AGENTS の更新

Step2 と Step3 は別サブモジュールなので並行してよい。どちらも Step1 の完了（分類案の確定と `sync`）が前提。Step4 は Step1 の後ならいつでもよいが、実データで確かめるため Step2・3 の後に行う。

## 主要な決定事項

| 決定 | 理由 |
| --- | --- |
| 階層の正本はルートの `learning/curriculum.yaml` 1つ。サブモジュールへは `just sync` で自分の木だけを生成コピーして配る（シンボリックリンクにしない） | サブモジュール単体の clone や Windows（design の協力者）でも壊れない。コピーは生成物として手で直さない |
| 階層は「分野 > 単元 > トピック」の3段で、フォルダもこの3段にそろえる | トピック数が増えても一覧が崩れず、単元の中の並び順で学ぶ順を表せる |
| concepts と design は YAML の中で別の木にする。木をまたぐ前提は `requires` で張る | 両リポジトリで分野名をそろえる必要がなく、「design のお題の前に concepts の解説」を表せる |
| 順序は「単元内の並び順」と「`requires`（前提トピック）」の2つだけで表す | トピックと現状を1対1で結ぶだけだと対応が無限に増え、順に学べない。並び順と前提があれば次の候補を機械的に絞れる |
| design の規模（system / code）はフォルダから外し、トピックの属性 `scale` にする | 3段のフォルダと二重の分類にしない。一覧と lint は属性で分ける |
| design では同じ slug の読み物とお題を1トピックにまとめる（例: `live-ticket-sales`） | トピック ID と記録パスが衝突しない。「読む → 練習する」を1トピックで表せる |
| 正本に未登録の新トピック・お題は各サブモジュールの `inbox/` に置け、lint は警告にとどめる | サブモジュールを単体で開く人（design の協力者など）も書き始められる。登録はルートで行う |
| design の `answers/` も `practice/` と同じ3段に移す | lint の「お題と回答の対応」をそのまま保てる |
| 学習記録は Git 管理し、ユーザーごとに独立したファイルにする。ファイル名は `git config user.name` を小文字にしたもの | 進捗を共有でき、AI が全員分を集計できる。`Se4ki6`/`se4ki6` のような表記ゆれでファイルが分かれないようにする |
| 学習記録は教材の隣ではなく `learning/topics/{repo}/{分野}/{単元}/{トピック}/` に置き、最初に学び始めたときに作る | 教材リポジトリを汚さない。全トピック分の空フォルダを先に作らない |
| 理解度テストは Markdown で完結させる（AI が記録ファイルに出題 → 本人が記述で回答 → AI が採点して frontmatter を更新） | 追加の仕組みが要らない。`interactive-learning`（ブラウザのクイズ）は使わない |
| 学習システムはルートを開いて使う（スキルもルートに置く） | 記録と正本がルートにあるため。サブモジュールを単体で開いたときは従来どおりの読み書きだけ |
| leet は対象外 | 独自の解答記録・復習日の仕組み（`problems/log.csv`）が既にある。必要になったら別プラン |

## 変更/新規ファイル一覧

（各ファイルの役割・読むべき既存ファイルは各ステップを参照）

### 新規

- `learning/curriculum.yaml` — 階層の正本
- `learning/README.md`・`learning/AGENTS.md`・`learning/CLAUDE.md` — 学習システムの使い方とルール
- `learning/tools/curriculum.py` — 正本の検査と、サブモジュールへの生成コピー
- `learning/tools/learn.py` — 記録の作成（start）・現状把握（status）・次の題材提案（next）・復習期限（due）・テスト結果からの復習日（review）・記録の検査（lint）
- `learning/learners/{user}.md`・`learning/topics/...` — 学習記録（Step4 でサンプル1件）
- `justfile`（ルート）
- `.claude/skills/learning/SKILL.md`（ルート）と `.agents/skills` のリンク
- `concepts/knowledge/curriculum.yaml`・`design/curriculum.yaml` — 生成コピー

### 変更

- concepts: `knowledge/` 配下の全トピックの移動、`scratch/` からのリンク、`tools/build_index.py`・`tools/lint_repo.py`、`AGENTS.md`・`knowledge/AGENTS.md`・`knowledge/README.md`・分野 `README.md`・`scratch/AGENTS.md`、`.claude/skills/{knowledge-topic,scratch-note,diagram}/SKILL.md`、`justfile`。分野ごとの `topics.yaml` は削除
- design: `reading/`・`practice/`・`answers/` 配下の全ファイルの移動（Git 外の `deliverables/` なども手で）、`tools/lint_repo.py`（一覧生成の追加）、`AGENTS.md`・`README.md`・`reading|practice|answers/{AGENTS,README}.md`、`.claude/skills/{design-practice,marp-deck,diagram}/SKILL.md`、`justfile`
- ルート: `README.md`（Step3 で design のパス、Step5 で学習システム）・`AGENTS.md`・`.gitignore`（`.skill-tools/`）

## ルール更新ポイント

- ルート `AGENTS.md`（Step1・5）: `learning/` の役割、`curriculum.yaml` が concepts・design の階層の正本であること、トピックの追加・移動はルートで正本を直して `just sync` すること
- `learning/AGENTS.md`（Step4 新規）: 記録の置き場所・frontmatter・追記の作法
- concepts `AGENTS.md`・`knowledge/AGENTS.md`（Step2）: 2段→3段、`topics.yaml` 廃止と生成コピーの扱い
- design `AGENTS.md`・各フォルダ `AGENTS.md`（Step3）: 規模を属性へ、3段のパス、一覧の生成
- 共通ベースラインは変えない（ルートは4リポジトリの外。人ごとのファイルを持つのは `learning/` だけの例外として `learning/AGENTS.md` に理由を書く）

## 進め方

- **TODO化**: ステップ一覧の各項目を1つの TODO にする。各ステップの実行主体・TODO 粒度は各ステップファイルの「進め方」節に書く。
- **コミット**: サブモジュールを変えたら、サブモジュールでコミット・push してからルートで参照を更新してコミットする（ルート [AGENTS.md](../../AGENTS.md)「サブモジュールの扱い」）。
