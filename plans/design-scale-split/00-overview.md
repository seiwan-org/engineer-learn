---
type: Plan
status: implementing-done
---

## 実装ステータス

- [x] [01-design-move-and-lint.md](01-design-move-and-lint.md) — design: ファイルを system/・code/ へ移し、パスの規約と lint を同じコミットで追従させる
- [x] [02-design-rules.md](02-design-rules.md) — design: 「設計判断の練習」への役割の変更、system / code の定義、スキルの進め方を書く
- [x] [03-concepts-path-refs.md](03-concepts-path-refs.md) — concepts: design の読み物を指すパス表記を `reading/system/` に直す
- [x] [04-root-readme-and-refs.md](04-root-readme-and-refs.md) — ルート: README の design の説明を直し、サブモジュールの参照を更新する

# design を system / code の2規模に分ける 実装プラン - 概要

## 要件

- design リポジトリの範囲を「システム設計」から「設計判断の練習」に広げ、規模で **system**（複数の部品が同時に動く設計）と **code**（1つのアプリ・モジュールの中の設計判断と技術採用）に分ける。
- `practice/`・`answers/`・`reading/` の3つすべてで、規約上の置き場所を `{フォルダ}/{scale}/{slug}`（`scale` は `system` か `code`）にする。規模のフォルダは中身ができたときに作る。今の React のお題2つ（`react-search-list`・`react-server-components-dashboard`）は `practice/code/` へ、それ以外は `system/` へ移す。
- 規約・lint・スキル・一覧と、ほかのリポジトリからの参照（concepts の本文、ルート README）を新しい配置に揃える。

## 実装ステップ

1. [01-design-move-and-lint.md](01-design-move-and-lint.md) — design: `git mv` で移し、相対リンク・一覧・`tools/lint_repo.py`、各 AGENTS.md のパスの規約を新しい配置に合わせる（design で1コミット。共通ベースライン 7）
2. [02-design-rules.md](02-design-rules.md) — design: 役割・system / code の定義・README・design-practice / marp-deck / diagram スキルを直す（design で1コミット）
3. [03-concepts-path-refs.md](03-concepts-path-refs.md) — concepts: `design リポジトリの reading/{slug}/…` の表記を直す（concepts で1コミット）
4. [04-root-readme-and-refs.md](04-root-readme-and-refs.md) — ルート: README を直し、push 済みの design・concepts を参照に取り込む（ルートで1コミット）

## 主要な決定事項

| 決定 | 理由 |
| --- | --- |
| 新しいサブモジュールを作らず、design の中で `system/`・`code/` に分ける | お題 → 回答 → フィードバック → 昇格の流れ・スキル・`workspace/` がそのまま使える。4つ目の共通ベースラインを持つ手間に見合わない |
| 技術採用を3つ目の区分にせず、判断の範囲で system / code に振り分ける | 区分を増やすと振り分けで迷う。アプリ内のライブラリ選定は code、メッセージ基盤の選定は system |
| `reading/` も今のうちに `system/` へ移す（`reading/code/` は最初の題材を足すときに作る） | 3フォルダで同じ形にしておくと、規約・lint・スキルの説明が1通りで済む。題材が増えてから移すほうが直すリンクが多い |
| AGENTS.md は今までどおり `practice/`・`answers/`・`reading/` の直下だけに置き、規模ごとには置かない | 書き方は system と code で同じ。違いは節1つで足りる（共通ベースライン 1「書き方が違うフォルダだけ」） |
| slug は system / code をまたいで一意にし、lint で検査する（practice・reading とも）。answers・reading の規模は元のお題と同じにする | `workspace/{slug}/` は平らなまま残すため。規模の区分を workspace に持ち込まない |
| パスに関わる規約（各 AGENTS.md の置き方・当てはめ表・workspace 節・更新する一覧）は lint と同じ Step1 のコミットで直す | 共通ベースライン 7「規約を変えたら、スクリプトも同じコミットで直す」 |
| 一覧の README は各フォルダに1つのまま、中を「system」「code」の節に分ける | 入口を増やさない |
| 別リポジトリに分ける目安（回答に動くコード・テスト・pnpm プロジェクトが要るようになったら）を design/AGENTS.md に1行残す | 将来 `code/` をそのまま移す判断を、そのときの思いつきにしない |

## 変更/新規ファイル一覧

（各ファイルの詳細・読むべき既存ファイルは各ステップを参照）

### 新規

- なし（フォルダ `practice/system/`・`practice/code/`・`reading/system/` は `git mv` で生まれる。`reading/code/`・`answers/{scale}/` は規約だけ決め、中身ができたときに作る）

### 変更

- design: `practice/*.md`（移動）、`reading/*/`（移動）、`reading/**/*.md`（相対リンク）、`practice/README.md`・`reading/README.md`・`answers/README.md`、`tools/lint_repo.py`
- design: `AGENTS.md`・`README.md`・`practice/AGENTS.md`・`answers/AGENTS.md`・`reading/AGENTS.md`、`.claude/skills/design-practice/SKILL.md`・`.claude/skills/marp-deck/SKILL.md`・`.claude/skills/diagram/SKILL.md`
- concepts: `knowledge/` のうち design の読み物のパスを書いた8ファイル
- ルート: `README.md`、サブモジュール参照 `design`・`concepts`

## ルール更新ポイント

- design の各 AGENTS.md のパスの規約（Step1）: `design/AGENTS.md` の当てはめ表（行 2〜5）・workspace 節・「書いた後に更新するもの」、`design/{practice,answers,reading}/AGENTS.md` の「置き方」と本文テンプレートのリンク。`tools/lint_repo.py` の docstring も同じコミット
- design/AGENTS.md「このリポジトリの役割」（Step2）: 役割を「設計判断の練習」に変え、system / code の定義・振り分けの基準・別リポジトリに分ける目安を書く
- design/practice/AGENTS.md（Step2）: code のお題の書き方の差分の節。reading/AGENTS.md: code の読み物の書式は最初の題材を作るときに決める、と1行
- design-practice スキル（Step2）: slug から規模を引く手順（`practice/*/{slug}.md` を探す。共有・昇格は同じ規模の下へ）
- 共通ベースラインの本文（1〜8）は変えない

## 進め方

- **TODO化**: ステップ一覧の各項目を1つの TODO にする（1ステップ = 対象リポジトリでの1コミット）。
- **ほかの人への影響**: 手元の `workspace/*/answer.md` の「お題: practice/{slug}.md」の行が古くなること、移動前のパスにお題を足した作業ブランチは lint エラーになることを、Step1 のコミットメッセージに書く。
- **push**: Step2 と Step3 の後に、design・concepts の push をユーザーに確認してから行う。Step4 は push 済みのコミットだけを参照に取り込む（ルート AGENTS.md「サブモジュールの扱い」）。
