# Step3 実装メモ（design の再編）

## design のコミット（未 push）

| コミット | 内容 |
| --- | --- |
| 574333a | `git mv` のみ（reading 17・practice 22・answers 5。正本の `former` → `{分野}/{単元}/{slug}`。answers は同じ slug のお題の位置へ） |
| 2c0e64f | 相対リンクの書き換え（82 か所）。表示名が旧パスそのもの（`practice/system/live-ticket-sales.md`）の1か所は新パスにした |
| 422d716 | `curriculum.yaml`（生成コピー）・`tools/build_index.py`・`tools/lint_repo.py`・`justfile`（`just index`）・生成した README 一覧・`practice/inbox/README.md`・`reading/inbox/README.md` |
| e8ff1a8 | `AGENTS.md`・`README.md`・`reading|practice|answers/AGENTS.md`・スキル（design-practice・marp-deck・diagram） |

## 実装中の判断

- 移動の対応表は正本の `former` から作り、answers は `answers/{scale}/{slug}` が存在するお題だけ足した（44 件。既存の題材・お題・回答フォルダに対応表から漏れたものが無いことを確認してから移した）。
- `git mv reading/system/url-shortener ...` はディレクトリの rename なので、Git 外の `deliverables/` も一緒に動いた（プランの「落とし穴」は起きなかった）。旧 `system/`・`code/` は空になり rmdir した。
- リンク書き換えは Step2 と同じ方式（旧位置で解決 → 対応表で写す → 新位置からの相対）。対象は追跡中の `*.md`（`*.html` は無し）。フェンス内は除外。`.claude/skills/web-lookup/README.md` の外部パスと、本文中の `[...](r7g.xlarge)` 形の 2 件は元からの誤検出で対象外。
- 一覧（build_index）:
  - reading・practice は分野（見出し）→ 単元（見出し）→ 表。教材の無い単元・分野は出さない。列は reading が「題材・一言・規模・派生（`variants`）」、practice が「お題・一言・規模・掘る部品（`focus`）」。practice は「## お題」の下なので見出しを1段下げた。
  - answers は1つの表（お題の正本順 → ファイル名順）。「回答」列の表示名は frontmatter `summary` → 一覧の既存表示名 → ファイル名の `{名前}`。既存 5 件の表示名は、移動前の README の行を一度マーカー間に戻してから生成して引き継いだ。
  - design には分野・単元の README を作らなかった（プランの対象は3つの README だけ）。
- lint:
  - `{top}/{分野}/{単元}/{slug}` を生成コピーと突き合わせる。正本に無いフォルダ・ファイルはエラー（`inbox/` へ案内）、`materials` にあるのに教材が無いのもエラー。
  - `practice/inbox/{slug}.md`・`reading/inbox/{slug}/` は警告＋形式検査。inbox の slug が登録済みと重なるとエラー（ただし reading/inbox の slug が practice だけのトピックと同じなのは昇格待ちとして許す）。
  - answers は `{分野}/{単元}/{slug}` が正本の practice トピックと一致すること。お題の frontmatter `focus` が正本と違うと警告。`SCALES` と規模ごとの slug 一意の検査は削除（正本の `check` が design 全体の slug 一意を見る）。
- `reading/inbox/` はプランに無かったが、design-practice スキルの「昇格」を design 単体でも行えるよう足した。
- ルート: 正本から `former` 54 行とその説明コメントを削除。`justfile` の `lint` に `check --paths`・`sync --check` を足した。`README.md` の design の行を `reading/{分野}/{単元}/` に。

## 検証

- design: `just lint` → `lint_repo: 0 error(s), 0 warning(s)`。`uv run tools/build_index.py --check` 差分なし（`just index` 再実行も差分なし）。
- design の lint の異常系をスクラッチ領域のコピーで確認: 未登録フォルダ（reading・practice）、教材の欠け、inbox の警告と登録済み slug との衝突、お題の無い回答、`focus` の食い違い（警告）、一覧のずれ、リンク切れ。
- ルート: `just sync` で concepts・design とも差分なし。`just lint` → lint_plans 0 error、`check --paths` ok（54 トピック）、`sync --check` ok。
- 旧パス: `rg "(reading|practice|answers)/(system|code)\b|\{scale\}|<規模>"` で design・ルートに残りなし（`check_mermaid.py` の変数 `{scale}` は無関係）。concepts の本文 8 ファイルに、design の旧パスを文字列で書いた箇所が 15 か所残る（リンクではないので lint は通る。Step3 では concepts を変えない指示のため未修正）。
