---
name: learning
# 規約の正本: learning/AGENTS.md（記録の置き場所・frontmatter・本文の節・追記の作法・問題集の書き方）。このファイルには手順と判断だけを書く
description: Runs the learning loop for this repository's concepts explanations and design readings/prompts from the root — records what the learner has read (read/level/last_studied in learning/topics/{repo}/{domain}/{unit}/{topic}/learners/{learner}.md), writes a 3–5 question comprehension test (all needed facts supplied, short worked answers; no essays, no multiple choice) into that record (reusing the topic's shared question bank first), grades the learner's answers with hints-first feedback and updates level/last_score/next_review via learn.py review, adds good questions and common mistakes to the shared topic README, and answers "what next / where am I" from learn.py next/status/due. Use when, with the engineer-learn root open, the learner says "読んだ", "〜まで読んだ", "テストして", "復習したい", "採点して", "次なに読む？", "今どこまで？", "復習ある？", or asks to start studying a concepts/design topic. Not for the browser quizzes of interactive-learning, and not usable when only a submodule is open.
---

# learning

ルート（engineer-learn）を開いて、concepts の解説・design の読み物とお題を「読む → テスト → 採点 → 次」の順に回す。記録の書式・追記の作法の正本は [learning/AGENTS.md](../../../learning/AGENTS.md)。記録を書く前に一度読む。

## 起動時の情報

- 今日: !`date +%Y-%m-%d`
- 学習者名: !`git config user.name`（記録のファイル名はこれを英小文字ケバブケースにしたもの。`learn.py` は既定でこの名前を使う）

## 原則

- 状況はスクリプトの出力だけでつかむ（`uv run -q learning/tools/learn.py {status|next|due} --json`）。教材本文は出題・採点のときに、対象の章だけ開く。正本 `learning/curriculum.yaml` を丸ごと読まない（トピックを探すときは `rg` で引く）。
- `next_review` と level を上げてよいかは手で計算せず、`learn.py review {正答数/問題数}` で出す。
- 本人の文面（学習ログの感想・テストの回答）は書き換えない。講評はヒントから書き、答えは求められたときだけ出す。
- 書き終えたら `uv run -q learning/tools/learn.py lint` でエラーを0にする。コミットは本人に頼まれたときだけ。

## 0. トピックを決める

トピック ID は `{repo}/{分野}/{単元}/{トピック}`（例: `concepts/db/fundamentals/index`）。

1. 本人の言葉（「インデックス読んだ」「MVCC」）から ID を決める。まず `learn.py status --json` の `records`（記録のあるトピック）から探す。無ければ `rg -n -i -B1 '{語}' learning/curriculum.yaml` で `title` とその上の `slug` を引き、所属の分野・単元は教材のパスから決める（`ls -d concepts/knowledge/*/*/{slug} design/reading/*/*/{slug} design/practice/*/*/{slug}.md`）。候補が複数なら本人に聞く。ID を推測で `start` に渡すと、正本に無いときは近い ID を出して止まる（記録は作られない）。
2. 教材の場所（トピック ID から決まる）:

   | repo | 教材 | 「全章」（`read` に入れる名前） |
   | --- | --- | --- |
   | concepts | `concepts/knowledge/{分野}/{単元}/{トピック}/`（README の目次 + `NN-*.md`） | `NN-*.md` 全部 |
   | design（読み物あり） | `design/reading/{分野}/{単元}/{トピック}/01-design.md`（末尾に「問い」） | `01-design.md` |
   | design（お題だけ） | `design/practice/{分野}/{単元}/{トピック}.md` | `{トピック}.md` |

   未読の章の名前は `learn.py status --json` の `records[].unread` に出る。
3. 記録が無ければ `uv run -q learning/tools/learn.py start {ID}` で作る（プロフィールも無ければできる）。
4. 正本に無いもの（`*/inbox/` の教材）は記録の対象外。本人にそう伝える。

## 1. 「読んだ」

個人の記録 `learning/topics/{ID}/learners/{学習者}.md` を直す。

1. どの章を読んだかを本人の言葉から決める（「全部」「3章まで」「01 と 02」）。曖昧なら聞く。
2. frontmatter:
   - `read`: 読んだ章のファイル名を足す。**必ず引用符付きの文字列**（`["01-basics.md", "02-clustered.md"]`）。重複させない。
   - `level`: 全章がそろい、いまが 0 なら 1 にする。2 以上は下げない。
   - `read_completed`: 今回で全章がそろったら今日（章が増えて読み足した場合も今日に更新する）。読みかけの間は空のまま。
   - `last_studied`: 今日。
3. `## 学習ログ` の末尾に1行足す: `- {今日} {読んだ章}を読んだ。` 本人が感想・疑問を言っていれば、そのまま続けて書く（言い換えない）。疑問があれば、その場で短く答えるか、テストの設問に入れると伝える。
4. 全章を読み終えたら「テストしますか？」と次を提案する。読みかけの途中でテストしていても、`## テスト` の最後の日付が `read_completed` より前なら `learn.py next` の「読んだがテストしていない」に出る。

## 2. 「テストして」

1. 記録の `## テスト` に、回答欄が空のままの回の設問があれば、新しく作らずそれを示す。
2. 出題範囲は `read` にある章（復習なら全章）。本人が範囲を言えばそれに従う。
3. 設問の材料は次の順に使う。
   1. トピック共通 `learning/topics/{ID}/README.md` の `## 問題集`（そのまま、または言い回しを変えて再利用。手順4の検査に通らないものは、直してから使う）
   2. 足りなければ、範囲の章を開いて作る。章は見出し（`rg -n '^#' {章}`）を見て、問いにする節だけ読む。design の読み物は末尾の「## 問い」を題材にし、手順4の形に作り替える。
   3. 前回の `## AI 講評` で弱かった点があれば1問入れる。
4. **[references/questions.md](references/questions.md) を必ず読んでから**、3〜5問作る。覚えているかではなく、仕組みが分かっているかを試す。
   - 形は「資料 → 作業 → 答え」。解くのに要る事実は全部 `資料` に載せ、`作業` で追跡・見積もり・修正のどれかをしてもらう。答えは数・順番・番号の列・直した SQL など、短くて1つに決まるものにする。
   - 説明文を書かせる問い、名前だけ出して仕様を聞く問い、選択式・○×・二択は出さない。
   - 見本と同じ細かさの具体的な資料（行の中身・ページの中身・時刻・数値）を置く。
   - 1問ずつ、同ファイルの「書き込む前の検査」4項目を通す。通らない問いは作り直す。
5. `## テスト` の末尾（`## AI 講評` の前）に次の形で書く。同じ日の2回目は `### {今日}（2回目）`。正解は書かない。

   ```markdown
   ### 2026-12-16

   範囲: 01-basics.md〜03-covering.md（教材を見ながら解いてよい）

   #### Q1. {短い題}

   資料:

   {表・図・箇条書き。解くのに要る事実を全部}

   作業:

   - (a) {手を動かす作業}
   - (b) {条件を1つ変えた作業}

   回答:

   - (a)
   - (b)
   ```

6. 本人に「`回答:` の下に書いて『採点して』と言ってください」と伝える。チャットで答えが返ってきたら、その文面を言い換えずに該当の `回答:` の下へ写してから採点する。

## 3. 「採点して」

1. `## テスト` の最新の回と回答を読む。空欄の設問は不正解として扱うか、続きを書くかを本人に聞く。資料の不足など設問の不備で答えられなかった問いは、不正解にせず採点から外し（問題数にも数えない）、「2. テストして」の手順4に沿って作り直した問いを新しい回として足す。
2. 採点の根拠として、範囲の章の該当の節だけ開く。問題集にある設問は「正解」と「誤答 → 誤解」を使う。それ以外は、資料から自分で解き直して正解を確かめる。
3. 設問ごとに ○（小問がすべて正解）・△（一部が正解）・×（すべて誤り・空欄）を付ける。説明が無いことや言葉づかいでは減点しない。誤答は、どの誤解から出た答えかを見て講評に使う。**正答数は ○=1・△=0.5・×=0 の合計**（0.5 刻み。例: ○3・△1・×1 なら `3.5/5`）。
4. `uv run -q learning/tools/learn.py review {正答数}/{問題数} --json` を実行し、frontmatter を直す。
   - `last_score`: `"{正答数}/{問題数}"`（引用符付き。例: `"3.5/5"`）、`next_review`: 出力の `next_review`、`last_studied`: 今日。
   - `level`: `level_up` が true でいまが 1 なら 2。false なら上げない。下げもしない。読みかけ（level 0）の途中テストでは上げない（全章を読んで level 1 になってから、改めてテストする）。
   - level 3 は「4. level 3」の条件のときだけ。
5. `## AI 講評` の末尾に `### {今日}` で追記する（記録ファイルの最後に足す）。level を上げなかったときは理由を1行添える。

   ```markdown
   ### 2026-12-16

   {正答数}/{問題数}。次の復習: {next_review}

   - Q1 ○: {良かった点を1行}
   - Q2 △: {欠けている所を問いの形で。例: 「葉ノードが連結されていると、範囲検索で何が省ける？」} → 01-basics.md「3. B-Treeの概要」
   - Q3 ×: {誤解の所在をヒントで} → {章と節}
   ```

   △・× には答えを書かず、ヒントと読み直す章・節を示す。本人が「答えを見たい」と言ったら、そのときに同じ日付の下へ答えを足す。
6. トピック共通 README に書き足す（[learning/AGENTS.md](../../../learning/AGENTS.md)「トピック共通の記録」）。
   - `## 問題集`: 新しく作った設問のうち、手順4の検査に通った問いだけ。`### {短い題}` の下に資料・作業・出典の章・正解・誤答 → 誤解。既にある設問は足さない。
   - `## よくあるつまずき`: ×・△ の原因が、ほかの人もしそうな誤解なら一般化して1行。個人名・本人の回答の引用は書かない。
   - 末尾に足すだけで並べ替えない。`updated` を今日に、`authors` に自分（`git config user.name`）が無ければ足す。
7. 結果を本人に短く伝え、次の一手を1つ提案する（× の章を読み直す・次のトピック・design ならお題）。

## 4. level 3（応用できた）

- 対象は design のお題（`materials` に `practice` があるトピック）。回答 `design/answers/{分野}/{単元}/{トピック}/*.md`（Git 管理）か `design/workspace/{トピック}/answer.md`（Git 外）があり、その AI フィードバックで主要な論点を自分で判断できていれば 3 にする。
- concepts だけのトピックは level 2 が上限。このトピックを前提（`requires`）に挙げている design のお題があれば（`rg -n -B6 'requires:.*{ID}' learning/curriculum.yaml`）それを勧める。
- 上げたときは `## AI 講評` に `### {今日}（level 3）` で根拠（どの回答のどの判断か）を1〜3行書く。お題そのものへのフィードバックは design の `design-practice` スキルの仕事なので、ここではしない。

## 5. 「次なに読む？」「今どこまで？」「復習ある？」

- 次: `uv run -q learning/tools/learn.py next --json`。`groups` を上から（復習 → 読みかけ → テスト未実施 → お題 → 未着手）見て、候補を最大3つ、理由と教材のパス（「0. トピックを決める」の表）を添えて答える。迷っていそうなら1つに絞って勧める。
- 現状: `status --json` の `domains`（分野ごとの着手数・level 別の数）と `records`（読んだ章 n/m・level・最後のテスト・次の復習）から、数行でまとめる。
- 復習: `due --json`（「今週」なら `--days 7`）。期限の来たものは「テストして」の復習として出題する。
- 重点を変えたいと言われたら、プロフィール `learning/learners/{学習者}.md` の `focus`（分野 ID か単元 ID）を直す。
- どれも教材本文は開かない。全員分は `status --all --json`（他人の記録は読むだけ）。

## ガードレール

- 他人の個人記録は書き換えない（`learning/AGENTS.md`「追記の作法」）。
- 正本 `learning/curriculum.yaml` は、トピックの追加・移動を頼まれたときだけ直す（ルート [AGENTS.md](../../../AGENTS.md)「階層の正本」）。
- サブモジュールの教材は読むだけ。誤りに気づいたら本人に伝え、直すかは本人が決める。
- `temp/` は触らない。
