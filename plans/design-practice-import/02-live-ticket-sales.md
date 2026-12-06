---
type: Plan Step
status: implementing-done
---

# Step 2: ライブチケット販売サービス（seiwan・2026-11-21）

## やること

- `temp/ライブチケット販売サービス.md` の「問題」部分から、お題 `design/practice/system/live-ticket-sales.md` を書く。
- 同じファイルの見積もり・設計と `ライブチケット販売サービス.png`（回答のまとめ図）から、seiwan の回答 `design/answers/system/live-ticket-sales/2026-11-21-lambda-dynamodb.md`（名前は仮）を作る。
- `ライブチケット販売サービス-模範解答.png` を読み起こし、`design/reading/system/live-ticket-sales/`（`README.md`・`01-design.md`）に模範解答として置く。
- 挿絵を0〜2枚生成する。

## 読むべきファイル・実行推奨Grep

**素材（優先度: 高）**

- 読む: `temp/ライブチケット販売サービス.md` — 問題（1万席・10万人/分・仮予約10分・二重予約禁止・座席指定・ベストエフォートの先着順・フロー）と回答（RPS・Lambda 同時実行・DynamoDB の RCU/WCU・パーティション・ElastiCache TTL 0.1秒・座席範囲ごとのキャッシュ・データの持ち方）
- 見る: `temp/ライブチケット販売サービス.png` — 回答のまとめ（構成・座席の状態遷移 未予約→仮予約→予約済、10分で解放）
- 見る: `temp/ライブチケット販売サービス-模範解答.png`（837KB の縦長） — 構成図（CloudFront/WAF/仮想待合室/Cognito/API Gateway/Lambda/DynamoDB/Streams/Outbox/SNS/SQS/SES）、データモデル、二重予約の防止（条件付き UpdateItem・TransactWriteItems）、状態遷移、非同期処理・障害復旧、容量試算、面接官の深掘り Q&A。文字が小さいので、imagegen-cli の読み方の規則どおり `imagegen inspect` で寸法を見たうえで、新規のサブエージェントに部分ごとの読み起こしを任せる（元画像を自分で何度も読まない）

**書式（優先度: 高）**

- 読む: `design/practice/AGENTS.md`、`design/answers/AGENTS.md`、`design/reading/AGENTS.md`
- 読む（見本）: `design/practice/system/ec-cart.md`（お題の粒度）、`design/reading/system/url-shortener/README.md`・`01-design.md`（読み物の粒度と「問い」節）
- 読む: `design/.claude/skills/diagram/SKILL.md` — Mermaid の描き方

## 触るファイル

### 新規

- `design/practice/system/live-ticket-sales.md` — お題
- `design/answers/system/live-ticket-sales/2026-11-21-{名前}.md` — seiwan の回答（`authors: [seiwan]`）
- `design/answers/system/live-ticket-sales/img/*` — 挿絵（作るなら）
- `design/reading/system/live-ticket-sales/README.md`・`01-design.md` — 模範解答

### 変更

- `design/practice/README.md`・`design/answers/README.md`・`design/reading/README.md` — `### system` 節に1行ずつ（answers は節が無いので作る）

## 決定事項・注意点／落とし穴

| 決定 | 理由 |
| --- | --- |
| お題は「状況・要件・規模・スコープ外」だけにし、「Lambda で処理」「DynamoDB」は書かない | 元の md ではこれらは回答側の選択。お題に書くと答えの方向が見える（practice/AGENTS.md） |
| 回答の見積もり（RPS・RCU/WCU・パーティション数）は前提ごと残し、表に整える | 判断の根拠そのもの。数値には前提を添える（共通ベースライン 6） |
| 回答の構成図・状態遷移は Mermaid（`flowchart` と `stateDiagram-v2`）に描き直す | 元の png はそのまま使わない（依頼） |
| 模範解答は `reading/` の書式に合わせ、「面接官の深掘り」の Q&A は本文末尾の `## 問い`（答えは書かない）と、答えを持つものは `QA.md` に分ける | reading/AGENTS.md: 本文に答えを書かない・質問と回答は QA.md |

- 元の回答には書きかけ・計算の揺れがある（READ の見積もりで「10,000 RPS」と「2,000,000 RCU」をどう出したか、座席100件×100 の意味など）。意味が取れる範囲で整え、取れない所は `> 補足（AI）:` で前提を補うか、振り返りの「残った問い」に回す。数値を黙って直さない。
- 模範解答は AI が作ったもので、作者・出典は記録しない（ユーザーの指示）。`reading/.../README.md` の `authors` は lint が求めるので取り込んだ人（seiwan）にし、本文は「模範解答」とだけ書く。AWS の上限値（パーティションあたり 3,000 RCU / 1,000 WCU、Lambda のスケール速度）は回答・模範解答の両方に出てくるので、公式ドキュメントの URL を `web-lookup`（`aws`）で確かめて添える。
- 回答には講評が無い。「振り返り」は、模範解答との差（仮想待合室・決済 Webhook・期限切れの解放方法・Outbox など）を問いの形で書く。模範解答の内容をそのまま書き写さない。
- 挿絵の候補: 販売開始の瞬間に人が座席表へ殺到し、仮押さえの席に砂時計が付いている絵（1枚）。2枚目は作らなくてよい。

## ルール更新ポイント

- なし（Step 1 で済ませた規約に従う）。書式の迷いが出たら Step 1 の規約側へ戻して直す。

## 進め方

- **実行主体**: メインエージェント。模範解答画像の読み起こしだけ新規のサブエージェント（`general-purpose`）に任せ、テキストで受け取る。
- **TODO化**: お題＋回答＋模範解答＋画像＋一覧を design で1コミット、ルートで参照更新を1コミット。

## 実行中に判明した変更

- 2026-12-06: 回答のファイル名は仮の `2026-11-21-lambda-dynamodb.md` のまま確定。模範解答は `reading/` に `README.md`・`01-design.md`・`QA.md`（面接官の深掘り8問）で置いた。挿絵は1枚（`answers/.../img/sale-rush.webp`、$0.0082）。
- 2026-12-06: `imagegen` の縮小版 `*.preview.jpg` は `.gitignore` 済みでも `just lint` がエラーにする。確認後に消す（overview の決定事項に追記。Step 3〜5 も同じ）。
- 2026-12-06: 模範解答の図は Webhook の矢印が「API Gateway → 外部決済」向きだったが、本文（署名検証済み Webhook）に合わせて「外部決済 → Webhook 専用 API Gateway」に直した。図の API Gateway から DynamoDB へ伸びる意図不明の線は描かなかった。容量試算の計算式（400 読み・12,000 WCU）は図に無く、AWS ドキュメントで確かめて補った。design コミット `f92cdcb`。
