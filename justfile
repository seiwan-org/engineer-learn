# 学習の階層の正本（learning/curriculum.yaml）を、各サブモジュールへ生成コピーとして書き出す
sync:
    uv run learning/tools/curriculum.py sync

# 学習の現状（分野ごとの進み具合と記録のあるトピック）。例: just status --all / just status --json
status *args:
    @uv run -q learning/tools/learn.py status {{args}}

# 次の題材の候補を理由付きで出す。例: just next --json
next *args:
    @uv run -q learning/tools/learn.py next {{args}}

# 復習の期限が来たトピック。例: just due --days 7
due *args:
    @uv run -q learning/tools/learn.py due {{args}}

# プランの検査（plans/lint_plans.py）と、正本の検査（形・前提・各トピックの教材の位置）・生成コピーが正本と一致するかの検査（learning/tools/curriculum.py）、学習記録の検査（learning/tools/learn.py）
lint:
    uv run plans/lint_plans.py plans
    uv run learning/tools/curriculum.py check --paths
    uv run learning/tools/curriculum.py sync --check
    uv run learning/tools/learn.py lint
