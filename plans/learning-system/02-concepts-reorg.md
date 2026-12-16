---
type: Plan Step
status: implementing-done
---

# Step 2: concepts の knowledge を3段に再編

## やること

- 最初に `just sync`（ルート）で `knowledge/curriculum.yaml` を書き出す。
- `knowledge/{分野}/{トピック}/` を、Step1 で確定した `knowledge/{分野}/{単元}/{トピック}/` へ `git mv` で移す（トピック名が変わるものは同時に改名。例: `postgres-mvcc` → `postgres/mvcc`）。
- トピック間・外部からの相対リンクを書き換える（`../` で始まるリンクが約 95 か所）。
- 一覧生成と lint を生成コピー `knowledge/curriculum.yaml` を読む形に直し、分野ごとの `topics.yaml` を消す。
- 正本に未登録の新トピックの仮置き場 `knowledge/inbox/{slug}/` を作る（lint は警告。ルートで正本に登録したら移す）。
- ルール・スキル・README を3段に合わせる。

## 読むべきファイル・実行推奨Grep

**直すスクリプトを理解するため（優先度: 高）**

- 読む: `concepts/tools/build_index.py` — 分野 README の一覧生成。単元ごとの見出し＋表にする
- 読む: `concepts/tools/lint_repo.py` — 2段を前提にした検査（分野フォルダの中身・topics.yaml との一致）
- 読む: `concepts/justfile`

**書き換え漏れを防ぐため（優先度: 高）**

- Grep: `rg -n "\]\((\.\./)+" concepts/knowledge` — 移動で壊れる相対リンク
- Grep: `rg -n "topics.yaml|\{分野\}/\{トピック\}|knowledge/\{" concepts --glob '!temp/**'` — 2段の規約を書いている箇所（AGENTS.md・knowledge/AGENTS.md・knowledge/README.md・build_index.py・knowledge-topic スキル・diagram スキル・plans/AGENTS.md）
- Grep: `rg -n "concepts/knowledge/|knowledge/[a-z-]+/[a-z-]+" design leet zenn --glob '!**/temp/**'` — 他リポジトリから concepts のトピックへのリンク

## 触るファイル

### 新規

- `concepts/knowledge/curriculum.yaml` — Step1 の `just sync` で生成（手で書かない）
- `temp/fix_links.py`（使い捨て。Git 外） — 正本の `former` を対応表にしてリンクを書き換える

### 変更

- `concepts/knowledge/**` — 全トピックの移動とリンク書き換え
- `concepts/knowledge/{分野}/README.md` — 単元ごとの一覧（生成）
- `concepts/knowledge/README.md` — 分野一覧（分野の順・名前も生成コピーから作るなら生成に切り替え）
- `concepts/tools/build_index.py`・`concepts/tools/lint_repo.py`
- `concepts/AGENTS.md`・`concepts/knowledge/AGENTS.md`・`concepts/README.md`
- `concepts/.claude/skills/knowledge-topic/SKILL.md`・`concepts/.claude/skills/diagram/SKILL.md`（パス例があれば）・`concepts/.claude/skills/scratch-note/SKILL.md`（分野 README を辿る記述）
- `concepts/scratch/AGENTS.md`・`concepts/scratch/**`（knowledge への相対リンク。少なくとも4件）
- `concepts/justfile`（`index` のコメント）

### 削除

- `concepts/knowledge/{db,backend,infra}/topics.yaml`

## 決定事項・注意点／落とし穴

| 決定 | 理由 |
| --- | --- |
| 単元フォルダには `README.md`（生成の一覧）だけを置く。分野フォルダも `README.md` だけ | 今の「分野フォルダには topics.yaml と README.md だけ」を1段下げて保つ |
| 正本に未登録のトピックは `knowledge/inbox/{slug}/` に置けて、lint は警告にとどめる | concepts を単体で開いている人も書き始められる。登録はルートで行う |
| トピックフォルダの中身（README・NN-*.md・QA.md・index.html・assets/）は変えない | 再編を移動とリンク修正だけに限り、差分を追いやすくする |
| 移動は `git mv`、リンク書き換えは別コミット | 履歴（`git log --follow`）を保ち、レビューしやすくする |

- 落とし穴: `index.html`（graceful-shutdown・paging）の中の相対パスも確認する。
- 落とし穴: `scratch/` から knowledge へのリンクもあれば直す。
- 落とし穴: 依頼者以外（`authors` に無い人）が書いたトピックは無いが、移動前に `rg "^authors" concepts/knowledge` で確認する（共通ベースライン 3）。
- 検証: `just index` で差分が出ないこと、`just lint` がエラー0（リンク切れは既存の `check_links` が見る）。

## 実行中に判明した変更

- `knowledge/README.md` の分野一覧も生成にし、単元 README はファイルごと生成（無ければ `just index` が作る）にした。単元の表は「順・トピック・内容・前提」。リンク表示名が旧 slug のもの（`postgres-mvcc` など）も `{単元}/{トピック}` に直した。
- 使い捨てのリンク書き換えスクリプトは `temp/` ではなくセッションのスクラッチ領域に置いた（`temp/` は編集しない場所）。生成コピーはリンク書き換えのコミットに入った。
- ルートの `just sync` は `design/curriculum.yaml` も書き出すが、Step2 では消して design を触っていない（03 の「やること」の最初の `just sync` で書き出す）。
- 詳細: [progress/02-implementation-notes.md](progress/02-implementation-notes.md)

## ルール更新ポイント

- `concepts/knowledge/AGENTS.md`: 構成を `{分野}/{単元}/{トピック}/` に、`topics.yaml` の節を「階層の正本はルートの `learning/curriculum.yaml`。トピックの追加・移動はルートで直して `just sync`。`knowledge/curriculum.yaml` は生成物」に書き換え
- `concepts/AGENTS.md`「探し方」「書いた後に更新するもの」: 分野 → 単元 → トピックの順に辿る、`topics.yaml` の記述を置き換え
- `knowledge-topic` スキル: 新規トピックの作成手順にルートでの正本更新を入れる

## 進め方

- **実行主体**: メインエージェント、または concepts 担当のサブエージェント（Step3 の design 担当と並行可。同じサブモジュールに同時に書き込まない）。
- **TODO化**: 「移動（git mv）」「リンク書き換え」「スクリプト＋生成」「ルール・スキル・README」の4コミット。最後に concepts で push → ルートで参照更新コミット。
