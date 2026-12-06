# Step 1 実行記録

- design `3939881`: 101ファイル（移動＋リンク＋一覧＋`tools/lint_repo.py`＋各 AGENTS.md のパス規約）。`just lint` エラー0・警告0。
- 移動: `practice/code/` に React 2題、`practice/system/` に15題、`reading/system/` に16題材。
- リンク修正: `../../../practice/system/…` 6本、`QA.md` の `../../AGENTS.md` 3本。読み物どうしのリンクは変更不要を確認。
- lint の検出確認（一時コピーで）: 規模をまたぐ slug 重複（practice・reading）、読み物とお題の規模違い、直下の余分なファイル・フォルダ、`practice/system/CLAUDE.md`、お題の無い `answers/code/{slug}` がすべてエラーになる。
- 計画との差分:
  - `practice/{scale}/` の AGENTS.md・CLAUDE.md はお題の検査で飛ばす（`check_rule_files` と重複するエラー3件を1件にする。検出範囲は同じ）。
  - `answers/README.md` は規模の節を作らず、作るタイミングを1段落で説明。
  - 当てはめ表の行2（共有物）に「中を `{scale}/` で分ける」を追記。`reading/AGENTS.md` の木の下に、規模フォルダの作成時期・slug の一意性・昇格時の規模を1行。
- Step2 へ残したもの（古いパス）: `design-practice/SKILL.md`（4・18・24・33・39・58・70 行目付近）、`marp-deck/SKILL.md` 15行目、`diagram/SKILL.md` 36行目（任意）。
