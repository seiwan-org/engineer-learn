---
type: Plan Step
status: implementing-done
---

# Step 4: design の再編（読み物と練習の分離、自由回答＋AI フィードバック）

> [02-common-baseline.md](02-common-baseline.md) の続き。[Step 3](03-leet.md) とは独立。分量が最も多いので、やることごとにコミットする。

## やること

1. 新しい構成 `reading/`（読み物）・`practice/`（練習のお題）・`workspace/`（Git 外の自分の回答）を作り、既存ファイルを振り分け表に従って `git mv` で移す。
2. 練習の進め方を作り直す。お題は状況・要件・規模だけにし、回答は自由形式。AI はその都度フィードバックと追加課題を出す。スキル `design-practice` にまとめる。
3. 外部の `core/applied-quiz` への依存を切る。書き方の正本を design 内の `AGENTS.md` 群に置き、lint を `tools/lint_repo.py` に置き換える。
4. `docs/` を concepts の `knowledge/` へ移す（ユーザー確認済み）。既存ファイルの `authors` は `seiwan`。
5. 共有物に作成者 frontmatter を付け、`README.md`・`AGENTS.md` を書き直す。

### 新しい構成

```text
design/
├── README.md / AGENTS.md / CLAUDE.md
├── justfile / tools/lint_repo.py
├── reading/                    # 読み物（Git 管理）。読んで、質問する
│   ├── AGENTS.md / CLAUDE.md
│   ├── README.md               # 一覧
│   └── {slug}/                 # 1題材1フォルダ
│       ├── README.md           # frontmatter・前提（要件・規模）・目次
│       ├── 01-design.md        # 完成した設計（今の walkthroughs の本文）
│       ├── aws.md 等            # 派生（今の `--aws`）
│       ├── decisions/          # 設計判断の記録（今の builds の `--NN-*.md`）
│       ├── QA.md               # 質問と回答（AI が日付で追記）
│       └── deliverables/       # 発表資料
├── practice/                   # 練習のお題（Git 管理）。お題だけ
│   ├── AGENTS.md / CLAUDE.md
│   ├── README.md               # お題一覧と「次の題材」
│   └── {slug}.md               # 状況・要件・規模・スコープ外・（折りたたみ）考える観点の例
└── workspace/                  # Git 外。自分の回答と AI のフィードバック
    └── {slug}/
        ├── answer.md           # 自由形式の回答。末尾に AI のフィードバックを日付で追記
        └── notes.md 等          # 調べたこと（今の `-facts.md`）。形式自由
```

### 練習の流れ（新）

1. `practice/` からお題を選ぶ（または AI に作ってもらう）。
2. `workspace/{slug}/answer.md` に好きな形で書く（箇条書き・図・途中まででもよい）。
3. AI に「見て」と頼むと、AI は回答の良い点・抜け・リスクを指摘し、**追加課題**（要件変更、障害、規模 10 倍、別クラウドで など）を1〜2個出す。フィードバックは `answer.md` 末尾へ日付見出しで追記（共通ベースライン 5）。
4. 2〜3 を繰り返す。区切りがついて残す価値があれば、AI が `reading/{slug}/` に完成設計として昇格する（共通ベースライン 4）。

### 振り分け表

| 今の場所 | 移動先 | 扱い |
| --- | --- | --- |
| `walkthroughs/{slug}.md` | `reading/{slug}/` | 本文はそのまま。applied-quiz 用 frontmatter（`type`・`status`・`kind`）を `authors`/`created`/`updated` に置き換える。「読み方」「進捗」節（質問集の消化数）は削る |
| `walkthroughs/{slug}--aws.md` | `reading/{slug}/aws.md` | 派生として同じフォルダへ |
| `walkthroughs/deliverables/{slug}/` | `reading/{slug}/deliverables/` | そのまま |
| `builds/{slug}.md`（組み立ての対話記録） | 完成設計部分 → `reading/{slug}/01-design.md`、対話の経緯 → `workspace/{slug}/` | 対話は個人の作業なので Git 外へ。完成した構成・判断だけを読み物にする |
| `builds/{slug}--NN-*.md`（判断メモ） | `reading/{slug}/decisions/NN-*.md` | 設計判断の記録として読み物に入れる |
| `builds/deliverables/{slug}/` | `reading/{slug}/deliverables/` | `temp-preview/` は除く |
| `quiz/*-problem.md` | お題部分（条件） → `practice/{slug}.md`、`## 学習者の答え` → `workspace/{slug}/answer.md` | 設問・ヒントは「考える観点の例」として `<details>` に畳む。設問番号つきの答えの型はやめる |
| `quiz/*-problem-facts.md` | `workspace/{slug}/notes.md` | 個人の調べ物。一般的な解説として価値がある部分は concepts の knowledge 候補として残す（移さない、メモだけ） |
| `spotlights/*.md` | お題部分 → `practice/{slug}.md`（frontmatter `focus: Azure Service Bus` のように掘る部品を書く）、答え → `workspace/{slug}/answer.md` | 練習の一種として統合 |
| `docs/` | concepts `knowledge/{分野}/{トピック}/` | やること 4。`QA.md` も含めて移す |
| `README.md`「次の題材」 | `practice/README.md` | お題の候補として |

## 実行中に判明した変更

- **walkthroughs の「問い」は残した。** 本文末尾の質問集（`Q01`〜）は `## 問い` として本文に残し（チェックボックスと「読み方」「進捗」節は削除）、本文中の `(→ Qxx)` はそのまま有効にした。`## 学習者の答え`（質問への AI の回答）は Git 管理の `reading/{slug}/QA.md` に移した（読み物への質問と回答は共有物）。派生への質問は見出しに `(aws)` を付けて同じ QA.md に入れた。
- **builds に対話の経緯は無かった。** 2題材とも本文は完成した設計だけだったので、全文を `01-design.md` にし、`workspace/` へ移すものは無かった。組み立て途中の `ec-order-processing`（AI が書いた要件の叩き台のみ）は、お題として `practice/ec-order-processing.md` に書き直した。
- **quiz・spotlights の扱い:** spotlights の「掘る部品」の資料と、quiz・spotlights の設問・ヒントは、どちらも `<details>` に畳んでお題に残した。spotlights の slug はファイル名のまま、quiz は `-problem` を外した。お題の中の `resource/*.md` への言及（元からこのリポジトリに無いファイル）はそのまま残した。
- **docs の移動先:** `postgresql` → `concepts/knowledge/db/postgres-overview`、`redis` → `db/redis-internals`、`valkey` → `db/valkey`、`infra/ecs/task` → 新分野 `infra/ecs-task`。既存の `redis-basics`・`postgres-*` とは対象が違うので新トピックにし、README から相互リンクした。中身が空の `QA.md` 3つは移さず、Redis の `QA.md` だけ残すため concepts の規約・lint に `QA.md` を追加した。design の読み物へのリンクは別リポジトリなので「design リポジトリの `reading/...`」という文字に替えた。
- **作成者の日付:** 既存ファイルの `created` は、design フォルダへ複製された日（ファイル作成日時）の 2026-11-26、`updated` は 2026-12-06。
- lint は予定に加え、トップフォルダの限定・お題に回答欄の見出しを置かないこと・`workspace/` へのリンク禁止も検査する。
- コミット: design `8b1d299`・`34ad6ef`・`ed21f1c`・`49e072e`・`c9c6dc7`・`fde8ac7`、concepts `879c750`（push は未実施）。両リポジトリで `just lint` エラー0、共通ベースライン節は concepts と同文（diff で確認）。

## 読むべきファイル・実行推奨Grep

**振り分けの判断をするため（優先度: 高）**

- 読む: `design/AGENTS.md` — 今の不変条件（答えを先に書かない、事実ファイルの分離など）。新しい流れでも残すものを選ぶ
- 読む: `/c/C/ai/templates/core/applied-quiz/guides/format.md`・`solving.md`・`reading.md` — 今の書式の正本（フォルダ外）。何が「回答指針の細かさ」になっているかを確認し、残す価値がある最小限だけ取り込む
- Grep: `rg -l "## 学習者の答え" design` — 回答が入っているファイル（現状 quiz 3件・spotlights 2件）
- 読む: `design/builds/realtime-collab-chat.md` の見出し（`rg -n "^## " ...`） — 完成設計と対話経緯の境目
- 読む: `design/walkthroughs/news-feed.md` — 読み物の本文構成と、`→ Q04` のような質問集への参照（質問集を消すと参照が残る）

**リンク切れを防ぐため（優先度: 高）**

- Grep: `rg -n "\]\((\.\./)*(quiz|builds|spotlights|walkthroughs|docs)/" design` — 移動で切れる相対リンク
- Grep: `rg -n "core/applied-quiz|temp/design" design` — 外部依存の記述

**docs の移動先を決めるため（優先度: 中）**

- 読む: `concepts/knowledge/db/topics.yaml` — `redis-basics`・`postgres-*` と design の `docs/db/{redis,postgresql,valkey}` の重なり
- 読む: `design/docs/AGENTS.md` — 今の docs の書き方（`QA.md` の扱い）

## 触るファイル

### 新規

- `design/reading/README.md`・`AGENTS.md`・`CLAUDE.md`
- `design/practice/README.md`・`AGENTS.md`・`CLAUDE.md`
- `design/reading/{slug}/README.md`（題材ごと）、`design/practice/{slug}.md`（お題ごと）
- `design/.claude/skills/design-practice/SKILL.md` — 練習の流れ（回答を読む→フィードバック→追加課題→昇格の提案）。追加課題の出し方の観点リスト
- `design/justfile`（Step 2 で `mermaid` だけ作成済み。`lint` を足す）、`design/tools/lint_repo.py`
- concepts: `concepts/knowledge/{分野}/{トピック}/`（docs から移すもの）、分野の `topics.yaml` 更新

### 変更

- `design/README.md` — 「読む」「練習する」の2本立てで書き直す
- `design/AGENTS.md` — 共通ベースライン節、置き場所の3分類、外部正本への参照を削除、残す不変条件だけ
- `design/.claude/skills/marp-deck/` — `builds/deliverables`・`walkthroughs/deliverables` を参照していれば `reading/{slug}/deliverables` に直す

### 削除

- `design/quiz/`・`builds/`・`spotlights/`・`walkthroughs/`・`docs/`（移動後に空になったもの）

## 決定事項・注意点／落とし穴

- **お題に設問・回答の型・status を持たせない。** 回答指針の細かさが負担の原因。観点が欲しい人向けに `<details>` の「考える観点の例」だけ残す。
- **残す不変条件は2つだけ:** (1) AI は頼まれるまで模範解答を書かない（自分で考える前に答えが見えないように）、(2) 学習者の文面は書き換えない（共通ベースライン 5）。事実ファイルの分離・`unanswered` の扱い・判断メモの `status` などは廃止。
- **読み物と練習は、置き場所だけでなく Git 上の扱いも分ける。** 読み物 = 完成品で Git 管理・作成者つき、練習の回答 = Git 外。練習のお題だけは共有物として Git 管理。
- **質問集（`QUESTIONS` 相当）と `→ Q04` の参照:** 読み物の本文中の `(→ Qxx)` は `QA.md` の見出しを指すなら残し、存在しない質問集を指すなら削る。移動時に1題材ずつ確認する。
- **builds の対話記録は大きい（40〜55KB）。** 完成設計と経緯の切り分けは機械的にできないので、題材ごとに見出しを読んで判断する。迷う部分は workspace 側（Git 外）に残す。Git には Step 1 の初回コミットで原本が残っている。
- **docs の移動は concepts の規約に合わせて書き直す**（`authors` frontmatter、`NN-{slug}.md`、`QA.md` は concepts の topic で許されるファイル（README・NN-*.md・index.html・assets/）に無いので、`NN-qa.md` にするか、concepts の lint 規約に QA.md を足すかを決める → 推奨は concepts 側の規約に `QA.md` を足す）。concepts の既存トピック（`redis-basics` など）と重なる部分は追記で統合するか別トピックにするかを、concepts の「追記か新規トピックか」基準で決める。
- 移動は `git mv` で行う（履歴を追えるように）。1種類の移動ごとにコミットし、最後に lint とリンク検査。

## ルール更新ポイント

- `design/AGENTS.md`（このステップ）: 共通ベースライン節、置き場所（`reading/`・`practice/`・`workspace/`）、残す不変条件2つ。外部正本への参照を削除
- `design/reading/AGENTS.md`（新規）: 題材フォルダの構成、frontmatter、派生・判断記録・QA の書き方
- `design/practice/AGENTS.md`（新規）: お題の書き方（状況・要件・規模・スコープ外・観点の例）、`focus` frontmatter
- `design/.claude/skills/design-practice/SKILL.md`（新規）: フィードバックと追加課題の出し方、昇格の手順
- `design/tools/lint_repo.py`（新規）: 上記規約の検査
- `concepts/knowledge/AGENTS.md`・`concepts/tools/lint_repo.py`: docs 移動で `QA.md` を許すなら同じコミットで更新

## 進め方

- **実行主体**: メインエージェント。振り分け表の「題材ごとの切り分け」（builds・quiz）は1題材ずつ進め、判断に迷うものはユーザーに確認する。題材が多い walkthroughs の機械的な移動（frontmatter 置き換え・リンク修正）はサブエージェントに委任してよい。
- **TODO化**: (a) 骨組みと AGENTS.md・スキル、(b) walkthroughs 移動、(c) builds 切り分け、(d) quiz・spotlights 切り分け、(e) docs 移動（concepts 側のコミットも）、(f) README・lint。各1コミット。
