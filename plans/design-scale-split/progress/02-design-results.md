# Step 2 実行記録

- design `f6feddb`（7ファイル）＋ `3e08963`（AGENTS.md の1行修正）。両方 push 済み。`just lint` エラー0・警告0。
- `AGENTS.md`: 役割を「設計判断を読んで練習する」に。「### 規模（system / code）」小節に定義表・迷ったときの基準・技術採用の振り分け・別リポジトリに分ける目安。共通ベースラインと当てはめ表は変更なし。
- `README.md`: 題名「設計の学習」、冒頭に system / code、末尾「メモ」節を削除。
- `practice/AGENTS.md`: 「code のお題」節。`reading/AGENTS.md`: code の読み物の書式は最初の題材で決める、と1行。
- スキル: design-practice（`{scale}` 入りのパス、`practice/*/{slug}.md` で探す、共有・昇格は同じ規模、description、code 向け追加課題の別表に「実行場所」「要件変更」も追加）、marp-deck（`reading/<規模>/<題材>/deliverables/`）、diagram（例を `reading/system/some-topic/01-design.md`）。
- 対象ファイルの作成者は全て seiwan。古いパスの Grep は残り0件。
- 計画との差分: code 向け追加課題を別表にした。初版の「どのフォルダも規模で分ける」が workspace/ も含むように読めたため `3e08963` で直した。
