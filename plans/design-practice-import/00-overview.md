---
type: Plan
status: implementing-in-progress
---

## 実装ステータス

- [x] [Step 1: 画像の置き場所を決め、imagegen-cli スキルを design に入れる](01-image-rules-and-skill.md)
- [x] [Step 2: ライブチケット販売サービス（seiwan・11/21）](02-live-ticket-sales.md)
- [x] [Step 3: アンケート抽選システム（se4ki6・11/21）](03-survey-lottery.md)
- [x] [Step 4: 会議室予約（seiwan・11/28）](04-meeting-room-booking.md)
- [x] [Step 5: ユーザー管理アプリ（se4ki6・11/28）](05-user-role-admin.md)
- [ ] [Step 6: 仕上げ（一覧・検査・temp の片付け）](06-finish.md)

# 最近解いた設計問題を design に取り込む

## 要件

ルートの `temp/` に、2人（seiwan・se4ki6）が 2026-11-21 と 2026-11-28 に解いた設計問題4題の問題文・回答・講評が、Markdown と画像の混在した形で置いてある（目録は `temp/PROBLEMS.md`）。これを design リポジトリの規約に合う形に整えて移す。

| 日付 | 解いた人 | 題 | temp にあるもの |
| --- | --- | --- | --- |
| 2026-11-21 | se4ki6 | アンケート（抽選）フォーム | `アンケートフォーム設計.png`（構成図＋レビュー指摘）。問題文なし |
| 2026-11-21 | seiwan | ライブチケット販売サービス | `ライブチケット販売サービス.md`（問題＋見積もり＋設計）、`.png`（回答のまとめ図）、`-模範解答.png`（模範解答） |
| 2026-11-28 | se4ki6 | ユーザー管理アプリ | `ユーザー管理アプリ-問題.md`（問題・箇条書き）、`.png`（構成図＋赤字の講評） |
| 2026-11-28 | seiwan | 会議室予約 | `会議室予約.md`（問題＋設計＋AI 講評 65点） |

依頼の条件:

- 形式の不統一は意図したものではない。design の規約（`practice/`・`answers/`・`reading/`）に揃える。
- 書かれていない所は補完してよい。
- 既存の画像はそのまま使わない。`concepts/.claude/skills/imagegen-cli` を design にコピーし、復習・ぱっと見の理解に役立つ画像を新たに生成する。1問につき最大2枚程度。無くてもよい。

## 実装ステップ

1. [画像の置き場所を決め、imagegen-cli スキルを design に入れる](01-image-rules-and-skill.md) — 規約と lint に `img/` を足し、スキルをコピーする
2. [ライブチケット販売サービス](02-live-ticket-sales.md) — お題・seiwan の回答・模範解答（reading）・画像
3. [アンケート抽選システム](03-survey-lottery.md) — お題（構成図から復元）・se4ki6 の回答・画像
4. [会議室予約](04-meeting-room-booking.md) — お題・seiwan の回答（講評は振り返りへ）・画像
5. [ユーザー管理アプリ](05-user-role-admin.md) — お題・se4ki6 の回答・画像
6. [仕上げ](06-finish.md) — 一覧・`just lint`・`just mermaid`・temp の元ファイルの扱い

Step 1 が Step 2〜5 の前提（画像の置き場所と lint）。Step 2〜5 は互いに独立。Step 6 は最後。

## 主要な決定事項

| 決定 | 理由 |
| --- | --- |
| 4題とも規模は `system` | どれも Web・Lambda・DB・キャッシュなど複数の部品にまたがる設計で、判断の影響がアプリの外に及ぶ（design/AGENTS.md「規模」）。会議室予約は DB 設計が中心だが、構成（Web→Lambda→PostgreSQL）とキャッシュの判断を含む |
| slug は `live-ticket-sales`・`survey-lottery`・`meeting-room-booking`・`user-role-admin` | 英小文字ケバブケース。既存のお題・候補（`fair-lottery` など）と重ならない |
| 問題文は `practice/system/{slug}.md` に書き直し、回答は `answers/system/{slug}/{日付}-{名前}.md` に置く | design の「お題」と「共有した回答」の置き場所。お題を残すと、もう一方の人や後の自分が解き直せる |
| 回答ファイルの日付・`created` は解いた日（2026-11-21 / 2026-11-28） | answers/AGENTS.md の日付は「共有した日」。2人で見せ合った日が解いた日なので、それを使う。取り込み作業の日にすると、いつ解いたかが失われる |
| `authors` は回答を書いた人（seiwan / se4ki6）。お題は書き直した人（取り込み時の `git config user.name` = seiwan） | 共通ベースライン 3。人ごとのフォルダは作らない |
| ライブチケットの模範解答は `answers/` ではなく `reading/system/live-ticket-sales/` に置く。作者・出典は記録しない | `answers/` は「1人の回答の記録」で、模範解答はそれに当たらない。`reading/` は完成した設計を読む場所で、お題と同じ規模・slug にすれば対応が分かる。模範解答は AI が作ったもので、人の作者がいない（ユーザーの指示）。lint が求める `authors` は取り込んだ人（seiwan）にする |
| 補完は「お題の要件・規模の穴」と「回答の読み取れない・書きかけの所」に限る。回答に AI が設計を足すときは、本人の回答と見分けられるよう `> 補足（AI）:` の引用で書く | 依頼で補完が許されている。一方で answers/AGENTS.md は「学習者が書いていない設計を足さない」。補った所を区別すれば、本人の回答の記録であることを保てる（Step 1 で規約に例外として書く） |
| 回答の構成図は元画像を見て Mermaid に描き直す。元画像は持ち込まない | 共通ベースライン 6（図は Mermaid）と依頼（画像はそのまま使わない）。Mermaid なら差分が読め、後から直せる |
| 講評・レビュー指摘（画像の赤字・レビュー指摘欄・会議室予約の AI 講評）は回答の「振り返り」に要約する | answers/AGENTS.md の書式。日付ごとのやり取りは持ち込まず、問いの形にする |
| 新しく作る画像は「構造」ではなく「印象」を伝える挿絵にし、文字は描かせない。構造は Mermaid が担う | diagram スキル（画像は概念のイメージ向け）と imagegen-cli スキル（画像に文字を描かせない）。1問最大2枚、役に立たない問題は0枚 |
| `img/` に置けるのは画像・同名のサイドカー `.json`・`batch` の仕様 `.yaml` だけ。縮小版 `*.preview.*` は `.gitignore` で除外。参照されない画像は lint が警告する（Step 1 で決定）。lint は縮小版がディスクにあるだけでエラーにするので、見た目を確かめたら消す（Step 2 で判明）。生成は `--compression 80` を付けて容量を抑える（Step 3 で判明） | サイドカーは `batch` の作り直し判定とプロンプト・費用の記録に使う（Step 6 の費用集計も使う）。縮小版は確認用 |
| 画像の置き場所は回答・読み物側の `img/`（`answers/{scale}/{slug}/img/`・`reading/{scale}/{slug}/img/`）。`practice/` には置かない | 挿絵は答えの方向を示しがちで、お題に置くとネタバレになる。お題は1ファイルの形を崩さない |

## 変更/新規ファイル一覧

すべて design サブモジュールの中（パスは `design/` から）。concepts は読むだけで変えない。

### 新規

- `.claude/skills/imagegen-cli/`（SKILL.md・README.md・prompting.md・reading-images.md）— concepts からコピー（Step 1）
- `practice/system/{live-ticket-sales,survey-lottery,meeting-room-booking,user-role-admin}.md` — お題（Step 2〜5）
- `answers/system/live-ticket-sales/2026-11-21-*.md`、`answers/system/survey-lottery/2026-11-21-*.md`、`answers/system/meeting-room-booking/2026-11-28-*.md`、`answers/system/user-role-admin/2026-11-28-*.md` — 回答（Step 2〜5）
- `answers/system/{slug}/img/*` — 生成した画像（Step 2〜5。作らない問題もある）
- `reading/system/live-ticket-sales/README.md`・`01-design.md`（必要なら `img/`）— 模範解答（Step 2）

### 変更

- `AGENTS.md` — 「作業ごとに読むもの」に imagegen-cli、当てはめ表に画像の置き場所（Step 1）
- `answers/AGENTS.md`・`reading/AGENTS.md` — `img/` と補足（AI）の書き方（Step 1）
- `tools/lint_repo.py` — `img/` を許す（Step 1）
- `practice/README.md`・`answers/README.md`・`reading/README.md` — 一覧に1行ずつ（Step 2〜5）

ルート側: `design` のサブモジュール参照（各ステップのコミット後）。`temp/` の元ファイルは Step 6 でユーザーに確かめてから消す。

## ルール更新ポイント

- design `AGENTS.md`・`answers/AGENTS.md`・`reading/AGENTS.md`・`tools/lint_repo.py` を Step 1 で同じコミットで直す（共通ベースライン 7: 規約とスクリプトを揃える）。中身は Step 1 に書く。
- 共通ベースライン節（4リポジトリ共通）は変えない。画像の置き場所は design 固有なので「このリポジトリでの当てはめ」と各フォルダの AGENTS.md に書く。

## 進め方

- **実行主体**: メインエージェント。Step 2〜5 は内容では独立しているが、どれも design に書き込み、一覧（`practice/README.md`・`answers/README.md`）も共有するので、並行させず1題ずつ順に進める（plans/AGENTS.md「同じサブモジュールに同時に書き込まない」）。元画像の読み起こしと画像の細部の確認は、imagegen-cli スキルの規則どおり新規のサブエージェントに任せる。
- **TODO化**: 1ステップ = 1 TODO = design で1コミット＋ルートで参照更新の1コミット。
- **着手前に確かめること（2026-12-06 に解決済み）**: (1) `imagegen` はユーザーの了承を得て `skill-tools install-tools imagegen` で入れた（`/Users/seiwan/.local/bin/imagegen`、OpenAI・Gemini のキーとも設定済み、既定は openai・quality medium）。(2) ライブチケットの模範解答は AI が作ったもので、作者・出典は記録しない（Step 2）。
