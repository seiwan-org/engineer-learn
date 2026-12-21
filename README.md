# engineer-learn

エンジニアとしての学習記録を置くリポジトリ。分野ごとにサブモジュールに分かれていて、ふだんはサブモジュールのフォルダだけを開いて作業する。

| サブモジュール | 学ぶもの | 主な活動 | 入口 |
| --- | --- | --- | --- |
| [concepts](https://github.com/seiwan-org/concepts) | 技術の概念 | 解説を読む・書く（`knowledge/`）、短期メモ（`scratch/`） | [concepts/README.md](concepts/README.md) |
| [design](https://github.com/seiwan-org/design) | 設計判断（system / code） | 完成設計を読む（`reading/{分野}/{単元}/`）、お題に自由回答して AI のフィードバックを受ける（`practice/{分野}/{単元}/`・Git 外の `workspace/`）。分野・単元と順番の正本はルートの `learning/curriculum.yaml` | [design/README.md](design/README.md) |
| [leet](https://github.com/seiwan-org/leet) | アルゴリズム（LeetCode, Python） | 問題を解いて講評を受ける（Git 外の `problems/`）、残す解法を `solutions/` へ | [leet/README.md](leet/README.md) |
| [zenn](https://github.com/seiwan-org/zenn) | 技術記事（Zenn 形式、Zenn との連携は切ってあり公開されない） | 記事を書く（`articles/`）、記事用の資料・検証コード（`resources/`） | [zenn/README.md](zenn/README.md) |

## 使い始める

```sh
git clone --recurse-submodules https://github.com/seiwan-org/engineer-learn.git
```

clone 済みでサブモジュールが空なら `git submodule update --init --recursive` を実行する（leet の中にもサブモジュールがある）。サブモジュールはそれぞれ独立したリポジトリなので、1つだけ使うならそのリポジトリを直接 clone してもよい。

作業は `concepts/` などのフォルダをエディタやエージェントで直接開いて行う。ルール（`AGENTS.md`）・スキル（`.claude/skills/`）・検査（`just lint`）は基本的にサブモジュールの中にある。例外は次の学習システムで、これだけはルートにあり、ルートを開いて使う。

## 学習システム

concepts の解説と design の読み物・お題を、決まった順に読み進めて理解度を記録する仕組み。トピックの階層（分野 > 単元 > トピック）と学ぶ順は `learning/curriculum.yaml`、学習記録は `learning/topics/` にある。記録と正本がルートにあるので、**ルート（このフォルダ）を開いたときだけ使える**。サブモジュールを単体で開いたときは、従来どおり読み書きするだけ。

ルートを開いたエージェントに次のように頼む（`learning` スキルが動く）。

| 頼み方 | すること |
| --- | --- |
| 「次なに読む？」「今どこまで？」「復習ある？」 | 記録を集計して、次の題材の候補を理由付きで出す・進み具合をまとめる |
| 「インデックスの 01〜03 読んだ」 | 読んだ章を記録する（全章で理解度 1） |
| 「テストして」 | 自分の記録ファイルに、資料を見て手を動かす設問を3〜5問書く（長文の説明や暗記は不要）。`回答:` の下に答えを書く |
| 「採点して」 | 採点と講評（間違いにはヒントから）を書き、理解度と次の復習日を更新する |

自分で見るときは `just status`・`just next`・`just due`。記録は Git 管理で、ほかの人の進み具合も見られる。学習者ごとのファイル（`learning/**/learners/{自分}.md`）を持つのは `learning/` だけ（下の「人ごとのフォルダは作らない」の例外。理由は [learning/AGENTS.md](learning/AGENTS.md)）。使い方の詳細は [learning/README.md](learning/README.md)。

## 4つに共通する約束

細かい規約は各サブモジュールの `AGENTS.md`「共通ベースライン」節にあり、4つで同じ文面になっている。要約すると次のとおり。

- **入口**: `README.md` は人向け、`AGENTS.md` はエージェント向け、`CLAUDE.md` は `@./AGENTS.md` だけ。
- **置き場所**: Git 管理の共有物、Git 外の個人の作業場（leet の `problems/`・design の `workspace/`。concepts・zenn には無い）、`temp/` を分ける。
- **作成者**: 共有物には frontmatter `authors`・`created`・`updated` を付ける。人ごとのフォルダは作らない（ルートの `learning/` だけは学習者ごとのファイルを持つ例外）。
- **昇格**: 個人の作業から共有物へは、共有物の書式に書き直して移す。
- **AI フィードバック**: 学習者の文面は書き換えず、ファイル末尾に日付見出しで追記する。答えはいきなり出さずヒントから。
- **図と調査・検査**: 図は Mermaid（`diagram` スキル）、調べ物は `web-lookup` スキル、最後に `just lint` を通す。

## このフォルダにあるもの

| パス | 中身 |
| --- | --- |
| `concepts/`・`design/`・`leet/`・`zenn/` | サブモジュール |
| [learning/](learning/README.md) | 学習システム（階層の正本 `curriculum.yaml`・学習記録・集計スクリプト） |
| `.claude/skills/learning/` | 学習システムのスキル（`.agents/skills` はそこへのリンク） |
| `justfile` | `just status`・`just next`・`just due`・`just lint`・`just sync` |
| [plans/](plans/AGENTS.md) | リポジトリをまたぐ作業（再編など）の実装プラン。1つのサブモジュール内で済む作業のプランはそのサブモジュールの `plans/` に置く |
| [AGENTS.md](AGENTS.md) | ルートで作業するエージェント向けのルール（サブモジュールの更新手順など） |
