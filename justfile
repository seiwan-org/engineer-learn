# 学習の階層の正本（learning/curriculum.yaml）を、各サブモジュールへ生成コピーとして書き出す
sync:
    uv run learning/tools/curriculum.py sync

# プランの検査（plans/lint_plans.py）と、正本の検査（形・前提・各トピックの教材の位置）・生成コピーが正本と一致するかの検査（learning/tools/curriculum.py）
lint:
    uv run plans/lint_plans.py plans
    uv run learning/tools/curriculum.py check --paths
    uv run learning/tools/curriculum.py sync --check
