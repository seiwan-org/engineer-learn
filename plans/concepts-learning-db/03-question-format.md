---
type: Plan Step
status: planning-breakdown
---

# Step 3: 設問（問題集）の形式とパーサ

> [00-overview.md](00-overview.md) の続き。[02-concepts-format.md](02-concepts-format.md) の章 ID（`{slug}`）を参照する。Step2 と並行してよい。

## やること

テストに出す設問を、Git 管理の共有物として `learning/questions/{分野}/{単元}/{トピック}.md` に置く形式を決め、パーサ・検査（`learn.py lint` から呼ぶ）を書く。設問の中身の方針（資料 → 作業 → 短い答え、選択式・説明文を出さない、書き込む前の検査4項目）は、旧 `learning` スキルの `references/questions.md` を引き継ぐ。

形式の案（1ファイル = 1トピック。Markdown で書け、スクリプトが見出しで切れる）:

```markdown
---
topic: concepts/db/fundamentals/index
authors: [seiwan]
created: 2026-12-21
updated: 2026-12-21
---

# DB のインデックスの仕組み — 問題集

## Q composite-range: 複合インデックスで読む範囲

- 章: basics, covering
- 型: 追跡

### 資料

（表・箇条書き。解くのに要る事実を全部）

### 作業

- (a) …
- (b) …

### 正解

- (a) 5, 6
- (b) 1〜8

### 誤答と誤解

- (b) を 2, 5, 6, 8 → 条件に合う行だけを直接拾えると思っている

## よくあるつまずき

- …
```

- 設問 ID は `## Q {id}: {題}` の `{id}`（ファイル内で一意、英小文字ケバブ）。DB の答案はこの ID と、出題時点の設問本文のスナップショットを持つ（設問を後で直しても過去の答案が読める）。
- `章:` は章 ID のリスト。出題範囲（読んだ章）から候補を引くのに使う。
- 小問は `### 作業` の `- (a)` 形式。ブラウザは小問ごとに解答欄を出し、`### 正解`・`### 誤答と誤解` は画面にも CLI の出題出力にも出さない。
- `## よくあるつまずき` はトピック共通（旧 README の同名節を引き継ぐ）。

## 読むべきファイル・実行推奨Grep

**引き継ぐ設問方針を確認するため（優先度: 高）**

- 読む: `.claude/skills/learning/references/questions.md` — 狙い・使わない形式・作業の型・書き込む前の検査・見本
- 読む: `learning/topics/concepts/db/fundamentals/index/README.md`・`learning/topics/concepts/db/redis/basics/README.md` — 既存の問題集（新形式への移行対象）

**正本・章との突き合わせ方を確認するため（優先度: 中）**

- 読む: `learning/tools/curriculum.py` — 正本の読み込み関数（トピック ID の検証に再利用する）

## 触るファイル

### 新規

- `learning/questions/db/fundamentals/index.md`・`learning/questions/db/redis/basics.md` — 既存の問題集を新形式へ移したもの（形式の見本を兼ねる）
- `learning/app/questions.py` — 設問ファイルのパーサと検査（frontmatter・ID 一意・章 ID が実在・必須の小節）
- `learning/tests/test_questions.py`
- `.claude/skills/interactive-learning/references/questions.md` — 旧 `learning` スキルの同名ファイルを移し、ファイル形式の節を足す

### 変更

- `learning/AGENTS.md` — 「設問ファイル」の節（置き場所・形式・追記の作法: 末尾に足すだけ・並べ替えない・`updated`/`authors` 更新）
- `justfile` — `lint` に設問の検査（`uv run learning/app/questions.py check` 相当）を足す。Step4 で `learn.py lint` に取り込んだら置き換える。`test` レシピ（`learning/tests/` を走らせる）も足す

## 決定事項・注意点／落とし穴

- パスは repo 名を省いて `questions/{分野}/{単元}/{トピック}.md`（対象が concepts だけのため）。frontmatter の `topic` にはフル ID を書き、パスとの一致を検査する。
- 正解が Git 管理のファイルに載るので、学習者が見ようと思えば見える。これは許容し、画面・CLI の出題出力では隠す（旧方式でも採点後に README に書いていたのと同じ扱い）。
- 新しく作った設問は、採点後に「検査4項目」を通ったものだけを問題集へ足す（旧スキルと同じ）。出題時点では DB にだけある。転記の手間を省くため、Step4 の `test show --as-bank` がこの形式の Markdown 片を出す。
- パーサは設問ファイルの書き出し（Markdown 片の生成）も持ち、読み込み → 書き出しで内容が変わらないことをテストする。
- 正本でトピックを改名・移動したら設問ファイルも `git mv` する。lint は孤立した設問ファイルをエラーにする。

## ルール更新ポイント

- `learning/AGENTS.md`（このステップ）: 設問ファイルの形式。
- `.claude/skills/interactive-learning/references/questions.md`（このステップ）: 設問の作り方。

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: (1) 形式とパーサ・テスト、(2) 既存問題集の移行、を1コミットずつ。
