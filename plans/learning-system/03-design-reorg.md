---
type: Plan Step
status: ready
---

# Step 3: design の reading・practice・answers を3段に再編

## やること

- 最初に `just sync`（ルート）で `design/curriculum.yaml` を書き出す。
- `reading/{scale}/{slug}/` → `reading/{分野}/{単元}/{slug}/`、`practice/{scale}/{slug}.md` → `practice/{分野}/{単元}/{slug}.md`、`answers/{scale}/{slug}/` → `answers/{分野}/{単元}/{slug}/` へ `git mv` で移す。
- 規模（system / code）はフォルダから外し、生成コピー `design/curriculum.yaml` の `scale` 属性にする。
- `reading/README.md`・`practice/README.md` の一覧を生成コピーから作る（`just index` を design にも作る）。`answers/README.md` の一覧はフォルダを走査して生成する。
- lint・ルール・`design-practice` スキルを新しいパスに合わせる。
- Git 外のファイル（`deliverables/`・`img/*.preview.*`・`img/*.json`）を手で新しい位置へ移し、空になった旧 `{scale}/` フォルダを消す。
- 正本に未登録の新しいお題の仮置き場 `practice/inbox/{slug}.md` を作る（lint は警告）。
- 最後にルートの `just lint` に `curriculum.py check --paths` と `curriculum.py sync --check`（生成コピーが正本と一致するか。両サブモジュールに生成コピーがコミットされてから）を足し、正本から `former` を消す。

## 読むべきファイル・実行推奨Grep

**直すスクリプトとルールを理解するため（優先度: 高）**

- 読む: `design/tools/lint_repo.py` — `SCALES` を前提にした検査全体（reading / practice / answers / slug の一意 / 一覧との一致）
- 読む: `design/AGENTS.md`「規模（system / code）」・`design/{reading,practice,answers}/AGENTS.md`
- 読む: `design/.claude/skills/design-practice/SKILL.md` — `{scale}` を含むパスの記述（お題の作成・共有・昇格）
- 読む: `design/justfile`

**書き換え漏れを防ぐため（優先度: 高）**

- Grep: `rg -n "\{scale\}|<規模>|(reading|practice|answers)/(system|code)" design --glob '!temp/**'` — 規約・スキル・本文内のパス（本文内リンクは約 17 か所）
- Grep: `rg -n "design/(reading|practice|answers)" concepts leet zenn --glob '!**/temp/**'` — 他リポジトリからのリンク

**協力者への影響を見るため（優先度: 中）**

- Grep: `rg -n "^authors" design/reading design/practice design/answers` — se4ki6 の書いたお題・回答がある。移動はパス変更のみで中身は書き換えない

## 触るファイル

### 新規

- `design/curriculum.yaml` — Step1 の `just sync` で生成
- `design/tools/build_index.py` — reading・practice・answers の README 一覧の生成（concepts の `build_index.py` を参考に）

### 変更

- `design/reading/**`・`design/practice/**`・`design/answers/**` — 移動と本文内リンクの書き換え
- `design/reading/README.md`・`design/practice/README.md`・`design/answers/README.md` — 一覧を生成区間（`<!-- topics:start -->`〜）に置き換え。「次の題材（お題の候補）」節は手書きのまま残す
- `design/tools/lint_repo.py`・`design/justfile`
- `design/AGENTS.md`・`design/README.md`・`design/{reading,practice,answers}/AGENTS.md`
- `design/.claude/skills/design-practice/SKILL.md`
- `design/.claude/skills/marp-deck/SKILL.md`（`reading/<規模>/<題材>/deliverables/`）・`design/.claude/skills/diagram/SKILL.md`（パス例）
- `README.md`（ルート）— `reading/{system,code}/` などの説明
- `learning/curriculum.yaml`・`justfile`（ルート）— `former` の削除と `--paths` の有効化

## 決定事項・注意点／落とし穴

| 決定 | 理由 |
| --- | --- |
| 一覧は単元ごとの表にし、`scale`（system / code）は列で示す | フォルダから外した規模を一覧で失わない |
| `workspace/{slug}/` はフラットのまま。slug は design 全体で一意（Step1 の `check` と design の lint の両方で見る） | 協力者の手元の作業場を動かさずに済む |
| answers は「practice と同じ `{分野}/{単元}/{slug}`」を lint で対応付ける（今の `{scale}/{slug}` 対応の置き換え） | 回答とお題の対応の検査を保つ |
| 未登録のお題は `practice/inbox/{slug}.md` に置けて、lint は警告にとどめる。登録時に正しい位置へ移す | 協力者（se4ki6）が design 単体で開いてもお題を足せる |
| お題の frontmatter の `focus` は残す（正本の `focus` は一覧用の写し。食い違いは lint で警告） | お題ファイル単体で読んだときの情報を減らさない |

- 協力者（se4ki6）への周知はしない（2026-12-16 ユーザー決定）。
- 落とし穴: `img/` の検査（`reading/{scale}/{slug}/img/`）のパス前提も直す。
- 落とし穴: `git mv` は Git 外のファイル（`deliverables/` など。例: `reading/system/url-shortener/deliverables`）を動かさない。残ると新しい lint が旧 `system/` を分野フォルダと誤認する。手で移してから旧フォルダを消す（協力者の手元に残る分は対応しない）。
- 参考（Step2 の concepts 実装。2026-12-16）: `concepts/tools/build_index.py` は生成コピーを読み、`knowledge/README.md`・分野 README・単元 README（無ければ作る）のマーカー間を生成する。`lint_repo.py` はフォルダを生成コピーと突き合わせ、正本に無いフォルダはエラー、`inbox/` は警告。design もこの形に合わせると、ルール・スキルの書き方を concepts とそろえられる。
- 注意（Step2 で判明）: ルートの `just sync` は concepts と design の両方を書き出す。Step2 完了時点で concepts の生成コピーはコミット済みなので、Step3 の最初の `just sync` で差分が出るのは `design/curriculum.yaml` だけのはず。リンク書き換えなどの使い捨てスクリプトは `temp/`（編集しない場所）ではなくセッションのスクラッチ領域に置く。
- 検証: `just index` の再実行で差分0、`just lint` エラー0、壊れた相対リンク0。

## ルール更新ポイント

- `design/AGENTS.md`「規模（system / code）」: フォルダではなく `curriculum.yaml` の `scale` 属性であること。「書いた後に更新するもの」を「ルートで正本を直して `just sync`、design で `just index`」に
- `design/practice/AGENTS.md`・`reading/AGENTS.md`・`answers/AGENTS.md`: パスを `{分野}/{単元}/{slug}` に
- `design-practice` スキル: 新しいお題を作るときに正本（ルート）へ1行足す手順。サブモジュール単体で開いているときは、お題ファイルだけ作り「ルートで正本に追加が必要」と伝える

## 進め方

- **実行主体**: メインエージェント、または design 担当のサブエージェント（Step2 と並行可）。
- **TODO化**: 「移動（git mv）」「リンク書き換え」「build_index＋lint」「ルール・スキル・README」の4コミット。design で push → ルートで参照更新コミット。
