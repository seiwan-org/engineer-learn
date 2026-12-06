---
type: Plan Step
status: implementing-done
---

# Step 1: design のファイルを system / code へ移し、lint を追従させる

## やること

design リポジトリで、お題・読み物を `system/`・`code/` の下へ `git mv` し、壊れる相対リンクと一覧のリンクを直し、`tools/lint_repo.py` を新しい配置で検査するよう書き換える。パスに関わる規約の文面も同じコミットで直し（共通ベースライン 7）、このコミットの時点で `just lint` のエラーを0にする。役割・定義・スキルの文面は Step2。

## 読むべきファイル・実行推奨Grep

**今の検査内容をつかむため（優先度: 高）**

- 読む: `design/tools/lint_repo.py` — `check_reading`・`check_practice`・`check_answers`・`check_links`・`check_rule_files` の AGENTS.md の位置チェック（`*/**/AGENTS.md`）
- 読む: `design/practice/README.md`・`design/reading/README.md`・`design/answers/README.md` — 一覧の表の形（lint は `]({slug}.md)`・`]({slug}/README.md)` の文字列で照合している）

**パスの規約の文面を洗い出すため（優先度: 高）**

- Grep（design の `*AGENTS.md`）: `\{slug\}` — 当てはめ表の行 2〜5、workspace 節（「`{slug}` は `practice/{slug}.md` と同じ」）、「書いた後に更新するもの」、`practice/AGENTS.md`・`answers/AGENTS.md` の置き方、`answers/AGENTS.md` の本文テンプレートのリンク `../../practice/{slug}.md`、`reading/AGENTS.md` の木

**壊れるリンクを洗い出すため（優先度: 高）**

- Grep（design で）: `\]\(\.\./\.\./practice/` — 読み物からお題へのリンク（現状4ファイル6本: `rate-limiter/01-design.md`・`aws.md`、`serverless-media-pipeline/01-design.md` に3本、`private-network-app/01-design.md`）
- Grep（design で）: `\]\(\.\./AGENTS\.md\)` — `reading/{slug}/QA.md` から `reading/AGENTS.md` へのリンク（深さが1段増えると `../../AGENTS.md` になる）
- Grep: `\]\(\.\./[a-z-]+/` — 読み物どうしのリンク。同じ `system/` の中で動くので直さなくてよいことを確かめる

## 触るファイル

### 変更（移動）

- `design/practice/react-search-list.md`・`react-server-components-dashboard.md` → `design/practice/code/`
- `design/practice/` のそれ以外のお題 → `design/practice/system/`
- `design/reading/{slug}/`（16題材すべて） → `design/reading/system/{slug}/`

### 変更（中身）

- `design/reading/system/**/*.md` — `../../practice/x.md` を `../../../practice/system/x.md` に、`QA.md` の `../AGENTS.md` を `../../AGENTS.md` に
- `design/practice/README.md` — 表を「system」「code」の2節に分け、リンクを `system/x.md`・`code/x.md` に
- `design/reading/README.md` — リンクを `system/{slug}/README.md` に。節は「system」だけ（code は「まだ無い」と1行）
- `design/answers/README.md` — 表の列の説明を `{scale}/{slug}/…` 前提に（行はまだ無い）
- `design/tools/lint_repo.py` — 下の「決定事項」のとおり
- `design/AGENTS.md` — 当てはめ表の行 2〜5 のパス、workspace 節（slug は `practice/{scale}/{slug}.md` と同じで、規模をまたいで一意）、「書いた後に更新するもの」（3つの一覧とも「該当する規模の節」）
- `design/practice/AGENTS.md`・`design/answers/AGENTS.md`・`design/reading/AGENTS.md` — 置き方のパスを `{scale}` 入りに、answers の本文テンプレートのリンクを `../../../practice/{scale}/{slug}.md` に

## 決定事項・注意点／落とし穴

| 決定 | 理由 |
| --- | --- |
| 規模の名前は定数 `SCALES = ("system", "code")` で持ち、`practice/`・`reading/`・`answers/` 直下は README.md・AGENTS.md・CLAUDE.md と `SCALES` のフォルダだけを許す | 規模を足すときに直す所を1か所にする |
| 規模のフォルダが無いのは許す（`reading/code/` はまだ無い） | git は空のフォルダを持てない |
| 一覧の照合は `]({scale}/{slug}.md)`・`]({scale}/{slug}/README.md)`・`]({scale}/{slug}/{file})` に変える | 一覧はフォルダ直下の README から相対で書く |
| `answers/{scale}/{slug}/` は `practice/{scale}/{slug}.md` と同じ規模・slug であることを検査する | 回答とお題の規模がずれるのを防ぐ |
| system と code で同じ slug があればエラーにする（practice・reading とも）。`reading/{scale}/{slug}/` と同じ slug のお題があれば、規模が同じであることも検査する | `workspace/{slug}/` が平らなまま一意に決まり、昇格先の規模がずれないようにする |
| AGENTS.md / CLAUDE.md の置き場所の検査は今の glob `{top}/*/**/{name}` のまま、対象に `practice` を足すだけにする | `**` は0段にも一致するので `reading/system/AGENTS.md` も既にエラーになる。深くすると規模フォルダへの AGENTS.md を許してしまい、「規模ごとに置かない」決定と矛盾する |
| `check_links` の practice → answers 禁止は、ネストしても `practice` が親にあれば効く今の書き方のままでよいことを確かめる | `practice in path.resolve().parents` は深さによらない |

- 注意: `reading/*/deliverables/*/OUTLINE.md` の `reading/{slug}/deliverables/…` は過去の確認事項を書いた地の文。リンクではないので直さない。
- 注意: `git mv` はフォルダ単位で行い、移動と中身の変更を同じコミットに入れる（間の状態では lint が通らない）。
- 注意: 手元に `design/workspace/` は無いが、ほかの人の環境にはあり得る。slug を変えないので影響しない。

## ルール更新ポイント

- `design/tools/lint_repo.py` の docstring「Checks:」と、各 AGENTS.md のパスの規約を同じコミットで直す（このステップ。共通ベースライン 7）。役割・定義は Step2。

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: 「移動＋リンク修正＋一覧」「lint_repo.py」「AGENTS.md のパスの規約」の3項目。`just lint` が通った時点で design で1コミットにまとめる。

## 実行中に判明した変更

- lint: `practice/{scale}/` の AGENTS.md・CLAUDE.md はお題の検査から外した（置き場所のエラーは `check_rule_files` が出すので、重複エラーを1件にするため）。`answers/README.md` は表が空なので規模の節は作らず「最初の回答を足すときに作る」と1段落にした。詳細は [progress/01-design-results.md](progress/01-design-results.md)。
