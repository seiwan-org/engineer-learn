---
type: Plan Step
status: implementing-done
---

# Step 5: ルートの README と後片付け

> [03-leet.md](03-leet.md)・[04-design.md](04-design.md) の両方が終わってから行う（各リポジトリの最終的な構成を README に書くため）。

## やること

1. ルートに `README.md` を書く。リポジトリの目的、3つのサブモジュールの役割と入口、clone の仕方（`--recurse-submodules`）、共通ベースラインの要約。
2. ルートに `AGENTS.md`・`CLAUDE.md` を置く。中身は最小限: サブモジュール運用の手順と、リポジトリをまたぐ作業のプランは `plans/AGENTS.md` に従うこと。
3. ルート `plans/` の後片付け: テンプレート用の `plans/README.md` を削除し、`plans/AGENTS.md`「導入先固有の運用」に使えるスキルを書く。
4. 3リポジトリの AGENTS.md の「共通ベースライン」節の文面が一致しているか比べる。
5. ルートでサブモジュールの参照を最新に更新してコミットする。

### README の骨子

```markdown
# engineer-learn

エンジニアとしての学習記録を置くリポジトリ。分野ごとにサブモジュールに分かれていて、ふだんはサブモジュールのフォルダだけを開いて作業する。

| サブモジュール | 学ぶもの | 主な活動 |
| --- | --- | --- |
| concepts | 技術の概念 | 解説を読む・書く（knowledge）、短期メモ（scratch） |
| design   | システム設計 | 完成設計を読む（reading）、お題に自由回答して AI のフィードバックを受ける（practice） |
| leet     | アルゴリズム（LeetCode, Python） | 問題を解いて講評を受ける（Git 外）、残す解法を solutions へ |

## 使い始める（clone・サブモジュール）
## 3つに共通する約束（共通ベースラインの要約）
## このフォルダにあるもの（plans/ など）
```

## 読むべきファイル・実行推奨Grep

**最終的な構成を README に正しく書くため（優先度: 高）**

- 読む: `concepts/README.md`・`design/README.md`・`leet/README.md` — Step 2〜4 で書き直した後のもの
- 読む: `plans/README.md`「導入手順」 — 手順 3（ルート AGENTS.md に1行足す）と、README はコピーしないこと

**共通節の一致を確かめるため（優先度: 中）**

- 実行: 3つの `AGENTS.md` から「共通ベースライン」節を抜き出して diff する

## 触るファイル

### 新規

- `README.md`・`AGENTS.md`・`CLAUDE.md`（ルート）

### 変更

- `plans/AGENTS.md` — 「導入先固有の運用」節（`web-lookup`・`skill-tools-cli`、サブモジュールをまたぐプランの置き場所はルート `plans/`）
- `.gitmodules`／サブモジュールの参照

### 削除

- `plans/README.md` — テンプレートの人間向け説明。導入先にはコピーしない指示があるため

## 決定事項・注意点／落とし穴

- **README は「軽く」。** 各サブモジュールの詳細はそれぞれの README に任せ、ルートは役割の一覧と入口だけにする。
- ルートの AGENTS.md はサブモジュール単体で開いたときには読まれない。サブモジュールに必要なルールをここに書かない。
- ルートの `plans/` はリポジトリをまたぐ作業（今回のような再編）用。サブモジュール内だけの作業のプランは、そのサブモジュールの `plans/`（現状は concepts のみ）に置く。
- このプラン自体は完了記録を書いた後、[plan-execution.md「完了後の後片付け」](../guides/plan-execution.md#完了後の後片付け)に従って削除する。

## ルール更新ポイント

- ルート `AGENTS.md`（新規）: サブモジュール運用（サブリポジトリでコミット→ルートで参照を更新）、`plans/AGENTS.md` への導線
- `plans/AGENTS.md`「導入先固有の運用」: 使えるスキルとプランの置き場所

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: やること 1〜3 で1コミット、4・5 で1コミット。最後に `uv run plans/lint_plans.py plans` を実行する。
