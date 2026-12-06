---
type: Plan Step
status: implementing-done
---

# Step 2: `neetcode` スキルを作る

## やること

`leet/.claude/skills/neetcode/` を作り、NeetCode の問題取得（今の `fetch_neetcode`）と解答記録スクリプト（`tools/neetlog.py`）を移す。講評・昇格は `leetcode` スキルの手順へリンクし、NeetCode 固有の差分だけを書く。

## 読むべきファイル・実行推奨Grep

**移す中身を把握するため（優先度: 高）**

- 読む: Step1 後の `leetcode/scripts/scaffold.py` — import する関数と、受け取る question dict の形（`contentMarkdown`・`questionFrontendId: None` → フォルダ名 `nc-{slug}`・langSlug）
- 読む: `leet/tools/neetlog.py` — `ROOT = Path(__file__).resolve().parent.parent` で既定パスを決めている（移すと壊れる）
- 読む: `leet/justfile` の `log-sync`・`log-due`

**参照元を洗い出すため（優先度: 中）**

- Grep（leet 内）: `neetlog|--neetcode|neetcode.io/problems` — README「解答記録」・AGENTS.md「解答記録」が該当

## 触るファイル

### 新規

- `.claude/skills/neetcode/SKILL.md` — 振り分け: 取得 → `fetch.md`、提出の取り込み・記録 → `submissions.md`、講評・昇格 → `../leetcode/review.md`・`promote.md` に NeetCode 固有の差分（下の「決定事項」）を添える
- `.claude/skills/neetcode/fetch.md` — NeetCode API の注意（今の AGENTS.md「leet2md.py」節の NeetCode 部分）
- `.claude/skills/neetcode/submissions.md` — 解答記録（`log-sync`・`log-due`）の使い方。列・復習間隔の正本は引き続き README「解答記録」。提出メモ（`neetcode-notes/`）の同期の規則は Step3 で書き足す
- `.claude/skills/neetcode/scripts/fetch.py` — NeetCode の取得と CLI（標準ライブラリだけ）。`../../leetcode/scripts/scaffold.py` を import
- `.claude/skills/neetcode/scripts/neetlog.py` — `tools/neetlog.py` を `git mv`

### 変更

- `justfile` — `log-sync`・`log-due` のパス。`just nc {slug-or-url} *args` を足す
- leet `AGENTS.md`・`README.md` — 「解答記録」のスクリプトのパス、NeetCode の取得コマンド、スキル表
- `.claude/skills/leetcode/SKILL.md` — `neetcode` スキルへの導線が実在のパスを指すか確かめる（Step1 で書いた文面の確認）

### 削除

- `tools/neetlog.py`（移動）

## 決定事項・注意点／落とし穴

| 決定・注意 | 理由 |
| --- | --- |
| `neetlog.py` のリポジトリルートは `git -C {スクリプトのあるフォルダ} rev-parse --show-toplevel` で決める | cwd 基準だとサブモジュールの中や engineer-learn のルートで実行したときに別のリポジトリを指す。置き場所の深さにも依存しない |
| `fetch.py` は API の `starterCode` のキーを `NEETCODE_LANGS` の逆引きで LeetCode の langSlug（`python`→`python3`、`go`→`golang`）に直し、`description` を Markdown のまま `contentMarkdown` に入れて `scaffold.py` に渡す | `scaffold.py` にサイトの分岐を持たせない（Step1 の決定）。直さないと Python の雛形が見つからず `# TODO` だけの解答ファイルになる |
| `scaffold.py` は相対パスで import し、見つからなければ「leetcode スキルが必要」とエラーにする | スキル間の依存を隠さない |
| 講評・昇格の手順は書き写さない。`SKILL.md` に差分だけを書く: 問題フォルダは `nc-{slug}`、講評の対象と書き先は `review.md` の手順1・4を上書きする（Step3 以降は、提出コードを `neetcode-submissions/` から読み、`neetcode-notes/{slug}/README.md` の該当する提出節の「AI 講評」に書く） | 手順の正本を1つに保ちつつ、上書きする箇所を明示する |
| `description` は「NeetCode の問題を取得」「提出を取り込む」「提出を講評」「復習日」をトリガーに入れ、「LeetCode の問題・URL は leetcode スキル」と書き分ける | 2スキルの自動選択の衝突防止（leetcode 側にも逆向きを書いてある） |
| ヒントは `scaffold.py` が Markdown 済みとして受け取る（Step1 で `markdownify` の呼び出しを `scaffold.py` から外した）。旧 `leet2md.py` は NeetCode のヒントも `markdownify` に通していたので、`fetch.py` で `<b>`→`**`・`<code>`→`` ` `` などを標準ライブラリで変換してから渡す | 変換しないと `<b>Recommended Time & Space Complexity:</b>` がそのまま出て、基準の出力とずれる（Step1 で判明） |
| leet `AGENTS.md` の「NeetCode の問題の取得（neetcode スキルへ移すまでの記録）」節を `neetcode/fetch.md` へ移して消し、「作業ごとに読むもの」に NeetCode の取得の行を足す | Step1 では取得手段が無い間の記録として残した |
| 動作確認: `just nc two-integer-sum` の出力を旧 `leet2md.py --neetcode` の出力と diff。Step1 の一時ディレクトリが消えていたら、`git -C leet show e76e13b:leet2md.py` で旧スクリプトを一時ディレクトリへ取り出して出力を取り直す。`just log-sync`・`just log-due` が移動前と同じ結果になること | 移動で挙動を変えない |

## ルール更新ポイント

- leet `AGENTS.md`「解答記録（problems/log.csv・tools/neetlog.py）」: 見出しとパスを新しい場所に。「変えたら neetlog.py も同じコミットで直す」の対象パスも
- leet `AGENTS.md`「作業ごとに読むもの」: NeetCode の取得・解答記録の行を `neetcode` スキルへ
- leet `README.md`「解答記録」「エージェント用スキル」

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: (1) スキル作成・`neetlog.py` 移動・justfile、(2) 基準との diff と `log-sync`/`log-due` の確認・ドキュメント更新・`just lint`。コミットは (2) の後に1回し、Step1 と合わせて leet を push してルートの参照を更新する。
