# 完了記録

## 完了範囲

Step 1〜6 すべて。4題（ライブチケット販売サービス・アンケート抽選システム・会議室予約・ユーザー管理アプリ）のお題・回答と、ライブチケットの模範解答（reading）を design に取り込んだ。design のコミットは `887c9e3`（Step 1）〜 `c9efc94`（Step 5）と `7ffd0d7`（Step 6 の挿絵の作り直し）。すべて push 済み。

## 検証結果（2026-12-06）

- `just lint`: 0 error(s), 0 warning(s)
- `just mermaid answers/system practice/system reading/system/live-ticket-sales`: 19 図、文法エラー 0、警告 2。警告は今回の対象外の既存お題（`azure-signalr-order-status-channel.md`・`azure-signalr-store-inventory-push.md` の横長）で、触っていない
- `rg -n "answers/" design/practice`: AGENTS.md の規則の文以外に該当なし（お題から回答へのリンクなし）
- 一覧: `practice/README.md`・`answers/README.md` に4題、`reading/README.md` に1題が `system` の節にある
- 挿絵: 4題×1枚。新規のサブエージェントで4枚を見比べ、`sale-rush` だけ作り直した（下の差分）。画像の費用合計は $0.0412（初回4枚 $0.0330＋作り直し $0.0083）
- `temp/` の元ファイル8つは、ユーザーの了承を得て削除した。`temp/memo.md`・`temp/web-lookup/` は残した

## 計画との差分

- Step 6: 画像の見比べで、`sale-rush.webp` に崩れ（宙に浮いた手・消えかけの鍵）があり、砂時計・盾・鍵が「仮押さえ・排他制御」という答えを示していたので作り直した。プロンプトは「残った数席へ群衆が殺到する」場面だけに絞り、alt テキストも合わせて直した
- `overlapping-bookings`（人物がおらず図表っぽい）と `second-tab-blocked`（砂時計がセッション期限を連想させる）は「任意」の指摘だったので、作り直していない
- それ以外の差分は各ステップの「実行中に判明した変更」節のとおり
