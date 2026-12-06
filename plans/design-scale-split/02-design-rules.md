---
type: Plan Step
status: implementing-done
---

# Step 2: design の役割と system / code の定義をルール・README・スキルに書く

## やること

design の役割を「システム設計」から「設計判断の練習」に広げ、system / code の定義と振り分けの基準を AGENTS.md に書く。README を直し、スキルに規模を扱う手順を足す（パスの規約は Step1 で直してある）。`just lint` を通して design で1コミットにする。

## 読むべきファイル・実行推奨Grep

**直す文面の範囲をつかむため（優先度: 高）**

- 読む: `design/AGENTS.md` — 「このリポジトリの役割」（表と、concepts に置かないものの段落）、「workspace/」、「書いた後に更新するもの」、「このリポジトリでの当てはめ」表
- 読む: `design/practice/AGENTS.md`・`design/reading/AGENTS.md` — Step1 で直したパスの規約を前提に、code 向けの節をどこに足すか
- 読む: `design/.claude/skills/design-practice/SKILL.md` — `practice/{slug}.md`・`answers/{slug}/`・`reading/{slug}/` の表記、description の「system-design practice」、追加課題の観点表（system 向けの観点しか無い）
- Grep（design で、`workspace/`・`temp/` を除く）: `practice/\{slug\}|answers/\{slug\}|reading/\{slug\}|reading/<` — 取りこぼしの確認

**code のお題の書き方の差分を決めるため（優先度: 中）**

- 読む: `design/practice/code/react-search-list.md`・`react-server-components-dashboard.md` — 今の code のお題が「状況・要件・規模」にどう当てはまっているか（現状のコード抜粋を載せている）

## 触るファイル

### 変更

- `design/AGENTS.md` — 「このリポジトリの役割」: 役割を「設計判断を読んで練習する」に。system / code の定義表、技術採用は判断の範囲で振り分けること、別リポジトリに分ける目安を1行。「design はシステム設計に絞る」の段落を「技術の仕組みの解説は concepts、設計判断は design」に
- `design/README.md` — 題名「システム設計の学習」を「設計の学習」に、冒頭の説明に2つの規模を足す。`workspace/{お題}/` の説明は変えない。末尾「メモ」の「コードレベルのアーキテクチャについても踏み込む」は本文に取り込んで消す
- `design/practice/AGENTS.md` — 「code のお題」の節: 規模は件数・画面数など、問題のある現状コードの抜粋を載せてよい（答えの方向が分かる書き方は今までどおり書かない）、`focus` にはライブラリ・機能名を書いてよい
- `design/reading/AGENTS.md` — code の読み物の書式（`{軸}.md` などは system 前提）は最初の題材を作るときに決める、と1行
- `design/.claude/skills/design-practice/SKILL.md` — パス表記。お題は `practice/*/{slug}.md` で探し、共有（`answers/`）・昇格（`reading/`）はお題と同じ規模の下に置く手順。回答の雛形の「お題: practice/{scale}/{slug}.md」。description を「design practice (system or code scale)」に、追加課題の観点表に code 向けの行（例: 件数が100倍・同時操作・依存ライブラリのメジャー更新・SSR/CSR の変更）を足す
- `design/.claude/skills/marp-deck/SKILL.md` — `reading/<題材>/deliverables/` を `reading/<規模>/<題材>/deliverables/` に
- `design/.claude/skills/diagram/SKILL.md` — 例のパス `reading/some-page.md` は例示なので、気になるなら `reading/system/…` にする（任意）

## 決定事項・注意点／落とし穴

| 決定 | 理由 |
| --- | --- |
| 定義: system は「複数の部品（サービス・キュー・ストレージ・ネットワーク）が同時に動いて成り立つ設計」、code は「1つのアプリ・モジュールの中の設計判断（状態の置き場所、分割、API・型の形、ライブラリ・フレームワークの採用）」 | 振り分けで迷わない一文にする |
| 迷ったら「判断を変えたときに影響が及ぶ範囲」で決める（1つのアプリの中で閉じるなら code） | 技術採用のお題の振り分け基準 |
| リポジトリ名 `design` と GitHub 上の説明は変えない | 名前の変更は参照を壊す。範囲の説明は README で足りる |
| code の追加課題の観点はスキルの表に行を足すだけにする | フィードバックの流れは同じ。別スキルにしない |

- 注意: design/AGENTS.md の「共通ベースライン」本文（1〜8）は変えない。直すのは「このリポジトリでの当てはめ」表だけ（3リポジトリで文面を揃える約束があるため）。
- 注意: 依頼者が `authors` にいない共有物を大きく書き換えるときは先に確認（共通ベースライン 3）。対象はルール・README・スキルでパス表記中心なので該当しない見込みだが、`git log` で作成者を確認する。

## ルール更新ポイント

- このステップ自体がルール更新。格納先は `design/AGENTS.md`（役割・定義）、`design/{practice,answers,reading}/AGENTS.md`（置き方）、`design/.claude/skills/design-practice/SKILL.md`（進め方）。

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: 「AGENTS.md・README」「practice・reading の AGENTS.md」「スキル3つ」の3項目。`just lint` を通して design で1コミット。コミット後、design の push をユーザーに確認する。

## 実行中に判明した変更

- code の追加課題は既存の表に行を足さず、表の下に code 向けの別表を置いた（列が system と重なるため）。design `f6feddb`・`3e08963`（「規模で分けるのは practice・answers・reading、workspace は分けない」と明記）。詳細は [progress/02-design-results.md](progress/02-design-results.md)。
