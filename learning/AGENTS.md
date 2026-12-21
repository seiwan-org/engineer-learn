# learning — エージェント向けルール

人向けの概要は [README.md](README.md)。ここには、学習の階層の正本（`curriculum.yaml`）と学習記録の置き場所・書式・追記の作法を書く。正本の直し方はルート [AGENTS.md](../AGENTS.md)「階層の正本」。

## 置き場所

| パス | 中身 |
| --- | --- |
| `curriculum.yaml` | concepts・design のトピックの階層（分野 > 単元 > トピック）と順序・前提の正本 |
| `learners/{学習者}.md` | 学習者ごとのプロフィール（重点の分野・単元と目標） |
| `topics/{repo}/{分野}/{単元}/{トピック}/README.md` | トピック共通の記録（問題集・よくあるつまずき） |
| `topics/{repo}/{分野}/{単元}/{トピック}/learners/{学習者}.md` | 個人の記録（理解度・読んだ章・テスト・講評） |
| `tools/curriculum.py` | 正本の検査と、サブモジュールへの生成コピー |
| `tools/learn.py` | 記録の作成・現状・次の題材・復習期限・記録の検査 |

- `{repo}/{分野}/{単元}/{トピック}` はトピック ID（正本の slug をつないだもの。例: `concepts/db/postgres/mvcc`）。
- 記録フォルダは学び始めたときに `uv run learning/tools/learn.py start {トピック ID}` で作る。トピック共通 README・個人の記録・（無ければ）プロフィールができる。手で全トピック分のフォルダを作らない。記録の無いトピックは level 0 として扱う。
- `{学習者}` は `git config user.name` を英小文字ケバブケースにしたもの（`Se4ki6` → `se4ki6`）。`learn.py` は既定でこの名前を使い、別名は `--learner` で渡す。

## 人ごとのファイルを持つ例外

サブモジュールの共通ベースライン 3 は「人ごとのフォルダは作らない」だが、`learning/` だけは学習者ごとのファイル（`learners/{学習者}.md`）を持つ。理由: 理解度・読んだ章・復習の期限は人ごとのもので、共有物のように1つのファイルにまとめられないため。トピックをまたいで共有できるもの（設問・つまずき）は、トピック共通 README に一般化して書く。

## 個人の記録 `learners/{学習者}.md`

スクリプトが読むのは frontmatter と、`## テスト` の日付見出し（`### YYYY-MM-DD`。最後のテストの日として使う）だけ。frontmatter のキーはこの8つで、過不足があると `learn.py lint` がエラーにする。

```markdown
---
learner: seiwan
topic: concepts/db/postgres/mvcc
level: 1
read: ["01-basics.md", "02-vacuum-bloat.md"]
read_completed: 2026-12-15
last_studied: 2026-12-16
last_score: "4/5"
next_review: 2026-12-23
---

# PostgreSQL の MVCC の仕組み — seiwan

## 学習ログ

## テスト

## AI 講評
```

| キー | 値 | 意味 |
| --- | --- | --- |
| `learner` | 学習者名 | ファイル名と同じ |
| `topic` | トピック ID | フォルダのパスと同じ |
| `level` | `0`〜`3` | 0 未着手・1 読んだ・2 テストで説明できた・3 応用できた（design のお題に回答した等） |
| `read` | 読み終えたファイル名の文字列のリスト | 全章を読んだら level 1。章は concepts が `NN-*.md`、design の読み物が `01-design.md`、お題だけのトピックはお題ファイル `{slug}.md`。数値の `01` は YAML で 1 と読まれるので、必ず引用符付きの文字列で書く |
| `read_completed` | 空か YYYY-MM-DD | 全章を読み終えた日（`read` が全章そろった日）。章が増えて読み足したら、その日に更新する。`learn.py next` は、`## テスト` の最後の日付がこの日より前なら（読みかけの途中のテストしか無いなら）「読んだがテストしていない」に出す |
| `last_studied` | YYYY-MM-DD | 最後に読んだ・テストした日 |
| `last_score` | 空か `"正答数/問題数"` | 最後のテストの結果（引用符付き）。正答数は 0.5 刻みで、○ を 1・△ を 0.5・× を 0 と数える（例: `"3.5/5"`） |
| `next_review` | 空か YYYY-MM-DD | 復習の期限 |

- 本文は `## 学習ログ`（本人の感想・疑問）・`## テスト`（`### YYYY-MM-DD` ごとに設問と本人の回答欄）・`## AI 講評`（末尾。`### YYYY-MM-DD` で追記）の3節をこの順に置く。
- テストの結果から `next_review` と level を上げてよいかを決めるときは `uv run learning/tools/learn.py review {正答数/問題数}` を使う（`3.5/5` のような 0.5 刻みも受け付ける。正答率 100% → 21日後、60% 以上 → 7日後、それ未満 → 2日後で level は上げない。間隔は `learn.py` の `REVIEW_INTERVALS` にまとめてある）。

## トピック共通の記録 `README.md`

```markdown
---
authors: [seiwan]
created: 2026-12-16
updated: 2026-12-16
---

# PostgreSQL の MVCC の仕組み — 学習記録

## 問題集

## よくあるつまずき
```

- `## 問題集`: 個人の記録で出した設問のうち、ほかの人にも使えるものを一般化して書き足す。設問ごとに `### {短い題}` を立て、資料・作業・出典の章・正解・「誤答 → 誤解」を書く（形式と見本は learning スキルの [references/questions.md](../.claude/skills/learning/references/questions.md)）。
- `## よくあるつまずき`: 講評で多かった誤りを一般化して書き足す。個人名は書かない。
- 書き足したら `updated` を更新し、`authors` に自分が無ければ足す。複数人が同時に書き足すと競合するので、追記は末尾に足すだけにし、並べ替えない。

## プロフィール `learning/learners/{学習者}.md`

```markdown
---
learner: seiwan
focus: [concepts/db/postgres, design/data]
---

# seiwan

## 目標
```

- `focus` は重点の分野 ID（`{repo}/{分野}`）か単元 ID（`{repo}/{分野}/{単元}`）のリスト。`learn.py next` は未着手トピックの候補をこの順に優先し、残りは正本の並び順で出す。空でよい。

## 追記の作法

- 本人の文面（学習ログ・テストの回答）は書き換えない。AI の講評は `## AI 講評` の末尾に日付見出しで追記し、答えをいきなり出さずヒントから書く（共通ベースライン 5 と同じ）。
- frontmatter（`level`・`read` など）は、本人の依頼（「読んだ」「採点して」）に応じて AI が更新してよい。
- 他人の個人記録は書き換えない（読むのはよい。全員分の集計は `learn.py status --all`）。

## 正本の改名・移動のとき

- 正本でトピックを改名・移動したら、記録フォルダも新しい ID の位置へ `git mv` し、個人の記録の `topic` を新しい ID に直す。
- 移さないと `learn.py lint`（`just lint` に含む）が「正本に無いトピックの記録（孤立）」としてエラーにする。

## 検査とコマンド

ルートで実行する。

| コマンド | 中身 |
| --- | --- |
| `just status` | 分野ごとの進み具合と記録のあるトピック（`learn.py status`） |
| `just next` | 次の題材の候補を理由付きで（`learn.py next`） |
| `just due` | 復習の期限が来たトピック（`learn.py due`） |
| `just lint` | プラン・正本・生成コピー・記録の検査（記録は `learn.py lint`） |

AI が使うときは `uv run learning/tools/learn.py {status|next|due} --json` で出力だけから状況を把握し、教材本文は出題・採点のときに対象の章だけ開く。`just` のレシピは引数をそのまま渡すので `just next --json` も使える。

`next` の規則: (1) 復習の期限切れ (2) 途中まで読んだもの (3) level 1 で、全章を読み終えた日（`read_completed`）以降のテストが無い（同じ日のテストは読了後とみなす。`read_completed` が空の古い記録は `last_score` が空のとき。ここに出るものは (1) から外す） (4) design のお題があり level 2 のまま (5) 前提を満たした未着手トピック。前提は `requires` と「同じ単元の直前のトピック」で、どちらも level 1 以上で満たす。各区分3件まで。
