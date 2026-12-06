---
type: Plan Step
status: implementing-done
---

# Step 3: アンケート抽選システム（se4ki6・2026-11-21）

## やること

- 問題文が残っていないので、`temp/アンケートフォーム設計.png` の構成図から問題を推し量り、お題 `design/practice/system/survey-lottery.md` を書く（補完）。
- 同じ画像から se4ki6 の回答 `design/answers/system/survey-lottery/2026-11-21-{名前}.md` を作る。
- 挿絵を0〜2枚生成する。

## 読むべきファイル・実行推奨Grep

**素材（優先度: 高）**

- 見る: `temp/アンケートフォーム設計.png` — 構成（ブラウザ→API Gateway→Lambda(回答登録)→RDS(回答テーブル: ID・回答欄…・ステータスフラグ)、CloudFront→S3 の静的フォーム、EventBridge で1時間に1回 Lambda(抽選・メール送信バッチ)→未抽選を SELECT→抽選→UPDATE→SES で当選通知メール）、「改善案: 抽選とメール送信を1つの Lambda に集約（レビュー反映）」、レビュー指摘（Lambda をまとめる・メールアドレスのバリデーションが無い・同一メールアドレスへの重複送信を許すか）
- 確認: `temp/PROBLEMS.md` — 題名は「アンケートフォーム設計」

**書式（優先度: 高）**

- 読む: `design/practice/AGENTS.md`、`design/answers/AGENTS.md`、`design/.claude/skills/diagram/SKILL.md`

## 触るファイル

### 新規

- `design/practice/system/survey-lottery.md` — お題（`authors: [seiwan]`）
- `design/answers/system/survey-lottery/2026-11-21-{名前}.md` — se4ki6 の回答（`authors: [se4ki6]`）
- `design/answers/system/survey-lottery/img/*` — 挿絵（作るなら）

### 変更

- `design/practice/README.md`・`design/answers/README.md` — 一覧に1行

## 決定事項・注意点／落とし穴

| 決定 | 理由 |
| --- | --- |
| お題名は「アンケート回答者への抽選と当選通知」程度にし、slug は `survey-lottery` | 回答の中心は「回答の受付」と「定期的な抽選・メール送信」。題名の「フォーム設計」だけだと画面設計と読める |
| 問題文の数値（回答数・抽選の頻度・当選数）は回答から読み取れない。お題には規模を仮に置き、`> 補足（AI）: 元の問題文が残っていないため、回答から推し量った` と明記する | 補完は許されているが、元の問題と違う可能性を読み手に伝える |
| 回答は「改善案（レビュー反映）」の最終形だけを残す。分けていた案は書かない | answers/AGENTS.md: 最終状態だけを残す |
| 「1時間に1回 cron」「未抽選を SELECT → 抽選 → UPDATE」の流れは Mermaid の `flowchart` と、必要なら `sequenceDiagram` に描き直す | 図の中の番号付きの手順（①②④）は順序が大事なのでシーケンスが合う |
| レビュー指摘のうち反映済みの「Lambda をまとめる」は回答に、未反映の2つ（メールアドレスの検証・同一アドレスへの重複）は振り返りの「残った問い」に入れる | answers/AGENTS.md: 応えた指摘は振り返りに書かない |

- 図の手順番号が ①②④ で③が無い。読み落としでないか元画像で確かめ、無ければ番号は振り直す（意味は変えない）。
- 補足（AI）として足してよいもの: バッチが途中で落ちたときの二重送信の扱いなどは、本人が書いていない設計なので回答には足さず、振り返りの問いにとどめる。
- 挿絵の候補: 回答用紙が抽選箱に入り、当選の封筒が届く絵（1枚）。理解の助けにならないと判断したら作らない。

## ルール更新ポイント

- なし。

## 進め方

- **実行主体**: メインエージェント。画像は1枚・中程度の大きさなので、`imagegen inspect` の後に縮小版を自分で読んでよい。
- **TODO化**: お題＋回答＋画像＋一覧を design で1コミット、ルートで参照更新を1コミット。

## 実行中に判明した変更

- 2026-12-06: 回答のファイル名は `2026-11-21-hourly-batch.md`、お題名は「アンケート回答者への抽選と当選通知」。規模（回答 10万件/月・ピーク 1,000件/分・当選率 1%）は仮に置き、お題冒頭の `補足（AI）` で明記した。
- 2026-12-06: 元図の手順番号に③は無かった。番号の無い「SES へ送信依頼」を③と読み、シーケンス図で ①SELECT ②抽選 ③SES ④UPDATE とした（回答に `補足（AI）` で理由を残した）。
- 2026-12-06: 挿絵1枚（`img/lottery-drum.webp`、$0.0082）。`--compression` を付け忘れて 610KB になったため、`cwebp -q 80` で 44KB に再エンコードし、サイドカーの `bytes` を合わせた。Step 4・5 では `generate` に `--compression 80` を付ける。design コミット `da0a5bc`。
