---
type: Plan Step
status: implementing-done
---

# Step 3: NeetCode のメモ置き場（Git 管理）と提出の差分同期

## やること

Git 管理のトップフォルダ `neetcode-notes/` を作る。問題ごとに `neetcode-notes/{slug}/README.md` を置き、自由に書くまとめの節と、ツールが提出ごとの節を足していく「提出」節を持たせる。別解などは同じフォルダに `*.py`・`*.md` で置ける。`neetlog.py sync` が `problems/log.csv` と同じ走査で「提出」節を差分同期し、提出の追加・変更・削除・復活を反映する。ユーザーの書いた部分には触らない。

## 読むべきファイル・実行推奨Grep

**同期の元データを確認するため（優先度: 高）**

- 読む: Step2 後の `neetcode/scripts/neetlog.py` の `synced_submissions` — 今は `git log --diff-filter=A` で「追加された」ファイルだけを見ている。変更・削除は拾えない
- 実行: `git -C neetcode-submissions ls-tree -r -z HEAD` — 今の提出ファイルと blob ハッシュの一覧（パスに空白と `&` を含む: `Data Structures & Algorithms/`）
- 実行: `git -C neetcode-submissions remote get-url origin` — permalink の `{owner}/{repo}` の元（今は `fdshg693/neetcode-submissions`）
- 確かめる: サブモジュールの問題フォルダ名と NeetCode API の `problemId` が全問で一致するか（`source` の URL とフォルダ名に使う）。今ある 14 問で `just nc {slug}` を試す

**書式・規約を合わせるため（優先度: 高）**

- 読む: leet `AGENTS.md`「共通ベースライン」1・3・5、「ガードレール」（問題文を Git 管理のファイルに貼らない）
- 読む: leet `solutions/AGENTS.md` — frontmatter と見出しの書き方の前例。`neetcode-notes/AGENTS.md` はこれに倣う
- 読む: `leet/tools/lint_repo.py` の `check_solutions`・`check_notes`・`check_links` — `neetcode-notes/` の検査を同じ形で足す
- 読む: leet `README.md`「解答記録」— ほかの人は `--repo temp/my-neetcode-submissions` で自分の clone を渡す運用

## 触るファイル

### 新規

- `neetcode-notes/README.md` — 説明と一覧（問題・難易度・最終提出日）。一覧の行は同期が足す
- `neetcode-notes/AGENTS.md`・`CLAUDE.md`（`@./AGENTS.md`）— 置き方・frontmatter・本文の見出し・ツールが管理する行・昇格との関係
- `neetcode-notes/{slug}/README.md` — 初回の同期で今ある 14 問ぶんができる（意図どおり）

### 変更

- `.claude/skills/neetcode/scripts/neetlog.py` — `sync` にメモの同期を足す（`--no-memo` で外せる）、`--dry-run`、要対応だけを出す `check` サブコマンド。`due` の出力末尾にメモの要対応件数を1行
- `justfile` — `just log-check` を足す
- `tools/lint_repo.py` — `neetcode-notes/` の検査（下の「決定事項」）と docstring
- `.claude/skills/neetcode/submissions.md` — 同期の規則（正本）と講評の書き先
- `.claude/skills/neetcode/SKILL.md` — 「提出を講評」「まとめ・別解を書く」の振り分け先を `neetcode-notes/`
- `.claude/skills/leetcode/promote.md` — NeetCode の問題の昇格元に `neetcode-notes/{slug}/` を加える
- leet `AGENTS.md`・`README.md`・`solutions/AGENTS.md` — 下の「ルール更新ポイント」

## 決定事項・注意点／落とし穴

`neetcode-notes/{slug}/README.md` の形（「提出」節の中の `### submission-N` 以下のマーカー行と `> 同期` 行だけをツールが管理し、ほかはすべて人のもの）:

```markdown
---
authors: [seiwan]
created: 2026-12-06
updated: 2026-12-06
source: https://neetcode.io/problems/two-integer-sum
difficulty: Easy
---

# Two Integer Sum

## まとめ
（解き方の要点・別解の比較・関連する問題やノートなど。自由に書く）

## 提出

### submission-2
<!-- nc-sub repo=fdshg693/neetcode-submissions path="Data Structures & Algorithms/two-integer-sum/submission-2.py" blob=1a2b3c4 date=2026-11-08 -->
コード: [submission-2.py](https://github.com/fdshg693/neetcode-submissions/blob/{commit}/Data%20Structures%20%26%20Algorithms/two-integer-sum/submission-2.py)

#### メモ

#### AI 講評
```

同期の規則（キーはマーカーの `repo` と `path`。節の照合はマーカー行だけで行う）:

| 状態 | 同期がすること |
| --- | --- |
| 問題のフォルダが無い | フォルダと上の雛形の `README.md` を作り、`neetcode-notes/README.md` の一覧に1行足す。`difficulty` は空にして `check` で記入待ちに出す（同期はネットワークを使わない） |
| 提出リポジトリにあり、節が無い | 「提出」節の末尾（次の `## ` 見出しの前、無ければファイル末尾）に節を足す |
| 節があり、blob が同じ | 何もしない |
| 節があり、blob が違う | マーカーの `blob` とリンクの commit を更新し、マーカー直下に `> 同期 {今日}: 提出コードが変わった（旧 {blob}）` を1行足す。本文は触らない |
| 節があり、提出リポジトリから消えた | マーカーに `removed={今日}` を足し、`> 同期 {今日}: 提出が消えた` を1行足す。節とリンク（commit 固定なので開ける）は残す |
| `removed` 付きの節のファイルが復活した | `removed` を外し、`> 同期 {今日}: 提出が戻った` を1行足す。blob も違えば上の「blob が違う」も合わせて行う |
| 同じ `repo`・`path` のマーカーが2つ以上ある／「提出」節が無い | 書き換えず、`check`・`sync` の出力で警告する |
| マーカーの無い見出し・人が足した節・別解ファイル | 無視する |

| 決定・注意 | 理由 |
| --- | --- |
| ツールが書き換えるのはマーカー行・`> 同期` 行・コードのリンク行・frontmatter の `updated`（中身を変えたときだけ）・一覧の行だけ。二重に実行しても結果が変わらない（冪等） | 外部で更新される元データに追従しつつ、手書きの部分を壊さない（「古くなったときの差分更新」の答え） |
| 変更検出は `git ls-tree -r -z HEAD` の blob ハッシュ。日付は `git log --diff-filter=A --no-renames` から引き、取れなければ空にする | Sync の Manual sync で個別に消す・出し直すことがある（サブモジュールの README）。追加の履歴だけでは変更・削除が分からない。`-z` は空白・非 ASCII のパス対策 |
| コードへのリンクは `https://github.com/{owner}/{repo}/blob/{そのファイルを最後に変えた commit}/{path}`。remote が GitHub でなければリンクを省いて `path` だけ残す | Git 管理のファイルなので、GitHub 上でも手元でも開ける必要がある。サブモジュール内への相対リンクは GitHub 上で開けない。commit 固定なので消えた提出も読める |
| マーカーに `repo` を持たせ、`--repo` で別の人の提出リポジトリを渡したときは別の節として足す（見出しは `### submission-N（{owner}）`）。`authors` に `git config user.name` がいなければ足す | 提出は人ごとに別物で、同じ `submission-2` でも中身が違う。人ごとのフォルダは作らない（共通ベースライン 3） |
| Sync がトピックのフォルダを動かすとキーの `path` が変わり、「旧 path の削除＋新 path の追加」になる。自動で付け替えはしない | まれな操作で、付け替えを誤るとメモが別の提出に付く。`check` に出るので手で移す |
| 対象はサブモジュールの作業ツリーではなく、チェックアウトしている commit（`HEAD`） | `just log-sync` は `git submodule update --remote` の後に動くので、最新の Sync を見る |
| 問題文・提出コードは貼らない。要約と URL・permalink だけ | 問題文は第三者の著作物（leet AGENTS.md「ガードレール」）。コードはリンクで足りる。別解として自分で書き直したコードは `*.py` に置いてよい |
| `neetcode-notes/` は全問の記録、`solutions/` はそこから選んで書き直したもの。昇格しても `neetcode-notes/` は消さない | 役割を分ける（概要の「主要な決定事項」） |
| lint（`tools/lint_repo.py`）の検査: フォルダ名がスラッグ（kebab-case）、`README.md` の frontmatter `authors`・`created`・`updated`・`source`・`difficulty`（空か Easy/Medium/Hard）、`## 提出` 見出しがある、置けるのは `README.md`・kebab-case の `*.py`・`*.md`、一覧に載っている、相対リンクが解決し `problems/` を指さない | 共通ベースライン 7。規約と検査を同じコミットで入れる |
| 中身が変わらないファイルは書き直さない。書くときは一時ファイルに書いてから置き換え、改行コード（CRLF/LF）と BOM を元のまま保つ | 開いているエディタとの衝突、途中で落ちたときの欠け、Windows で編集したファイルの改行の書き換えを防ぐ |
| `log.csv` の `note` 列は残す。短い一言は `note`、長いメモ・講評は `neetcode-notes/` | 既存の記録と `due` の出力を変えない。キー（problem・submission）が同じなので行き来できる |
| 同期は Git 管理のファイルを書き換えるので、`just log-sync` の後に `git diff neetcode-notes` で確かめてからコミットする（同期はコミットしない） | 自動でコミットすると、意図しない書き換えに気づけない |
| 動作確認は `mktemp -d` の一時ディレクトリで行う: サブモジュールを `git clone` して変更・削除・復活のコミットを手で作り、`--repo` とメモの出力先（`--notes`）・`--log` をその一時ディレクトリに向けて、状態の表の全行を試す。サブモジュールで `git worktree` は使わない | サブモジュールの履歴は追加だけで、変更・削除の実例が無い。worktree はサブモジュールの `.git` に書き込み、`temp/` は参照専用 |

## ルール更新ポイント

- `neetcode-notes/AGENTS.md`（新規）: 置き方・frontmatter・本文の見出し（`## まとめ` は自由、`## 提出` はツールが節を足す）・ツールが管理する行（エージェントも書き換えない）・問題文とコードを貼らない・昇格との関係。同期の規則の正本は `neetcode/submissions.md` で、ここからリンクする
- leet `AGENTS.md`: 「このリポジトリの役割」の表に `neetcode-notes/`（Git 管理）。「作業ごとに読むもの」にメモを書く行。「解答記録」に `log-sync` がメモも同期すること・`log-check`。「当てはめ」2（共有物）・3（作成者）・4（昇格元）・5（提出の講評は各提出節の「AI 講評」に追記）
- leet `solutions/AGENTS.md`: 昇格元に `neetcode-notes/{slug}/` を加える
- leet `README.md`: フォルダの表・学習の流れ・「解答記録」「検査」「フォルダ構成」
- `tools/lint_repo.py` の docstring

## 進め方

- **実行主体**: メインエージェント。同期ロジックは小さいので委任しない。
- **TODO化**: (1) `neetcode-notes/` の規約（AGENTS.md・README.md）と lint、(2) `neetlog.py` の同期と `check`、(3) 一時ディレクトリでの状態の表の全行の確認、(4) 実データで初回同期して `git diff` を確かめ、ドキュメント更新と `just lint`。コミットは (4) の後に1回し、push とルートの参照更新まで行う。

## 実行中に判明した変更

- `> 同期` の通知行は、マーカー直下ではなく `コード:` のリンク行の下に置く（リンク行が引用の続きとして通知に吸い込まれて表示されるため）。leet の `submissions.md` と `neetcode-notes/AGENTS.md` もこの形
- 雛形の見出しはスラッグからの仮の名前。初回同期の後、14 問の問題名と `difficulty` を NeetCode API の値で手で埋めた
- 一覧（`neetcode-notes/README.md`）は `nc-index:start`〜`end` の間を同期のたびに各メモから作り直す（行を足すだけでなく、見出し・難易度・最終提出日の変化も反映するため）
