---
type: Plan Step
status: implementing-done
---

# Step 1: 階層 YAML（SSOT）と検査・配布スクリプト

## やること

- `learning/curriculum.yaml` の形を決め、concepts（16 トピック）と design（読み物 17・お題 22。同名の `live-ticket-sales` をまとめて 38 トピック）を、下の「分類案」（了承済み）どおりに書く。
- `learning/tools/curriculum.py` を作る。`check`（正本の検査）・`sync`（各サブモジュールへ自分の木だけを生成コピー）・`sync --check`（生成コピーが正本と一致するか）の3つ。
- 各トピックに旧パス `former` を書き、Step2・3 のリンク書き換えと移動の対応表にする（Step3 完了時に消す）。
- ルートに `justfile` を作り、`just sync`・`just lint`（この時点では plans と curriculum の検査）を置く。

## 読むべきファイル・実行推奨Grep

**今の分類と一覧の生成方法を知るため（優先度: 高）**

- 読む: `concepts/knowledge/{db,backend,infra}/topics.yaml` — 現在の正本（slug と summary）。summary は正本へ移す
- 読む: `concepts/tools/build_index.py` — topics.yaml から README 一覧を作る処理。Step2 で読み先を生成コピーに替えるので形を合わせる
- 読む: `design/reading/README.md`・`design/practice/README.md`・`design/answers/README.md` — 手書きの一覧と列（一言・派生・掘る部品）。どの列を YAML に持たせるかを決める
- 読む: `design/practice/AGENTS.md` — お題の frontmatter（`focus`）

**分類の材料（優先度: 中）**

- 読む: 各トピック・題材の `README.md` 冒頭だけ。本文は開かない
- Grep: `rg -l "\]\(\.\./" concepts/knowledge` — トピック間の既存リンク。`requires` の候補になる

## 触るファイル

### 新規

- `learning/curriculum.yaml` — 正本
- `learning/tools/curriculum.py` — PEP 723・`uv run`。`check` / `sync`
- `justfile`（ルート）

### 変更

- なし（生成コピーの書き出しと各サブモジュールの読み替えは Step2・3）

## 決定事項・注意点／落とし穴

| 決定 | 理由 |
| --- | --- |
| トピック ID は `{repo}/{分野}/{単元}/{トピック}`（例: `concepts/db/postgres/mvcc`）。各 slug は英小文字ケバブケース | 学習記録のパス・`requires`・スクリプト出力で同じ文字列を使える |
| 単元内のトピックの並び順 = 推奨の学習順。単元・分野の並び順も同じ意味を持つ | 順序のための番号フィールドを持たない（並べ替えだけで済む） |
| トピックが持つキー: `slug`・`title`（一覧の表示名）・`summary`・`requires`（任意。他トピック ID の配列）・`former`（移行中だけ）。design だけ `materials`（`reading`・`practice` の一方か両方）・`scale`（`system` か `code`）・`focus`（一覧の「掘る部品」列）・`variants`（`aws` などの派生）を持つ | 一覧の列と次の題材提案に要る最小限。`authors` 等は教材ファイル側に残す |
| 分野・単元は `slug` と `title` を持つ。単元は1トピックだけでもよい | 3段を必須にして形を一定にする |
| design は「同じ slug の読み物とお題」を1トピックにまとめる（`materials: [reading, practice]`。例: `live-ticket-sales`）。slug は design 全体で一意 | 今の lint も同じ slug の読み物とお題を同じ規模に置かせている。ID・記録パスが衝突せず、「読んで（level 1）→ 練習する（level 3）」が1トピックで表せる |
| `check` が見るもの: ID の一意・slug の形・`requires` の参照先の存在・循環なし・キーの許可リスト。教材パスの存在は `--paths` を付けたときだけ見る（Step2・3 が終わるまでは教材が旧位置にあるため）。Step3 完了時に `just lint` へ `--paths` を足す | Step1 の時点で `just lint` を通すため |
| `sync` は `concepts/knowledge/curriculum.yaml` と `design/curriculum.yaml` に、その repo の木だけを書き出す。先頭に「生成物。正本はルートの learning/curriculum.yaml。手で直さない」のコメント | サブモジュール単体の clone でも一覧生成・lint が動く |
| 正本が無い環境（サブモジュール単体 clone）では、トピックの追加・移動はできない（コピーを直さない）。そのときはルートで作業する | 正本を1つに保つための割り切り。各サブモジュールの AGENTS.md に書く |

- 注意: 分類はこのプランで最大の判断。単元の切り方で以後のフォルダ名が決まり、後から変えるとリンクをまた書き換えることになる。

## 分類案（2026-12-16 ユーザー了承済み）

単元の中の並びが学ぶ順。トピック名は、単元名と重なる接頭辞を落とす（例: `postgres-mvcc` → `postgres/mvcc`）。

### concepts（`knowledge/{分野}/{単元}/{トピック}/`）

| 分野 | 単元 | トピック（旧 slug） |
| --- | --- | --- |
| db データベース | fundamentals 共通の基礎 | index（index）→ paging（paging） |
| | postgres PostgreSQL | overview（postgres-overview）→ mvcc（postgres-mvcc）→ lock（postgres-lock）→ privileges（postgres-privileges）→ partitioning（postgres-partitioning）→ features（postgres-features） |
| | nosql NoSQL | basics（nosql-basics）→ dynamodb（dynamodb-basics） |
| | redis Redis 系 | basics（redis-basics）→ internals（redis-internals）→ valkey（valkey） |
| infra インフラ | container コンテナ | linux-container-k8s（同じ）→ ecs-task（同じ） |
| backend バックエンド | lifecycle 起動と停止 | graceful-shutdown（同じ） |

分野の順は db → infra → backend（graceful-shutdown がコンテナの知識を使うため）。

### design（`reading|practice|answers/{分野}/{単元}/{slug}`。slug は変えない）

| 分野 | 単元 | トピック（R=読み物・P=お題） |
| --- | --- | --- |
| data データの持ち方と読み書き | modeling データモデルの基本 | friend-request P → meeting-room-booking P → url-shortener R → safety-check R |
| | read-scaling 読み取りを捌く | media-read-replicas R → news-feed R |
| | search 検索 | product-search R → internal-rag-chat R |
| | consistency 同時実行と整合性 | survey-lottery P → ec-cart P → live-ticket-sales R+P → payment-ledger-ha R |
| messaging 非同期処理 | queue キュー | azure-storage-queue-report-generation-queue P → azure-service-bus-order-queue-basics P → queue-notification P → serverless-media-pipeline R → web-crawler R |
| | event-driven イベント駆動 | kafka-order-events P → kafka-outbox-read-model P → ec-order-processing P → iot-telemetry R |
| realtime リアルタイム | push サーバーからの配信 | azure-signalr-order-status-channel P → azure-signalr-store-inventory-push P → azure-signalr-broadcast-unit-sizing P → realtime-collab-chat R |
| | media 音声と文字起こし | voice-call-basic P → live-transcript R |
| platform 基盤とアクセス制御 | network 閉域ネットワーク | azure-vnet-private-network P → private-network-app R → azure-storage-private-endpoint-lockdown P |
| | access-control 権限とテナント分離 | user-role-admin P → ec-shared-db-roles R → azure-storage-data-lake-acl P → saas-multi-tenant R → aks-multi-tenant-platform P |
| | traffic 流量制御 | rate-limiter R |
| frontend フロントエンド（scale: code） | react React | react-search-list P → react-server-components-dashboard P |

`scale` は frontend の2つだけ `code`、残りは `system`。分野の順は data → messaging → realtime → platform → frontend。

### 木をまたぐ前提（`requires` の初期値）

| トピック | 前提 |
| --- | --- |
| design/data/modeling/friend-request | concepts/db/fundamentals/paging |
| design/data/search/product-search | concepts/db/fundamentals/index |
| design/data/read-scaling/news-feed・design/platform/traffic/rate-limiter | concepts/db/redis/basics |
| design/data/consistency/live-ticket-sales | concepts/db/postgres/lock |
| design/data/consistency/payment-ledger-ha | concepts/db/postgres/mvcc |
| design/platform/access-control/ec-shared-db-roles | concepts/db/postgres/privileges |
| design/platform/access-control/aks-multi-tenant-platform・concepts/backend/lifecycle/graceful-shutdown | concepts/infra/container/linux-container-k8s |

迷った点: friend-request と url-shortener は「検索」にも入れられるが、入門向けなので modeling に入れた。rate-limiter は1つだけの単元になる。internal-rag-chat は独立した分野（ai）にせず search に入れた。
- 注意: 今の design の lint は「reading 内・practice 内でそれぞれ一意、同じ slug の読み物とお題は同じ規模」（`check_slugs`）。3段にしても `workspace/{slug}/` はフラットなので、design の slug は design 全体で一意に保つ（読み物とお題の同名は同じトピックとみなす）。
- 注意: Step1 では `sync` を実行してもサブモジュールにはコミットしない。生成コピーの書き出しとコミットは Step2・3 の最初に行う（サブモジュールの今の lint と食い違うため）。
- 注意: 正本を直すたびに「`just sync` → サブモジュールでコミット・push → ルートで参照更新」が要る。ルート AGENTS.md に手順として書く。

## 実行中に判明した変更

- `requires` は承認済みの「木をまたぐ前提」だけを入れた。concepts 内のリンクは双方向が多く、単元内の並び順で足りるため。
- 正本のトップレベルは `repos: {concepts|design}: domains: [ … units: [ … topics: [ … ]]]`。`former` は concepts が文字列、design が旧パスのリスト（answers は practice と同じなので書かない）。生成コピーは `former` を落とし、先頭に `repo:` を持つ。
- Step1 の `just lint` は `curriculum.py check` だけ（`sync --check` は生成コピーをコミットする前は必ず失敗するため）。`sync --check` は Step3 の最後に `--paths` と一緒に足す（03 に反映済み）。

## ルール更新ポイント

- ルート `AGENTS.md`: 「階層の正本」節を足す（正本は `learning/curriculum.yaml`、トピックの追加・移動・名前変更はここを直して `just sync`、生成コピーは手で直さない、その後のサブモジュールのコミット・push・ルートの参照更新の順）

## 進め方

- **実行主体**: メインエージェント。分類案の作成だけサブエージェント（Explore）に各 README 冒頭を読ませて下書きさせてよいが、採否はメインがユーザーと決める。
- **TODO化**: 「分類案をユーザーと確定」「curriculum.yaml」「curriculum.py＋justfile」の3項目。
