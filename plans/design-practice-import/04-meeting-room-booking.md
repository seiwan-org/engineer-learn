---
type: Plan Step
status: implementing-done
---

# Step 4: 会議室予約（seiwan・2026-11-28）

## やること

- `temp/会議室予約.md` の「要件」から、お題 `design/practice/system/meeting-room-booking.md` を書く。
- 「設計」部分から seiwan の回答 `design/answers/system/meeting-room-booking/2026-11-28-{名前}.md` を作る。
- 末尾の「設計講評」（65/100点・優先して直す2点・次に検証すること）を回答の「振り返り」に要約する。
- 挿絵を0〜2枚生成する。

## 読むべきファイル・実行推奨Grep

**素材（優先度: 高）**

- 読む: `temp/会議室予約.md` — 要件（社員1000人・20室・1日約300件・同時100・閲覧/空室検索/作成更新/削除/マイページ・分単位・重複予約は絶対に避ける・考慮不要の範囲）、設計（会議室・予約テーブル、Web→Lambda→PostgreSQL、ユースケースごとの検索方法、ROOM_INDEX/USER_INDEX、データサイズの見積もり、キャッシュしない判断、ポーリングの検討）、設計講評
- 確認: 「設計図」の見出しの下が空。元から図が無いので、回答の Mermaid は本文から描く（ER 図と構成図）

**書式（優先度: 高）**

- 読む: `design/practice/AGENTS.md`、`design/answers/AGENTS.md`、`design/.claude/skills/diagram/SKILL.md`

## 触るファイル

### 新規

- `design/practice/system/meeting-room-booking.md` — お題
- `design/answers/system/meeting-room-booking/2026-11-28-{名前}.md` — seiwan の回答（`authors: [seiwan]`）
- `design/answers/system/meeting-room-booking/img/*` — 挿絵（作るなら）

### 変更

- `design/practice/README.md`・`design/answers/README.md` — 一覧に1行

## 決定事項・注意点／落とし穴

| 決定 | 理由 |
| --- | --- |
| お題には「構成（Web→Lambda→PostgreSQL）」を書かない | 回答側の選択。お題は状況・要件・規模・スコープ外だけ |
| 回答の期間検索（start か end が期間内の OR）は、講評で誤りと指摘されていても本人の書いた形のまま残す。正しい条件は回答に書き足さない | 本人の回答の記録。直し方は振り返りの「残った問い」に問いの形で置く（「9:00〜12:00 の予約がある部屋を 10:00〜11:00 で検索すると?」） |
| 講評の点数（総合と4項目の内訳）は振り返りの冒頭に1〜2行で残す。「優先して直す2点」は問いの形に直し、PostgreSQL 公式の排他制約の例への出典リンクを「関連」として添える | answers/AGENTS.md: 振り返りは問いの形。講評の具体策（`EXCLUDE USING gist` など）をそのまま書くと模範解答になる。リンクは後から自分で確かめるための手がかり |
| 「次に検証すること」は振り返りの「次に試すなら」に入れる | 書式の対応どおり |

- 元の講評本文は「PostgreSQL公式ドキュメントの会議室予約例」とあるが URL が無い。`web-lookup`（`ctx` か `tav`）で該当ページ（範囲型と排他制約の例）の URL を確かめて添える。
- 誤字（「上がかない」→上書きしない、「できないくていい」）は意味を変えずに直してよい。
- データサイズの計算（10年で約100万件・100MB・6000ページ・B+Tree 3〜4段）は前提ごと表に整える。
- 挿絵の候補: 時間軸の上に会議室ごとの予約の帯が並び、重なる帯が弾かれている絵（1枚）。期間の重なりという回答の要点を一目で思い出せる。

## ルール更新ポイント

- なし。

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: お題＋回答＋画像＋一覧を design で1コミット、ルートで参照更新を1コミット。

## 実行中に判明した変更

- 2026-12-06: 回答のファイル名は `2026-11-28-lambda-postgres.md`。講評の「PostgreSQL公式ドキュメントの会議室予約例」は `https://www.postgresql.org/docs/current/rangetypes.html#RANGETYPES-CONSTRAINT`（8.17.10 Constraints on Ranges の `room_reservation` の例）と確かめ、振り返りの「関連」に添えた。
- 2026-12-06: ER 図の列の型は Mermaid の書式上必要なので置き、元のメモに無いことを `補足（AI）` に書いた。
- 2026-12-06: 挿絵1枚（`img/overlapping-bookings.webp`、13KB、$0.0083）。design コミット `bbe888f`。
