# Step4 実装メモ（学習記録の書式と learn.py）

## ルートのコミット（未 push。サブモジュールは変更なし）

| コミット | 内容 |
| --- | --- |
| e3db0d7 | `learning/README.md`・`learning/AGENTS.md`・`learning/CLAUDE.md`、ルート `AGENTS.md`（「学習記録」節と「置き場所」に `learning/`） |
| 3284587 | `learning/tools/learn.py`（start / status / next / due / review / lint） |
| dc955db | ルート `justfile`（`status`・`next`・`due`、`lint` に `learn.py lint`）とサンプル記録 |

## 実装中の判断

- `learn.py` は `curriculum.py` を import して正本の読み込み・検査（`load`・`check_shape`・`check_graph`・`iter_topics`）を共通化した。正本に誤りがあると記録の集計はせずに止める。
- 学習者名: `git config user.name` を小文字にし、空白・`_` をハイフンにする。英小文字・数字・ハイフン以外が残ればエラーで `--learner` を求める。トピック共通 README の `authors` は user.name そのまま（`--learner` を渡したときはその名前）。
- 「全章」: concepts は教材フォルダの `NN-*.md`、design は読み物があれば `01-design.md`、お題だけならお題ファイル `{slug}.md`。`read` にこれ以外の名前があれば lint は警告（章の改名に気づけるように。エラーにはしない）。全章読んだのに level 0 も警告。
- `next` の (2) 読みかけは「記録があり、読んだ章が1つ以上で全章未満」。(5) 未着手は「記録が無いか、level 0 で読んだ章が0」。前提は `requires` と単元内の直前のトピックで、level 1 以上で満たす。重点（`focus`）の順に並べ、同順位は正本の並び順（安定ソート）。理由の文言は「前提 X を読んだ」「同じ単元の前のトピック X を読んだ」「前提の無い、単元の最初のトピック」＋「重点 X の中」。
- `due` は `next_review <= 今日 + --days`。期限前のものは「あと N 日」と出す。
- `review {正答数/問題数}` はプランに無いが、復習間隔の定数（`REVIEW_INTERVALS`・`LEVEL_UP_MIN_RATIO`）を使う場所として足した。Step5 の採点手順がこれを呼べば規則が1か所にまとまる。
- `start` はトピック共通 README（教材への相対リンク付き）・個人の記録・プロフィール（無ければ）を作り、既にあれば `exists:` を出して何も上書きしない。正本に無い ID は近いものを提示してエラー。
- lint: プロフィール（キー・ファイル名・`focus` が正本の分野/単元 ID）、`topics/` 配下の置き場所（README と `learners/*.md` 以外はエラー）、孤立記録（正本に無いトピック。`git mv` を案内）、README（キー・日付・2節）、個人の記録（7キーの過不足・learner/topic の一致・level・read・日付・点数・3節の有無と順序）、プロフィールの無い学習者（警告）。
- `just status|next|due` は `*args` をそのまま渡し、レシピの echo を `@` で止めた（`just next --json` を JSON として読めるように）。
- サンプル記録はユーザーの実際の進捗が分からないので、`start` で作った直後の状態（level 0、本文は空、`focus: []`）にとどめた。

## 検証

- 実データ（ルート）: `just lint` → lint_plans 0 error、`check --paths` ok（54 トピック）、`sync --check` ok、`learn lint: 1 record(s), 0 error(s), 0 warning(s)`。`just status`・`just next`・`just due`・`just next --json` が期待どおり。
- スクラッチ領域のコピー（user.name `Test User` → `test-user`）で、7トピックに level・read・点数・期限を変えた記録を置いて確認:
  - `next`: 期限切れ（overview）→ 読みかけ（mvcc 2/5、続きの章名）→ テスト未実施（index）→ design で level 2（friend-request）→ 未着手は `focus: [design/data, concepts/infra]` の順に design/data の3件（暗黙の前提・`requires` の理由付き）。
  - `due` / `due --days 5`、`status`（読んだ章 n/m・level 名）、`status --all --json`、`review 5/5`・`1/5`・`0/0`（エラー）、`--learner Bad`（エラー）、`start` の存在しない ID（近い候補を提示）と2回目（exists）。
  - `lint` の失敗ケース: level 範囲外、`read` に数値、点数 6/5、日付でない next_review、learner・topic の不一致、節の欠け・順序違い、キーの欠け、frontmatter 無し、孤立記録、README の欠け・キー欠け、置けない場所のファイル、プロフィールのファイル名・focus の誤り、プロフィールの無い学習者（警告）、全章読んだのに level 0（警告）、章に無い read（警告）。いずれも期待どおりで終了コード 1。
