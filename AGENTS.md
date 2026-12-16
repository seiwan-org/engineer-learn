# engineer-learn — エージェント向けルール

人向けの概要は [README.md](README.md)。このファイルは、ルートを開いて作業するときだけ読まれる。サブモジュール（`concepts/`・`design/`・`leet/`）を単体で開いたときは読まれないので、サブモジュールの中で必要なルールはここに書かず、各サブモジュールの `AGENTS.md` に書く。

## サブモジュールの扱い

- サブモジュールの中のファイルを変えるときは、そのサブモジュールの `AGENTS.md` に従い、サブモジュールの中でコミットする。
- そのあとルートで `git add {サブモジュール}` して参照を更新し、ルートでもコミットする。ルートのコミットには「どのサブモジュールの何を取り込んだか」を書く。
- ルートの参照は、サブモジュール側で push 済みのコミットを指すようにする（未 push のコミットを指すと、ほかの人の `git submodule update` が失敗する）。
- 4つの `AGENTS.md`（concepts・design・leet・zenn）の「共通ベースライン」節は同じ文面にする（正本は concepts）。変えるときは4つ揃えて直す。

## 階層の正本

- concepts・design のトピックの階層（分野 > 単元 > トピック）と学ぶ順・前提（`requires`）の正本は、ルートの `learning/curriculum.yaml`。
- トピックの追加・移動・名前変更・並べ替えは、この正本を直して `just lint`（検査）→ `just sync`（各サブモジュールへ生成コピーを書き出す）の順に行う。
- 生成コピー（`concepts/knowledge/curriculum.yaml`・`design/curriculum.yaml`）は手で直さない。
- `just sync` のあと、各サブモジュールで生成コピー（と教材の移動）をコミット・push し、ルートで正本とサブモジュールの参照を更新してコミットする（「サブモジュールの扱い」）。

## 学習システム

- `learning/` は学習システムの置き場所（階層の正本・学習者ごとの記録・集計スクリプト）。記録を読み書きするときは [learning/AGENTS.md](learning/AGENTS.md) に従う。
- 「読んだ」「テストして」「採点して」「次なに読む？」「今どこまで？」と頼まれたら `learning` スキル（[.claude/skills/learning/SKILL.md](.claude/skills/learning/SKILL.md)）の手順で回す。状況は `learn.py {status|next|due} --json` の出力からつかみ、教材本文は出題・採点のときに対象の章だけ開く。
- 現状・次の題材・復習期限は `just status`・`just next`・`just due`、記録の検査は `just lint` に含む。
- スキルの実体は `.claude/skills/`、`.agents/skills` はそこへの相対リンク（サブモジュールの共通ベースライン 8 と同じ形）。

## プラン

リポジトリをまたぐ作業のプランは `plans/AGENTS.md` に従い、ルートの `plans/` に置く。1つのサブモジュール内で済む作業のプランは、そのサブモジュールの `plans/` に置く。

## 置き場所

- `learning/` は学習の階層の正本と学習記録（Git 管理）。学習者ごとのファイルを持つのはここだけ（理由は [learning/AGENTS.md](learning/AGENTS.md)）。
- `temp/` は Git 外の一時置き場。編集・コミットしない。
