---
type: Plan Step
status: implementing-done
---

# Step 2: 共通ベースラインを決め、concepts を揃える

> [01-git-foundation.md](01-git-foundation.md) の続き。Step 3（leet）・Step 4（design）はここで決めた共通ベースラインに合わせる。

## やること

1. 3リポジトリ共通の「共通ベースライン」を決め、`concepts/AGENTS.md` に「共通ベースライン」節として書く（leet・design には Step 3・4 で同じ文面を置く）。
2. concepts の小さなずれを直す（`.agents/skills`、README のスキル表、ルール文面の整理）。
3. 共通スキル `web-lookup`・`diagram` を `skill-tools` で leet・design にも配る。

### 共通ベースライン（案）

各リポジトリから取り込むベストプラクティスを、次の8項目にまとめる。

| # | 項目 | 内容 | 出どころ |
| --- | --- | --- | --- |
| 1 | 入口ファイル | `README.md`（人向け: 何があり、どう使うか）/ `AGENTS.md`（エージェント向けルール。冒頭で README を指す）/ `CLAUDE.md`（`@./AGENTS.md` の1行だけ）。下位フォルダに AGENTS.md を置くのは書き方が違うフォルダだけ | concepts |
| 2 | 置き場所の3分類 | 「Git 管理の共有物（長く残す）」「Git 外の個人の作業場」「生成物・一時ファイル（`temp/`）」をトップフォルダで分ける | concepts の knowledge/scratch、ユーザー要件 |
| 3 | 作成者 | Git 管理の共有物には frontmatter `authors: [...]`・`created`・`updated`（YYYY-MM-DD）。値は `git config user.name`。人ごとのフォルダは作らない。依頼者が `authors` にいない共有物を大きく書き換えるときは先に確認する | concepts |
| 4 | 昇格 | 個人の作業から共有物へは「昇格」で移す。昇格は書き直し（コピーではない）で、共有物の書式に合わせる | concepts の scratch→knowledge |
| 5 | AI フィードバックの書き方 | 学習者の文面・コードは書き換えない。講評は末尾の欄へ日付見出しで追記（Markdown: `### YYYY-MM-DD`、コード: `# --- YYYY-MM-DD ---`）。答えをいきなり出さずヒントから。関連する共有ノート・解説があればリンク | leet |
| 6 | 図と調査 | 図は Mermaid を基本にし、`diagram` スキルに従う。調べ物は `web-lookup` スキル。仕様・数値には出典 URL と前提を添える | concepts・design |
| 7 | 検査 | `just lint` で `tools/lint_repo.py`（PEP 723・`uv run`）を実行し、作業の最後にエラー0にする。規約を変えたらスクリプトも同じコミットで直す | concepts |
| 8 | スキルの置き場所 | 実体は `.claude/skills/`、`.agents/skills` はそこへの相対シンボリックリンク。既製スキルは `skill-tools` で入れてコミットし、`.skill-tools/` はコミットしない | concepts |

ルールには「理由」を1行添える（design の不変条件の書き方）。

## 実行中に判明した変更

- **`diagram` は skill-tools のカタログに無い**（concepts が `writing-mermaid-diagrams` を改造した自作スキル）。skill-tools では配らず、concepts からコピーし、concepts 固有の置き場所（knowledge/・scratch/・imagegen-cli）の記述だけを外した版を leet・design に置いた。描き方の正本は concepts。leet・design には `just mermaid` だけの `justfile` を先に作った（Step 3・4 で `lint` を足す）。
- `leet/.agents/skills`（Step 3 の予定）はスキルを入れたこのステップで先に張った。
- `concepts/tools/lint_repo.py` に「ルート AGENTS.md の冒頭行で README.md を指す」検査を足した。README のスキル表に `web-lookup` が無かったので足し、既製/自作の区別を書いた。
- `web-lookup` は leet・design に v1.4.1 が入った。concepts は v1.4.0 のまま（更新は seiwan が `skill-tools` で行う方針どおり、このステップでは触らない）。
- **`just mermaid` はこの Windows 環境で動かない**（`pnpm dlx` が puppeteer のビルドスクリプトを拒否し、全図が「文法エラー」になる。concepts でも同じ）。スクリプトの Windows 対応は別作業。図を足す Step 3・4 では VS Code のプレビューで目視確認する。
- コミット: concepts `a0e4210`、leet `bc51336`、design `f06ac70`（push は未実施）。

## 読むべきファイル・実行推奨Grep

**基準にする規約を確認するため（優先度: 高）**

- 読む: `concepts/AGENTS.md`・`concepts/README.md` — 入口ファイルの書き方、ガードレール
- 読む: `concepts/knowledge/AGENTS.md`「`README.md` の frontmatter」 — `authors`/`created`/`updated` の定義
- 読む: `concepts/tools/lint_repo.py` 冒頭の docstring — 何を検査しているか（Step 3・4 の lint の雛形にする）
- 読む: `leet/AGENTS.md`「AI 講評の書き方」 — 項目 5 の元
- 読む: `design/AGENTS.md`「不変条件」 — ルールに理由を添える書き方

**スキル配布の手順を確認するため（優先度: 中）**

- スキル: `skill-tools-cli` — `web-lookup`・`diagram` を配る手順、`.skill-tools/` の扱い
- 読む: `concepts/.claude/skills/diagram/SKILL.md` — concepts 固有のパス（`just mermaid`・`knowledge/`）に依存していないか

## 触るファイル

### 変更

- `concepts/AGENTS.md` — 「共通ベースライン」節を追加。既存の「ガードレール」と重なる行は共通節へ寄せる
- `concepts/README.md` — スキル表の説明を共通ベースラインに合わせて確認（大きくは変えない）
- `concepts/.agents/skills` — Step 1 で張り替え済みか確認
- `concepts/tools/lint_repo.py` — 共通ベースラインの機械検査できる部分（入口ファイル3点、`CLAUDE.md` が1行）が既に入っていることを確認。足りなければ追加

### 新規

- `leet/.claude/skills/web-lookup/`・`leet/.claude/skills/diagram/`
- `design/.claude/skills/web-lookup/`・`design/.claude/skills/diagram/`

## 決定事項・注意点／落とし穴

- **共通節はルートではなく各リポジトリの AGENTS.md に同じ文面で置く。** サブフォルダ単体で開くとルートは読まれないため。3つで文面がずれないよう、Step 5 で目視で比べる（自動同期の仕組みは作らない。3ファイル・8項目なので手で足りる）。
- **concepts の中身の構成（knowledge/scratch）は変えない。** 基準にするリポジトリなので、変えるのはずれの修正だけ。
- `diagram` スキルが `just mermaid` や concepts 固有パスを前提にしていたら、配布先では検査コマンドの部分を justfile に足すか、その節を使わない旨を README に書く。スキル本体は書き換えない（更新は skill-tools 側で行う方針のため）。
- `scratch/` は Git 管理のまま残す（ユーザー確認済み）。共通ベースライン 2 の「Git 外の個人の作業場」の例外として、concepts の AGENTS.md に理由を1行書く（作成者・日付付きで共有し、履歴に残してから消す設計のため）。

## ルール更新ポイント

- `concepts/AGENTS.md`（このステップ）: 「共通ベースライン」節を新設。以後の正本の文面はここ（leet・design はこの文面をコピーする）

## 進め方

- **実行主体**: メインエージェント。スキル配布は `skill-tools-cli` スキルの手順に従う。
- **TODO化**: やること 1・2 で1コミット、3 で1コミット（リポジトリごと）。
