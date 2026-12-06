---
type: Plan Step
status: implementing-done
---

# Step 4: ルートの README を直し、サブモジュールの参照を更新する

## やること

ルートの README の design の行を新しい範囲に合わせ、push 済みの design・concepts のコミットを参照に取り込み、ルートで1コミットにする。最後にこのプランの完了記録を書き、プランを片付ける。

## 読むべきファイル・実行推奨Grep

**直す文面と手順を確かめるため（優先度: 高）**

- 読む: `README.md` — サブモジュールの表の design の行（「学ぶもの: システム設計」「主な活動」）
- 読む: `AGENTS.md`「サブモジュールの扱い」— 参照は push 済みのコミットを指す、ルートのコミットに取り込んだ内容を書く
- 実行: `git -C design status -sb`・`git -C concepts status -sb` — push 済みであること（`ahead` が無いこと）の確認

**後片付けの手順（優先度: 中）**

- 読む: `plans/guides/plan-execution.md`「完了後の後片付け」

## 触るファイル

### 変更

- `README.md` — design の行: 学ぶもの「設計判断（system / code）」、主な活動に `practice/{system,code}/` が分かる程度の表記
- サブモジュール参照 `design`・`concepts` — `git add design concepts`

## 決定事項・注意点／落とし穴

| 決定 | 理由 |
| --- | --- |
| design と concepts の参照更新と README の修正を1コミットにまとめる | README の説明と参照先の中身が揃った状態だけをルートの履歴に残す |

- 注意: どちらかが未 push なら参照を更新しない（ほかの人の `git submodule update` が失敗する）。push はユーザーの確認を取ってから。
- 注意: ルートの `plans/AGENTS.md`「導入先固有の運用」には design の `plans/` の話は無い。今回は変えない。

## ルール更新ポイント

- なし（ルートの AGENTS.md は変えない）。

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: 「README＋参照更新のコミット」「完了記録とプランの片付け」の2項目。
