---
type: Plan Step
status: implementing-done
---

# Step 1: 画像の置き場所を決め、imagegen-cli スキルを design に入れる

## やること

- `concepts/.claude/skills/imagegen-cli/` を `design/.claude/skills/imagegen-cli/` にコピーする（4ファイル。中身は変えない）。
- design の規約に、生成画像の置き場所（`answers/{scale}/{slug}/img/`・`reading/{scale}/{slug}/img/`）と、取り込み時の「補足（AI）」の書き方を足し、`tools/lint_repo.py` を同じコミットで合わせる。
- `imagegen` CLI は導入済み（2026-12-06）。`imagegen config` でキーが見えることだけ確かめる。

## 読むべきファイル・実行推奨Grep

**コピー元と、design 側の置き方を確認するため（優先度: 高）**

- 読む: `concepts/.claude/skills/imagegen-cli/SKILL.md`・`README.md` — 前提（`imagegen` の導入とキー）、concepts 固有の記述が無いか（あれば diagram スキルと同じく、コピー時にその記述だけ外すかを判断する）
- 読む: `design/.claude/skills/diagram/SKILL.md` の冒頭コメントと「1. 形式を選ぶ」 — 「画像の置き場所が AGENTS.md に決まっていないときは Mermaid だけ」の条件。今回の規約追加でこの条件を満たす
- 確認: `ls -la design/.agents` — `skills -> ../.claude/skills` のシンボリックリンクなので、`.claude/skills/` に置けば `.agents` 側は自動で見える（共通ベースライン 8）

**規約と lint の現状を確認するため（優先度: 高）**

- 読む: `design/tools/lint_repo.py` の `check_answers`（`answers/{scale}/{slug}/` は `YYYY-MM-DD-{名前}.md` だけを許す）と `check_reading_topic`（フォルダは `decisions/`・`deliverables/` だけ）、リンク検査（`LINK_RE` は画像リンク `![]()` も検査する）
- 読む: `design/answers/AGENTS.md`（置き方・本文・「学習者が書いていない設計を足さない」）、`design/reading/AGENTS.md`（置き方の木）、`design/AGENTS.md`（「作業ごとに読むもの」・当てはめ表）

**スキルの入手経路を確認するため（優先度: 中）**

- 実行: `skill-tools list-skills | grep imagegen` — 登録元は `/Users/seiwan/C/AI/tools/_plugin/my-tools/skills/imagegen-cli`。concepts のコピーと差分が無いか `diff -r` で見る（差分があれば、どちらを入れたかをコミットメッセージに書く）

## 触るファイル

### 新規

- `design/.claude/skills/imagegen-cli/SKILL.md`・`README.md`・`prompting.md`・`reading-images.md` — concepts からコピー

### 変更

- `design/AGENTS.md` — 「作業ごとに読むもの」に「画像を作る → imagegen-cli スキル」を1行。「このリポジトリでの当てはめ」の表に「6. 図と調査」の行を足し、挿絵の置き場所を書く
- `design/answers/AGENTS.md` — 置き方に `img/`（生成した挿絵だけ。ファイル名は英小文字ケバブケース）、本文に「取り込み時に依頼者が補完を許したときは、補った箇所を `> 補足（AI）:` で区別する」例外
- `design/reading/AGENTS.md` — 置き方の木に `img/` を1行
- `design/tools/lint_repo.py` — `answers/{scale}/{slug}/img/` と `reading/{scale}/{slug}/img/` を許す（中は画像ファイルとサイドカー `.json` だけ、など。`imagegen` が `<name>.json` と `<name>.preview.jpg` を出すので扱いを決める）。docstring の Checks も直す

## 決定事項・注意点／落とし穴

| 決定 | 理由 |
| --- | --- |
| スキルは依頼どおり concepts からコピーする（`skill-tools install-skills` は使わない） | 依頼の指定。共通ベースライン 8 は「既製スキルは skill-tools で入れる」だが、concepts と同じ版を揃える意図とみなす。差分が無ければ結果は同じ |
| `imagegen` が出す縮小版 `*.preview.jpg` はコミットしない（`.gitignore` に足すか、生成後に消す） | 縮小版は確認用（imagegen-cli「HTML に載せるのは元画像」）。サイドカー `.json`（プロンプト・費用）は再生成の手がかりになるので残すかを、生成物を見て決める |
| 画像は `.webp` か圧縮した `.jpg` で保存する | 1枚数百KBの PNG を何枚も Git に入れない。透過は要らない |
| 共通ベースライン節は変えない | 4リポジトリ共通の文面（ルート AGENTS.md）。design 固有の置き場所は当てはめ表に書く |

- `imagegen` はプラン作成時（2026-12-06）にユーザーの了承を得て `skill-tools install-tools imagegen` で入れた。既定の出力先が `temp/imagegen`（ルートの `temp/`）なので、生成時は必ず `-o` で `design/answers/system/{slug}/img/` を指定する。
- スキル本文は「HTML のスライドや資料」向けに書かれている。Markdown に載せる場合の書き方（`![alt](img/xxx.webp)`）は design 側の AGENTS.md に書き、スキル本文は直さない（concepts と揃えておくため）。
- lint を直したら、まだ `img/` が1つも無い状態でも `just lint` が通ることを確かめる。

## ルール更新ポイント

- `design/AGENTS.md`・`design/answers/AGENTS.md`・`design/reading/AGENTS.md`・`design/tools/lint_repo.py` を1コミットで（上の「触るファイル」）。規約と検査を同時に変える（共通ベースライン 7）。
- concepts 側の imagegen-cli は変えない。将来どちらかを直すときに揃えられるよう、design の SKILL.md は逐語コピーにする。

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: (1) スキルのコピー＋規約・lint の変更を design で1コミット、(2) ルートで `design` の参照を更新して1コミット。

## 実行中に判明した変更

- 2026-12-06: concepts のコピーは skill-tools の登録元と差分なし。サイドカー `.json` は残す（コミットする）、`batch` の仕様 `.yaml` も `img/` に置けると決めた（「決定事項」の保留を解消。overview の決定事項に1行足した）。
- 2026-12-06: `reading/AGENTS.md` は木の1行に加え、載せ方の1項目を足した。design コミット `887c9e3`。
