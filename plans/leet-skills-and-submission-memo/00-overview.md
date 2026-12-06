---
type: Plan
status: implementing-in-progress
---

## 実装ステータス

- [x] [01-leetcode-skill.md](01-leetcode-skill.md) — leet2md.py・leet-review・leet-promote を `leetcode` スキル1つに同梱する
- [ ] [02-neetcode-skill.md](02-neetcode-skill.md) — NeetCode 用の `neetcode` スキルを作り、NeetCode の取得と neetlog.py を移す
- [ ] [03-submission-memo.md](03-submission-memo.md) — Git 管理の `neetcode-notes/` に問題ごとのメモを作り、提出を差分同期する

# leet のスキル統合と NeetCode 提出メモ 実装プラン - 概要

> 作業は leet サブモジュールの中だけで済むが、leet には `plans/` が無いため、ルートの `plans/` に置く（[plans/AGENTS.md](../AGENTS.md)「導入先固有の運用」では本来サブモジュール側に置く作業）。leet に `plans/` を導入したら、そちらへ移してよい。

## 要件

- NeetCode の問題ごとに、提出へのメモ・解答のまとめ・別解・関連内容を書ける Git 管理の場所を作る。`neetcode-submissions/` は GitHub Sync が push するので一切触らない。
- メモは提出リポジトリの外に置くので、提出が増えた・変わった・消えたときに、メモ側を壊さずに差分で追従できる仕組みを持たせる。
- `leet2md.py`・`leet-review`・`leet-promote` を1つのスキル（`leetcode`）に同梱して、ルートのスクリプトとスキルの数を減らす。
- 同じ形の `neetcode` スキルを作り、NeetCode の問題取得・提出の取り込み・提出への講評をスキル経由で行えるようにする。

## 実装ステップ

1. [01-leetcode-skill.md](01-leetcode-skill.md) — `leetcode` スキルを新設し、旧スキル2つと `leet2md.py` を移して消す。LeetCode 専用にし、雛形生成を共通モジュールに切り出す
2. [02-neetcode-skill.md](02-neetcode-skill.md) — `neetcode` スキルを新設し、NeetCode の取得と `tools/neetlog.py` を移す。講評・昇格は `leetcode` の手順を参照する
3. [03-submission-memo.md](03-submission-memo.md) — `neetcode-notes/{slug}/README.md`（Git 管理）を作り、「提出」節に提出ごとの節を `just log-sync` で差分同期する。ほかの節と別解ファイルは自由に書く

## 主要な決定事項

| 決定 | 理由 |
| --- | --- |
| スキル名は `leetcode`・`neetcode`。それぞれ「取得・講評・昇格（neetcode は提出の同期も）」の入口を1つの SKILL.md に持ち、手順の詳細は同梱の `review.md`・`promote.md` などに分ける | スキル数を減らしつつ、SKILL.md は振り分けだけにして読み込み量を抑える（段階的開示） |
| 講評・昇格の手順の正本は `leetcode` スキル側。`neetcode` は差分（提出コードの読み方・講評の書き先）だけを書き、残りは `../leetcode/review.md` などへリンクする | 2つのスキルに同じ手順を書くとずれる |
| 雛形（`problem.md`・`approach.md`・`solution-*.py`・「AI 講評」欄）の生成は `leetcode/scripts/scaffold.py` に1つだけ置き、両スキルの取得スクリプトが import する | 作業場の書式を1か所で決める。`neetcode` は `leetcode` に依存する（SKILL.md 冒頭のコメントに明記） |
| メモは Git 管理の新しいトップフォルダ `neetcode-notes/{slug}/` に置く。`README.md`（まとめ・提出ごとの節）と、別解などの `*.py`・補足の `*.md` を置ける | メモは解答のまとめ・別解など広い内容で、残して共有したい。`solutions/` は「選んで書き直したものだけ・全問は置かない」場所で書式も厳しいので混ぜない。フォルダ名はサブモジュールの問題フォルダ名（NeetCode のスラッグ）と同じにする |
| `neetcode-notes/` は全問の記録、`solutions/` はそこから選んで他人向けに書き直したもの。NeetCode の問題の昇格元に `neetcode-notes/{slug}/` を加える | 役割を分けて重複を避ける（共通ベースライン 4 の昇格） |
| メモには提出コードをコピーせず、GitHub の commit 固定リンク（permalink）と、ツールが管理するマーカー行（提出リポジトリ・パス・blob ハッシュ・日付）だけを置く | コピーすると Sync 側の変更に追従する必要が出る。blob ハッシュで「変わった」を検出できる。サブモジュール内への相対リンクは GitHub 上で開けない |
| メモの同期は `just log-sync` に組み込み、`problems/log.csv` と同じ走査で行う | 解答記録とメモの取り込み漏れを別々に管理しない |
| `leetcode` は LeetCode、`neetcode` は NeetCode（`nc-*`・neetcode.io）と、両方の `description` に相手の担当を書き分ける | 「講評して」などのトリガーは両サイトに当てはまり、片側だけに書くと自動選択がぶつかる |
| スキル名が変わるので `/leet-review`・`/leet-promote` の直接呼び出しは使えなくなる。別名は残さない | スリム化が目的。README のスキル表で新しい名前を案内する |
| 動作確認の出力・試験用の clone は Git 外の一時ディレクトリ（`mktemp -d`）に置き、leet の `temp/` は使わない | leet AGENTS.md のガードレールで `temp/` は「参照専用。編集しない」 |

## 変更/新規ファイル一覧

（すべて `leet/` 配下。各ファイルの役割・読むべき既存ファイルは各ステップを参照）

### 新規

- `.claude/skills/leetcode/SKILL.md`・`review.md`・`promote.md`・`fetch.md`
- `.claude/skills/leetcode/scripts/fetch.py`・`scaffold.py`
- `.claude/skills/neetcode/SKILL.md`・`fetch.md`・`submissions.md`
- `neetcode-notes/README.md`（一覧）・`neetcode-notes/AGENTS.md`・`CLAUDE.md`（書き方）、`neetcode-notes/{slug}/README.md`（初回同期で今ある 14 問ぶん）
- `.claude/skills/neetcode/scripts/fetch.py`・`neetlog.py`（`tools/neetlog.py` を移動）

### 変更

- `AGENTS.md`・`README.md`・`solutions/AGENTS.md`・`justfile`
- `tools/lint_repo.py`（`leetcode`・`neetcode` スキルの `*.md` を相対リンク検査の対象に足す〈Step1〉、`neetcode-notes/` の検査を足す〈Step3〉）
- ルートの `plans/AGENTS.md`（「使えるスキル」の `leet-review` の記述）

### 削除

- `leet2md.py`・`.claude/skills/leet-review/`・`.claude/skills/leet-promote/`・`tools/neetlog.py`

## ルール更新ポイント

- leet `AGENTS.md`（Step1・2・3）: 「作業ごとに読むもの」の表を2スキルに差し替え。「leet2md.py」節はスキルの `fetch.md` へ移して1行のポインタにする。「解答記録」節のスクリプトのパスを直し、提出メモの扱い（マーカー行はツールが管理、ほかは手で書く）を足す。「当てはめ」表の 4・5 のリンク先を差し替える。Step3 で「このリポジトリの役割」の表と「当てはめ」2・3・4・5 に `neetcode-notes/` を足す（5 は「提出の講評は `neetcode-notes/{slug}/README.md` の各提出節の『AI 講評』に追記」）
- leet `neetcode-notes/AGENTS.md`（Step3, 新規）: メモの置き方・本文の見出し・ツールが管理する行。書き方が違うフォルダなので AGENTS.md を置く（共通ベースライン 1）
- leet `solutions/AGENTS.md`（Step3）: NeetCode の問題の昇格元に `neetcode-notes/` を加える
- leet `solutions/AGENTS.md`（Step1）: 昇格手順へのリンクと `leet2md.py` の記述
- ルート `plans/AGENTS.md`（Step1）: 「使えるスキル」の `leet-review` を `leetcode`・`neetcode` に

## 進め方

- **TODO化**: ステップ一覧の各項目を1つの TODO にする。順に依存する（Step2 は Step1 の `scaffold.py`、Step3 は Step2 で移した `neetlog.py` を前提にする）ので並行しない。
- **コミット**: 各ステップの終わりに leet でコミットする。ただし Step1 の後は NeetCode の取得手段が一時的に無くなるので、leet の push とルートの参照更新（`git add leet` してコミット。ルート [AGENTS.md](../../AGENTS.md)「サブモジュールの扱い」）は Step2 の完了後にまとめて行う。Step3 は完了ごとに push・参照更新する。
