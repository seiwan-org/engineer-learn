---
type: Plan Step
status: implementing-done
---

# Step 3: leet の再編（個人の作業は Git 外、ベストプラクティスだけ Git 管理）

> [02-common-baseline.md](02-common-baseline.md) の続き。[Step 4](04-design.md) とは独立。

## やること

1. `problems/` を **Git 外の個人の作業場**として位置づけ直す（Step 1 で `.gitignore` 済み）。流れ（`leet2md.py` → `problem.md` → `approach.md` → `solution-*.py` → AI 講評）は今のまま残す。
2. Git 管理の **`solutions/`** を新設する。1問1フォルダで、残すべきベストプラクティス（要点・解法コード・落とし穴）だけを置く。
3. `notes/` の各ノートに作成者 frontmatter（`authors`・`created`・`updated`）を付ける。
4. 既存の `problems/0001-two-sum/` を `solutions/0001-two-sum/` へ昇格する（残り3問は中身がほぼ空なので昇格しない）。
5. スキル `leet-review`（講評）・`leet-promote`（昇格）と、`justfile`・`tools/lint_repo.py` を足す。
6. `README.md`・`AGENTS.md` を新しい構成と共通ベースラインに合わせて書き直す。

### 新しい構成

```text
leet/
├── README.md / AGENTS.md / CLAUDE.md
├── leet2md.py
├── justfile                 # just lint
├── tools/lint_repo.py
├── problems/                # Git 外。各自の作業場（今の形のまま）
├── solutions/               # Git 管理。ベストプラクティス
│   ├── AGENTS.md / CLAUDE.md   # 昇格の書き方
│   ├── README.md            # 一覧（問題・パターン・難易度）
│   └── 0001-two-sum/
│       ├── README.md        # frontmatter・問題リンクと要約・着眼点・解法の比較・落とし穴・関連ノート
│       └── hashmap.py       # 解法コード（解き方ごとに1ファイル、計算量コメント付き）
└── notes/                   # Git 管理。問題をまたぐ知識（authors frontmatter を追加）
```

`solutions/{id}/README.md` の frontmatter:

```yaml
---
authors: [seiwan]
created: 2026-12-06
updated: 2026-12-06
source: https://leetcode.com/problems/two-sum/
difficulty: Easy
patterns: [hashmap-lookup, two-pointers]   # notes/patterns/ のファイル名
---
```

## 実行中に判明した変更

- two-sum の解法コードは `hashmap.py` に加えて `sort-two-pointers.py`（学習者が書いた方針）も置いた。どちらも `uv run` で例の `assert` が通る。
- `leet2md.py` は `notes/` へのリンクを生成していないので変更なし。
- notes の `created` はファイルの作成日、`updated` は関連問題のリンクを替えたノートだけ 2026-12-06。two-sum 以外の問題（0004・nc-*）へのリンクは問題 URL に替えた。`notes/python/benchmarking.md` のコード例中の `problems/...` パスはリンクではない（自分の解答を読み込む例）のでそのまま。
- lint は予定に加え、`solutions/` のフォルダ名（`NNNN-{slug}`・`nc-{slug}`）とファイル名、`notes/` の分類名と一覧への掲載も検査する。
- コミット: leet `47da91d`・`c7f1a4e`・`6575672`・`7611884`（push は未実施）。`just lint` エラー0、共通ベースライン節は concepts と同文（diff で確認）。

## 読むべきファイル・実行推奨Grep

**今の流れを壊さないため（優先度: 高）**

- 読む: `leet/AGENTS.md` 全体 — 構成・`leet2md.py` の仕様・AI 講評の書き方・notes の書き方
- 読む: `leet/leet2md.py` の `-o` 処理と、生成するテンプレート文字列 — `problems/` 前提の箇所、相対リンク（`../../notes/...`）の生成有無
- Grep: `rg -n "problems" leet/notes` — notes の「関連問題」が `problems/` を指している箇所（Git 外になるとリンク切れになる）

**昇格の中身を決めるため（優先度: 中）**

- 読む: `leet/problems/0001-two-sum/approach.md`・`solution-1.py` — 昇格元。講評に3方針の比較表・反例がある
- 読む: `leet/notes/patterns/hashmap-lookup.md` — ノートの書き方の手本

**lint の雛形（優先度: 中）**

- 読む: `concepts/tools/lint_repo.py` — frontmatter・相対リンク・命名の検査の書き方

## 触るファイル

### 新規

- `leet/solutions/README.md`・`AGENTS.md`・`CLAUDE.md`
- `leet/solutions/0001-two-sum/README.md`・解法コード
- `leet/.claude/skills/leet-review/SKILL.md` — 講評（`problems/` のファイル末尾へ日付追記。観点は今の AGENTS.md「AI 講評の書き方」を移す）
- `leet/.claude/skills/leet-promote/SKILL.md` — 昇格（`problems/{id}/` から `solutions/{id}/` を書き起こす。`notes/` の関連問題も更新）
- `leet/.agents/skills` — `../.claude/skills` への相対リンク（Step 2 で作成済み）
- `leet/justfile`（Step 2 で `mermaid` だけ作成済み。`lint` を足す）、`leet/tools/lint_repo.py`

### 変更

- `leet/README.md` — 学習の流れに「6. 残す価値がある解法は昇格する」を追加。フォルダ構成図を更新
- `leet/AGENTS.md` — 共通ベースライン節を追加。講評の細則はスキルへ移し、AGENTS.md には不変条件だけ残す。見出しが `# CLAUDE.md` になっている誤りを直す
- `leet/CLAUDE.md` — `@AGENTS.md` → `@./AGENTS.md`（共通ベースライン 1）
- `leet/notes/**/*.md` — frontmatter 追加。「関連問題」のリンク先を `problems/` から `solutions/`（または問題 URL）へ
- `leet/notes/README.md` — 書き方の節に frontmatter を追記
- `leet/leet2md.py` — 必要な場合のみ（生成物に `notes/` への相対リンクを入れているなら、`problems/` の位置は変えないので変更不要の見込み）

## 決定事項・注意点／落とし穴

- **問題文は `solutions/` に入れない。** リンクと自分の言葉の要約（2〜3行）だけ。問題文は第三者の著作物で、`leet2md.py` でいつでも取得できる。
- **`solutions/` は「正解集」ではなく「残す価値のある学び」。** 昇格の基準: 別の問題でも使える着眼点がある、ハマりどころを反例付きで説明できる、など。全問を昇格しない。
- **`notes/` の関連問題は Git 管理のもの（`solutions/`）か問題 URL だけを指す。** Git 外の `problems/` を指すと、他人の環境ではリンク切れになる。lint で `problems/` へのリンクを禁止する。
- `problems/` 内の AI 講評は今のまま各ファイル末尾に追記（共通ベースライン 5）。講評は個人の作業の一部なので Git 外。
- 既存の notes・昇格する two-sum の `authors` は `seiwan`（ユーザー確認済み）。
- `problems/` の残り3問（0004・nc-buy-and-sell-crypto・nc-validate-parentheses）はローカルに残すだけ。消さない。
- lint で検査する: `solutions/{id}/README.md` の frontmatter、`patterns` が `notes/patterns/` に実在、`notes/` の frontmatter、相対リンク、`problems/` が追跡されていない（`git ls-files problems` が空）。

## ルール更新ポイント

- `leet/AGENTS.md`（このステップ）: 共通ベースライン節、置き場所の3分類（`problems/`=Git 外 / `solutions/`・`notes/`=Git 管理）、`problems/` へのリンク禁止
- `leet/solutions/AGENTS.md`（新規）: 昇格の基準と書き方。frontmatter の定義
- `leet/notes/README.md`「ノートの書き方」: frontmatter 追加
- `leet/tools/lint_repo.py`: 上記規約の検査（規約と同じコミットで）

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: やること 2・4（solutions 新設と two-sum 昇格）で1コミット、3 で1コミット、5 で1コミット、6 で1コミット。最後に `just lint` でエラー0を確認。
