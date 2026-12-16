# Step2 実装メモ（concepts の再編）

## concepts のコミット（未 push）

| コミット | 内容 |
| --- | --- |
| ee722cf | `git mv` のみ（16 トピック。正本の `former` → `knowledge/{分野}/{単元}/{トピック}`） |
| d024886 | 相対リンクの書き換え（115 か所）と、旧 slug を書いたリンク表示名の置き換え（`postgres-mvcc` → `postgres/mvcc` など）。生成コピー `knowledge/curriculum.yaml` もこのコミットに入った（`git add -A knowledge` に含まれたため。本来は次のコミットの予定） |
| 8a7330d | `build_index.py`・`lint_repo.py`・`justfile`、生成した README 一覧、`knowledge/inbox/README.md`、`topics.yaml` 3つの削除 |
| 93ca95f | `AGENTS.md`・`knowledge/AGENTS.md`・`README.md`・`scratch/AGENTS.md`・`plans/AGENTS.md`・スキル（knowledge-topic・diagram・scratch-note） |

## 実装中の判断

- リンク書き換えは「ファイルの旧位置で相対リンクを解決 → 正本の `former` 対応表で新パスへ写す → 新位置からの相対パスにする」スクリプトで行った。Markdown の `](...)` と HTML の `href`/`src` が対象。`index.html`（graceful-shutdown・paging）は `./README.md` などトピック内の参照だけで、変更不要だった。
- 使い捨てスクリプトはプランの `temp/fix_links.py` ではなくセッションのスクラッチ領域に置いた（ルート AGENTS.md で `temp/` は編集しない場所のため）。
- 分野 README の一覧は、生成し直す前提で書き換え対象から外した（d024886 では旧リンクのまま、8a7330d で生成）。
- リンク表示名が旧 slug そのもの（例: `[postgres-mvcc の 02]`）のものは新しい `{単元}/{トピック}` に置き換えた。`[../redis-internals/01-overview.md]` のようにパスを表示名にしたもの（valkey）はリンク先と同じ文字列にした。本文のその他の文章は変えていない。
- `knowledge/README.md` の分野一覧も生成にした（分野の表示名は正本の `title`。旧版の「サーバーサイドの設計と運用」などの説明は、分野 README の冒頭の手書き文に残っている）。
- 単元 README はファイルごと生成（無ければテンプレートで作る）。表は「順・トピック・内容・前提（`requires`）」。分野 README は単元ごとに `### [単元名](単元/README.md)` と表。
- lint: 分野・単元・トピックのフォルダを生成コピーと突き合わせ、正本に無いフォルダはエラー（inbox/ へ置くよう案内）、`knowledge/inbox/{トピック}/` は警告＋トピックの形式検査。`knowledge/` 直下のファイルは README.md・AGENTS.md・CLAUDE.md・curriculum.yaml に限定。分野・単元の名前の形（ケバブケース）は正本の `check` が見るので lint からは外した。
- ルートの `just sync` は design の生成コピー（`design/curriculum.yaml`）も書き出す。Step3 の範囲なので、Step2 では書き出されたファイルを消して design を未変更に保った。
- `knowledge/db/fundamentals/paging` の `authors` は `[Se4ki6]` のみ（依頼者 seiwan はいない）。今回はフォルダの移動と他トピックからのリンク修正だけで、paging の中身は変えていない（`index.html` も変更なし）。

## 検証

- concepts: `just lint` → `lint_repo: 0 error(s), 0 warning(s)`、`plans/lint_plans.py` 0 error。`uv run tools/build_index.py --check` 差分なし。
- inbox と未登録フォルダの検査を一時フォルダで確認（inbox は warn、`knowledge/db/postgres/bar` は error）。確認後に削除。
- ルート: `just lint`（lint_plans 0 error、`curriculum.py check` ok 54 トピック）、`just sync` で concepts の生成コピーに差分なし。`curriculum.py check --paths` で concepts の教材パスのエラー 0（design 分は Step3 前なので出る）。
- 旧パス検索: `rg "knowledge/(db|infra|backend)/<旧 slug>"`・`rg "postgres-mvcc|topics.yaml|{分野}/{トピック}"` で、正本の `former`・プラン以外に残りなし。design・leet・zenn から concepts のトピックへのリンクは元から無かった。
