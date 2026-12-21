---
type: Plan Step
status: planning-breakdown
---

# Step 6: スキルの統合と、旧記録・ルール・README の整理

> [00-overview.md](00-overview.md) の続き。Step2〜5 が終わってから行う。

## やること

- `interactive-learning` の SKILL.md を、旧 `learning` スキルの手順を吸収した1本に書き直す。流れ: トピックを決める → 章を開く（ブラウザ）→ 「読んだ」（ブラウザの読了か、会話で `learn.py read`）→ 「テストして」（問題集から選び、足りなければ章の該当節だけ読んで作る → `test create` → テスト画面のリンク）→ 「採点して」（`test show --with-answers` → 章の該当節を根拠に採点 → `grade` → 良い設問・つまずきを問題集へ追記）→ 「次なに読む？」「今どこまで？」「復習ある？」（`next`/`status`/`due --json`）→ 補足の小教材（既存の JSON 教材）→ 書き出し（`export`）。
- `description` を、旧 `learning` のトリガー（「読んだ」「テストして」「採点して」「次なに読む？」など）を含む形に直す。design・leet には使わないと書く。
- `.claude/skills/learning/` を削除し、`references/questions.md` は Step3 で移した版を使う。
- 旧記録 `learning/topics/`・`learning/learners/` を削除する。
- concepts サブモジュールの上流版 `concepts/.claude/skills/interactive-learning/` を削除し、`concepts/README.md`（スキル表・skill-tools の説明）と `concepts/plans/AGENTS.md`（スキル表）から外して「学習はルートを開いて行う」と書く。
- ルール・README を新しい仕組みに合わせる。

## 読むべきファイル・実行推奨Grep

**吸収する手順を確認するため（優先度: 高）**

- 読む: `.claude/skills/learning/SKILL.md` — 原則（状況はスクリプト出力だけでつかむ・教材は対象の章だけ開く・本人の文面を書き換えない・ヒント先行）と各手順。design・level 3 の節は捨てる
- 読む: `.claude/skills/interactive-learning/SKILL.md` — 既存 JSON 教材の手順（残す部分）

**旧仕組みへの参照を洗い出すため（優先度: 高）**

- Grep: `rg -n 'learn\.py|learning スキル|learning/topics|learning/learners|learners/|--learner|interactive-learning' -g '!temp' -g '!plans/concepts-learning-db/**' .` — ルート・サブモジュールの文書に残る旧参照（concepts の README・design の README/AGENTS にあれば、それぞれのサブモジュールで直す）

## 触るファイル

### 変更

- `.claude/skills/interactive-learning/SKILL.md` — 統合した手順（`${CLAUDE_SKILL_DIR}` 前提のパスをルート相対の `learning/` に直す）。`meta` にこのリポジトリ専用のフォークであること・skill-tools で入れ直さないことを書く
- `concepts/README.md`・`concepts/plans/AGENTS.md` — 上流版 `interactive-learning` の記述を外す（concepts でコミット・push）
- `design/AGENTS.md` — 正本を持つ理由の「学習記録とつなぐため」を外す（design でコミット・push）
- `.claude/skills/interactive-learning/references/material-format.txt`・`usage.txt` — 新しい保存先・CLI 入口・章/テストの API を反映（もしくは `learning/` 側へ移してリンクにする）
- `learning/AGENTS.md` — 置き場所の表（`curriculum.yaml`・`questions/`・`app/`・`tools/`・`.local/`）、設問ファイル（Step3 で追加済み）、DB と書き出し、`next` の規則、検査とコマンド。「人ごとのファイルを持つ例外」「個人の記録」「トピック共通の記録」「プロフィール」の節を削除
- `learning/README.md` — 人向けの使い方（`just learn` でブラウザ、エージェントへの頼み方、記録はローカル DB で Git に入らない・書き出しは `just export`）。design は対象外と明記
- ルート `AGENTS.md` —「学習システム」節: `learning` スキル → `interactive-learning`、コマンド名、記録が Git 外であること
- ルート `README.md` — 学習システムの説明（design を対象から外す）と、共通ベースラインの要約にある「ルートの `learning/` だけは学習者ごとのファイルを持つ例外」の記述を消す
- `justfile` — コメントの更新

### 削除

- `.claude/skills/learning/`
- `learning/topics/`、`learning/learners/`
- `concepts/.claude/skills/interactive-learning/`

## 決定事項・注意点／落とし穴

- `.agents/skills` は `.claude/skills` へのリンクなので、スキルの削除は `.claude/skills/learning/` だけでよい。
- design の README・AGENTS に旧 learning への言及があれば design サブモジュール側で直す（対象外でも誤った案内は残さない）。サブモジュールを触ったら、そのサブモジュールでコミット・push → ルートで参照更新。
- 削除の前に `learning/topics/` の問題集が Step3 で移せていることを確かめる。
- `just lint` が通ること（旧 `learn.py lint` の記録検査は新しい lint に置き換わっている）。

## ルール更新ポイント

- このステップそのものがルール更新（`learning/AGENTS.md`・ルート `AGENTS.md`・SKILL.md）。

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: (1) SKILL.md の統合と `learning` スキルの削除、(2) 旧記録の削除、(3) ルール・README・justfile。最後に `just lint` を0エラーにし、通しで「読んだ → テスト → 採点 → 次」を1トピックで試す。
