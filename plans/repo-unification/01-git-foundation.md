---
type: Plan Step
status: implementing-done
---

# Step 1: Git の土台づくりとサブモジュール化

> [00-overview.md](00-overview.md) の続き。以降のステップで大きくファイルを動かすので、最初に現状を Git に残す。リモートは `https://github.com/seiwan-org/{フォルダ名}`（public）でユーザー確認済み。

## やること

1. **concepts**: 既存の `seiwan-org/concepts` の履歴を引き継ぐ。ローカル `concepts/` で `git init -b main` → `origin` に `seiwan-org/concepts` を設定 → `git fetch` → `git reset origin/main`（mixed。インデックスをリモートの内容で埋め、作業ツリーはそのまま）→ 差分（2ファイルの加筆と `scratch/2026-12/`）をコミット → push。
2. **design・leet**: 新規の初回コミットから始める（旧 `fdshg693/{design,leet}` はユーザーが削除するので引き継がない）。ローカルで `git init -b main` → `.gitignore` を整えて現状をコミット。`seiwan-org/{design,leet}` を public で作成して push する。
3. **ルート**: `git init -b main`、ルート用 `.gitignore`。`seiwan-org/engineer-learn` を public で作成し、3つを `git submodule add https://github.com/seiwan-org/{name}.git {name}` で登録してコミット・push。

## 読むべきファイル・実行推奨Grep

**Git 管理から外すものを決めるため（優先度: 高）**

- 読む: `concepts/.gitignore` — 共通で外すもの（`temp/`・`__pycache__/`・`.skill-tools/`）の基準
- 読む: `design/.gitignore` — 現状 `temp/` のみ
- 確認: `design/builds/deliverables/realtime-collab-chat/design-review/temp-preview/` — プレビュー生成物。Git から外す候補
- 確認: `leet/problems/` — 個人の作業。コミット前に外す（[Step 3](03-leet.md) の方針を先取り）

**引き継ぐ履歴と差分を確かめるため（優先度: 高）**

- 実行: `git status` / `git diff --stat`（reset 後） — concepts は 2ファイル変更＋`scratch/2026-12/` 追加だけのはず。それ以外の差分（リモートにだけある変更）が出たら、上書きせず止めてユーザーに確認する

**シンボリックリンクの状態を確かめるため（優先度: 高）**

- 確認: `concepts/.agents/skills` — 中身が `../.claude/skills` のテキストファイル。リモート側の記録（`git ls-files -s .agents/skills` のモードが `120000` か）と比べ、リモートの形を壊さない
- 確認: `design/.agents/skills` — 外部の絶対パス `/c/C/ai/templates/temp/design/.claude/skills` へのリンク

## 触るファイル

### 新規

- `concepts/.git/`・`design/.git/`・`leet/.git/`・`.git/`（ルート）
- GitHub: `seiwan-org/design`・`seiwan-org/leet`・`seiwan-org/engineer-learn`（public）
- `leet/.gitignore` — `problems/`・`__pycache__/`・`.skill-tools/`・`temp/`
- `.gitignore`（ルート） — OS・エディタの生成物程度。サブフォルダは無視しない（サブモジュールとして登録するため）
- `.gitmodules`（ルート）

### 変更

- `design/.gitignore` — `__pycache__/`・`.skill-tools/`・`workspace/`・`**/temp-preview/` を追加
- `design/.agents/skills` — 相対リンク `../.claude/skills` に張り替え
- `concepts/.agents/skills` — リモートの記録どおりの形に戻すだけ（作業ツリーがテキストでも、インデックス上で `120000` なら触らない）

## 決定事項・注意点／落とし穴

- **concepts の履歴は捨てない。** リモートの31コミットの上に積む。design・leet は旧リポジトリを引き継がず新規に始める（旧リポジトリはユーザーが削除）。
- **`git reset`（mixed）で作業ツリーを守る。** `--soft` は init 直後の空インデックスを残すため、全ファイルが削除＋未追跡に見え、`git add -A` で `.agents/skills`（`120000`）が通常ファイルに化ける。`git pull` や `checkout` はローカルの未コミットファイルを上書き・衝突させるので使わない。
- **concepts は共有リポジトリ。** push が non-fast-forward で拒否されたら force push せず止めてユーザーに確認する。
- 改行: `core.autocrlf=true` なので add 時に LF に揃う。`git diff --stat` で全ファイル変更に見えたら autocrlf を疑う。
- **leet の `problems/` はコミットの前に `.gitignore` に入れる。ファイルは消さない。** 新規リポジトリなので最初から追跡されない。
- **design は現状を全てコミットする**（学習者の答えも含む。ユーザー確認済み）。Step 4 で大量に移動するため。
- **`temp-preview/` はコミットから外す。** 生成物で、`slides.md` から作り直せる。外す前に中身が生成物だけかを確認する。
- シンボリックリンク: Git for Windows で実リンクとして扱うには `core.symlinks=true` と開発者モード（またはシンボリックリンク作成権限）が要る。張れない環境では、`git update-index --add --cacheinfo 120000,<blob>,.agents/skills` でインデックスにリンクとして記録する。
- サブモジュール登録: パスに既に Git リポジトリがある場合、`git submodule add <url> <path>` は既存のリポジトリをそのまま使う。push を先に済ませてから登録する（ルートが参照するコミットがリモートに無いと、clone した人が取得できない）。
- 以降の作業はサブリポジトリでコミットし、節目でルートの参照を更新する（Step 5 の AGENTS.md に書く）。
- コミットメッセージ末尾には環境指定の `Co-Authored-By` 行を付ける。
- コミットの名前: 各リポジトリ（concepts・design・leet・ルート）でローカルに `git config user.name seiwan` を設定する（2026-12-06 ユーザー確認）。これで共通ベースラインの「`authors` の値は `git config user.name`」と確定値 `seiwan` が一致する。
- `design/.agents/skills` の張り替え: リンクを削除 → `printf '%s' '../.claude/skills' | git hash-object -w --stdin` → `git update-index --add --cacheinfo 120000,<blob>,.agents/skills`。作業ツリーには同じ文字列をテキストで置く（`core.symlinks=false` のため）。
- ルートの順序: 先に `git submodule add` を行い、`plans/`・`.gitignore` の add は後にする（先に `git add -A` すると `.gitmodules` 無しの gitlink になる）。

## ルール更新ポイント

- このステップでは更新しない。サブモジュール運用（サブリポジトリでコミット→ルートの参照更新）はルート `AGENTS.md`（[Step 5](05-root-readme.md)）に書く。

## 実行中に判明した変更

- 2026-12-06 着手前: 旧 `fdshg693/{design,leet}` はユーザーが削除するため引き継がない方針に変更（やること2・決定事項）。プランレビューを受け `reset --soft` → mixed、コミット名 `seiwan`、symlink・ルート順序の手順を追記（決定事項）。

## 進め方

- **実行主体**: メインエージェント。リモート作成・push はユーザー確認済みなので、そのまま `gh repo create seiwan-org/{name} --public` と push を行ってよい。
- **TODO化**: やること 1、2（design・leet で1つ）、3 をそれぞれ1 TODO。各 push の前に `git status` と `git diff --stat` を見て、想定外のファイルが入っていないか確かめる。
