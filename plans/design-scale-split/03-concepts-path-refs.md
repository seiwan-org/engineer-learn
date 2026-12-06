---
type: Plan Step
status: implementing-done
---

# Step 3: concepts の中の design の読み物のパス表記を直す

## やること

concepts の `knowledge/` で、`design リポジトリの \`reading/{slug}/…\`` と書いた箇所を `reading/system/{slug}/…` に直す。concepts の `AGENTS.md`・`just lint` に従って concepts で1コミットにする。

## 読むべきファイル・実行推奨Grep

**直す箇所を洗い出すため（優先度: 高）**

- Grep（concepts で、`temp/` を除く）: `design リポジトリの \`reading/` — 現状8ファイル（`knowledge/db/postgres-overview/` の README・02〜06、`knowledge/db/valkey/README.md`、`knowledge/infra/ecs-task/01-overview.md`）
- Grep（concepts で）: `reading/[a-z-]+/` — 「design リポジトリの」が前に付かない書き方の取りこぼし確認

**規約を確かめるため（優先度: 中）**

- 読む: `concepts/AGENTS.md` — `updated` の更新要否・コミットの書き方・`just lint`

## 触るファイル

### 変更

- 上の Grep で見つかった `concepts/knowledge/**/*.md` — パス表記だけを直す

## 決定事項・注意点／落とし穴

| 決定 | 理由 |
| --- | --- |
| 中身・言い回しは変えず、パス表記だけを置き換える | 依頼者以外が書いた共有物を大きく書き換えないため（共通ベースライン 3） |
| frontmatter の `updated` は concepts の AGENTS.md の扱いに従う | パスだけの修正で `updated` を上げるかは concepts の規約次第 |

- 注意: これらは相対リンクではなく文字の表記なので、concepts の lint ではリンク切れとして検出されない。Grep の結果がすべてで、取りこぼしは目で確かめる。

## ルール更新ポイント

- なし（concepts の規約は変えない）。

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: 1項目。concepts で1コミット後、concepts の push をユーザーに確認する。
