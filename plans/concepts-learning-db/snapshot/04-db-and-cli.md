---
type: Plan Step
status: planning-breakdown
---

# Step 4: ローカル DB と learn.py の書き換え

> [00-overview.md](00-overview.md) の続き。章 ID は [02-concepts-format.md](02-concepts-format.md)、設問 ID は [03-question-format.md](03-question-format.md) に従う。

## やること

学習結果を `learning/.local/progress.sqlite3`（Git 外）に保存するスキーマと、それを読み書きする `learning/tools/learn.py` を作り直す。旧 `learn.py`（Markdown の記録を読む実装）は置き換える。interactive-learning の既存 DB（補助教材の教材版・セッション・回答・読了）は別ファイル `learning/.local/lessons.sqlite3` のままにし、このステップでは触らない（移すのは [05-browser-runtime.md](05-browser-runtime.md)）。`progress.sqlite3` のスキーマとマイグレーションの持ち主は `learning/app/db.py` だけ。

DB に持つもの（初版の案）:

- **章の状態**: 章 ID・読了日時・読了時の章ファイルのハッシュ（あとで章が更新されたら「更新あり」と出す）・最後のテスト日・最後の正答（0.5 刻み）・次の復習日。
- **テスト**: テスト ID・トピック・範囲の章・作成日時・状態（未回答 / 回答済み / 採点済み）。
- **出題した設問**: テスト ID・設問 ID（問題集にあれば）・出題時の本文（資料・作業）のスナップショット・正解と誤答メモ（画面には出さない）・関連する章 ID。
- **答案と採点**: 小問ごとの解答文・○/△/×・講評（ヒント先行）・採点日時。
- **設定**: `focus`（重点の分野・単元 ID のリスト。旧プロフィールの代わり）。
- スキーマのバージョン番号（`PRAGMA user_version`）と前進のみのマイグレーション。

CLI（ルートで `uv run learning/tools/learn.py ...`。すべて `--json` 対応、`--date` で今日を差し替え可）:

| コマンド | 中身 |
| --- | --- |
| `status [TOPIC]` | 分野・トピックごとの章の進み（読了 n/m・テスト済み・次の復習）。トピック指定で章ごとの詳細 |
| `next` | 次の候補を理由付きで（下の規則） |
| `due [--days N]` | 復習期限の来た章（トピックでまとめて表示） |
| `read TOPIC CHAPTER... \| --all` | 章を読了にする（ブラウザの「読了にする」と同じ記録） |
| `test create TOPIC --chapters ... --from-bank ID... --new FILE` | テストを作る。問題集の設問と、AI が新しく作った設問（設問ファイルと同じ Markdown 片）を受け取り、出題分を返す |
| `test show TEST_ID` | 出題内容と答案（正解は `--with-answers` のときだけ。`--as-bank` で問題集の形式の Markdown 片を出す） |
| `grade TEST_ID --input FILE` | 小問ごとの ○/△/× と講評を書き込み、章ごとの正答・次の復習を更新する |
| `export [--format md\|json] [--out PATH]` | 学習結果の書き出し（既定は `temp/` 配下。Git 管理には書かない） |
| `focus [set ID...]` | 重点の表示・変更 |
| `rename-chapter OLD NEW` / `rename-topic OLD NEW` | 章 slug・トピック ID の変更に記録を追従させる |
| `lint` | 設問ファイルの検査（Step3）と、DB の章・トピックが正本・教材に実在するか（孤立は警告） |

`next` の規則（旧規則から design 関連を除き、章単位に直したもの）: (1) 復習期限切れの章 (2) 読みかけのトピック（一部の章だけ読了） (3) 読了後にテストしていない章 (4) 前提を満たした未着手トピック（前提は `requires` と同じ単元の直前のトピック。全章読了で満たす）。未執筆トピック（章 0 件）は出さず、前提としては「満たした」とみなす（「同じ単元の直前」は直前の執筆済みトピックを見る）。こうしないと未執筆の linux トピックを前提に持つトピックが永久に出ない。各区分3件まで。

復習の間隔は旧 `REVIEW_INTERVALS`（正答率 100% → 21 日、60% 以上 → 7 日、それ未満 → 2 日）を章ごとに適用する。設問が複数章にまたがるときは、その設問の点を関連する章すべてに数える。`test create` は、範囲の各章に設問が1問以上結び付いていることを検査し、満たさなければ作らない（どの設問にも結び付かない章が「テストしていない」に残り続けるのを防ぐ）。

## 読むべきファイル・実行推奨Grep

**引き継ぐロジックを確認するため（優先度: 高）**

- 読む: `learning/tools/learn.py` — `cmd_next` の規則・前提の判定・`REVIEW_INTERVALS`・`--json` の出力形（スキルが読む形を大きく変えない）
- 読む: `learning/tools/curriculum.py` — 正本の読み込み（import して再利用する）

**DB の作法を確認するため（優先度: 高）**

- 読む: `.claude/skills/interactive-learning/scripts/storage.py` — トランザクション・タイムスタンプ（UTC ISO 8601）・テーブル定義・旧 DB 移行の書き方。同じ DB に同居させるので作法を合わせる

## 触るファイル

### 新規

- `learning/app/__init__.py` — `learning/app/` をパッケージにする（`learn.py` は `sys.path` に `learning/` を足して `app` を import する）
- `learning/app/db.py` — `progress.sqlite3` のスキーマ・マイグレーション・接続
- `learning/app/curriculum_view.py` — 正本（concepts だけ）と教材フォルダを突き合わせ、トピック → 章の一覧（表示名・ハッシュ・未執筆か）を作る
- `learning/tests/test_learn_cli.py`

### 変更

- `learning/tools/learn.py` — 全面書き換え（PEP 723 の `uv run`。依存は `pyyaml` のまま）
- `.gitignore` — `learning/.local/`
- `justfile` — `status`/`next`/`due` はそのまま、`export` を追加。`lint` の `learn.py lint` は残す

## 決定事項・注意点／落とし穴

- 学習者名・`--learner`・`status --all` は廃止（DB がクローンごとに1人分のため）。
- DB はルートからの相対パスで解決する（スクリプトの位置から `learning/.local/` を求める）。ワークツリーごとに別 DB になるのは仕様（範囲外と合意済み）。
- 章ファイルのハッシュは本文の更新検知のためだけに使い、ハッシュが変わっても読了は消さない（「更新あり」と出すだけ）。
- サーバ（Step5）と CLI が同時に書く。SQLite の WAL とトランザクション（`BEGIN IMMEDIATE`）、`timeout` で衝突を避ける。
- `export` の出力にはローカルの絶対パスを含めない。
- `test show` の既定の出力と、Step5 の画面 API は、採点前に正解・誤答メモを返さない（表示側ではなくデータを返す側で隠す）。
- このステップで旧 `start`・`review` は無くなる。Step6 までの間、旧 `learning` スキルの手順は動かない（概要の決定事項で許容）。
- 旧記録（`learning/topics/`・`learning/learners/`）は読み込まない（移行しない）。削除は Step6。

## ルール更新ポイント

- `learning/AGENTS.md`（Step6 でまとめて書き換える）: DB の置き場所・書き出し・コマンド一覧・`next` の規則。

## 進め方

- **実行主体**: メインエージェント。
- **TODO化**: (1) スキーマと curriculum_view、(2) `status`/`next`/`due`/`read`、(3) `test`/`grade`、(4) `export`/`focus`/`rename-*`/`lint`。各1コミット、テストを同じコミットに含める。
