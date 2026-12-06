---
type: Plan Step
status: implementing-done
---

# Step 6: 仕上げ（一覧・検査・temp の片付け）

## やること

- design で `just lint` と `just mermaid` を通す。
- 4題の画像を並べて画風・枚数（1問最大2枚）・ネタバレになっていないかを確かめる。
- design の push を確かめ、ルートの `design` 参照が push 済みのコミットを指すようにする。
- `temp/` の元ファイル（4題分の md・png と `PROBLEMS.md`）を消すか、ユーザーに確かめて決める。`temp/memo.md` は今回の対象外なので残す。
- ユーザーに、補完した箇所・解釈した箇所・確認が要る箇所の一覧を伝える。

## 読むべきファイル・実行推奨Grep

**検査（優先度: 高）**

- 実行: `cd design && just lint`、`just mermaid answers/system practice/system reading/system/live-ticket-sales`（引数の形は `check_mermaid.py` の usage を見る）
- Grep: `rg -n "補足（AI）" design/practice design/answers design/reading` — 補完した箇所の一覧を作る（ユーザーへの報告に使う）
- Grep: `rg -n "answers/" design/practice` — お題から回答へのリンクが無いこと（lint でも検査される）

**一覧（優先度: 中）**

- 読む: `design/practice/README.md`・`design/answers/README.md`・`design/reading/README.md` — 4題（reading は1題）が規模 `system` の節に並んでいるか

## 触るファイル

### 変更

- `design/*` — 検査で見つかった直し（あれば）
- ルート: `design` のサブモジュール参照

### 削除（ユーザーの了承後）

- `temp/PROBLEMS.md`・`temp/アンケートフォーム設計.png`・`temp/ユーザー管理アプリ-問題.md`・`temp/ユーザー管理アプリ.png`・`temp/ライブチケット販売サービス.md`・`temp/ライブチケット販売サービス.png`・`temp/ライブチケット販売サービス-模範解答.png`・`temp/会議室予約.md`

## 決定事項・注意点／落とし穴

| 決定 | 理由 |
| --- | --- |
| temp の元ファイルはユーザーの了承を得てから消す | 依頼は「移動」だが、`temp/` は Git 外で消すと戻せない。元画像（とくに模範解答と手書きの図）は読み起こしの見落としを後から確かめる唯一の元 |
| 画像どうしの比較は新規のサブエージェントに言葉で評価させる | imagegen-cli の読み方の規則 5（3枚以上の比較はサブエージェント） |

- design 側のコミットを push してからルートの参照を更新する（ルート AGENTS.md「サブモジュールの扱い」）。push するかはユーザーに確かめる。
- 画像生成の合計費用（各サイドカーの `cost_usd` の和）を報告に含める。

## ルール更新ポイント

- なし。検査で規約の穴が見つかったら、Step 1 で直したファイル（`design/answers/AGENTS.md` など）と `tools/lint_repo.py` を同じコミットで直す。

## 進め方

- **実行主体**: メインエージェント。画像の見比べだけ新規のサブエージェント。
- **TODO化**: (1) 検査と直し、(2) push とルートの参照更新、(3) temp の扱いの確認と片付け、(4) 報告。完了記録は `progress/` に書いてから概要を `implementing-done` にする。

## 実行中に判明した変更

- 2026-12-06: 画像の見比べで `sale-rush.webp` の作り直しを勧められ、作り直した（design `7ffd0d7`）。詳細は [progress/99-completion.md](progress/99-completion.md)。
