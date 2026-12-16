#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Check learning/curriculum.yaml (the SSOT of the topic hierarchy) and distribute it.

Usage (from the repository root):
    uv run learning/tools/curriculum.py check            # validate the SSOT
    uv run learning/tools/curriculum.py check --paths    # also require each topic's material to exist
    uv run learning/tools/curriculum.py sync             # write each repo's tree into its submodule
    uv run learning/tools/curriculum.py sync --check     # only report generated copies that are out of date

Topic ID: `{repo}/{domain}/{unit}/{topic}` (e.g. concepts/db/postgres/mvcc).
List order is the recommended learning order. `requires` lists prerequisite topic IDs (may cross repos).
A domain may have an optional `summary` (a one-line description shown in the generated domain lists).

`sync` writes only that repo's tree (without the migration-only key `former`) to:
    concepts -> concepts/knowledge/curriculum.yaml
    design   -> design/curriculum.yaml
The copies are generated files: never edit them by hand.
"""

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SSOT = ROOT / "learning" / "curriculum.yaml"
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

COPIES = {
    "concepts": ROOT / "concepts" / "knowledge" / "curriculum.yaml",
    "design": ROOT / "design" / "curriculum.yaml",
}
COPY_HEADER = (
    "# 生成物。正本はルートの learning/curriculum.yaml。手で直さない。\n"
    "# 正本を直したらルートで `just sync` を実行して書き出す。\n"
)
DROP_ON_SYNC = {"former"}

NODE_KEYS = {"slug", "title"}
DOMAIN_KEYS = NODE_KEYS | {"summary", "units"}  # 分野の summary は任意（一覧に出す説明文）
UNIT_KEYS = NODE_KEYS | {"topics"}
TOPIC_KEYS = {
    "concepts": NODE_KEYS | {"summary", "requires", "former"},
    "design": NODE_KEYS | {"summary", "requires", "former", "materials", "scale", "focus", "variants"},
}
MATERIALS = ("reading", "practice")
SCALES = ("system", "code")


def load():
    return yaml.safe_load(SSOT.read_text(encoding="utf-8"))


def iter_topics(data):
    """Yield (repo, domain, unit, topic) for every topic, in order. Assumes the shape is valid."""
    for repo, tree in data["repos"].items():
        for d in tree["domains"]:
            for u in d["units"]:
                for t in u["topics"]:
                    yield repo, d, u, t


def topic_id(repo, d, u, t):
    return f"{repo}/{d['slug']}/{u['slug']}/{t['slug']}"


def material_paths(repo, d, u, t):
    """Paths (relative to ROOT) where the topic's material should live after the reorg."""
    sub = f"{d['slug']}/{u['slug']}/{t['slug']}"
    if repo == "concepts":
        return [f"concepts/knowledge/{sub}/README.md"]
    paths = []
    if "reading" in t.get("materials", []):
        paths.append(f"design/reading/{sub}/README.md")
    if "practice" in t.get("materials", []):
        paths.append(f"design/practice/{sub}.md")
    return paths


def check_node(errors, where, node, allowed, child_key):
    if not isinstance(node, dict):
        errors.append(f"{where}: マッピングでない")
        return False
    extra = set(node) - allowed
    if extra:
        errors.append(f"{where}: 使えないキー {sorted(extra)}")
    slug = node.get("slug")
    if not isinstance(slug, str) or not SLUG.match(slug):
        errors.append(f"{where}: slug {slug!r} が英小文字ケバブケースでない")
    if not isinstance(node.get("title"), str) or not node["title"].strip():
        errors.append(f"{where}: title が無い")
    if child_key and not (isinstance(node.get(child_key), list) and node[child_key]):
        errors.append(f"{where}: `{child_key}:` の空でないリストが要る")
        return False
    return True


def str_list(value):
    return isinstance(value, list) and value and all(isinstance(v, str) and v for v in value)


def check_shape(data):
    errors = []
    if not isinstance(data, dict) or set(data) != {"repos"} or not isinstance(data["repos"], dict):
        return ["トップレベルは `repos:` だけのマッピングにする"]
    for repo, tree in data["repos"].items():
        if repo not in TOPIC_KEYS:
            errors.append(f"repos.{repo}: 未知の repo（{sorted(TOPIC_KEYS)} のどれか）")
            continue
        if not isinstance(tree, dict) or set(tree) != {"domains"} or not isinstance(tree["domains"], list):
            errors.append(f"repos.{repo}: `domains:` のリストだけを持つ")
            continue
        for d in tree["domains"]:
            dw = f"{repo}/{d.get('slug') if isinstance(d, dict) else '?'}"
            if not check_node(errors, dw, d, DOMAIN_KEYS, "units"):
                continue
            if "summary" in d and (not isinstance(d["summary"], str) or not d["summary"].strip()):
                errors.append(f"{dw}: 分野の summary は説明文の空でない文字列（任意）")
            for u in d["units"]:
                uw = f"{dw}/{u.get('slug') if isinstance(u, dict) else '?'}"
                if not check_node(errors, uw, u, UNIT_KEYS, "topics"):
                    continue
                for t in u["topics"]:
                    tw = f"{uw}/{t.get('slug') if isinstance(t, dict) else '?'}"
                    if not check_node(errors, tw, t, TOPIC_KEYS[repo], None):
                        continue
                    check_topic_values(errors, tw, repo, t)
    return errors


def check_topic_values(errors, where, repo, t):
    if not isinstance(t.get("summary"), str) or not t["summary"].strip():
        errors.append(f"{where}: summary が無い")
    if "requires" in t and not str_list(t["requires"]):
        errors.append(f"{where}: requires はトピック ID の空でないリスト")
    if repo == "concepts":
        if "former" in t and not isinstance(t["former"], str):
            errors.append(f"{where}: former は旧パスの文字列")
        return
    if "former" in t and not str_list(t["former"]):
        errors.append(f"{where}: former は旧パスの空でないリスト")
    materials = t.get("materials")
    if not str_list(materials) or set(materials) - set(MATERIALS) or len(set(materials)) != len(materials):
        errors.append(f"{where}: materials は {list(MATERIALS)} の一方か両方")
    if t.get("scale") not in SCALES:
        errors.append(f"{where}: scale は {list(SCALES)} のどれか")
    if "focus" in t and (not isinstance(t["focus"], str) or not t["focus"].strip()):
        errors.append(f"{where}: focus は部品名の文字列")
    if "variants" in t:
        if not str_list(t["variants"]) or any(not SLUG.match(v) for v in t["variants"]):
            errors.append(f"{where}: variants は英小文字ケバブケースのリスト")
        elif "reading" not in (materials or []):
            errors.append(f"{where}: variants は読み物（materials に reading）があるときだけ")


def check_graph(data, with_paths):
    errors = []
    ids, requires, design_slugs = {}, {}, {}
    for repo, d, u, t in iter_topics(data):
        tid = topic_id(repo, d, u, t)
        if tid in ids:
            errors.append(f"{tid}: ID が重複している")
        ids[tid] = (repo, d, u, t)
        requires[tid] = t.get("requires", [])
        if repo == "design":
            if t["slug"] in design_slugs:
                errors.append(f"{tid}: slug が design の中で重複している（{design_slugs[t['slug']]}）。workspace/{{slug}}/ がフラットなので design 全体で一意にする")
            design_slugs.setdefault(t["slug"], tid)
    for repo, tree in data["repos"].items():
        seen_d = set()
        for d in tree["domains"]:
            if d["slug"] in seen_d:
                errors.append(f"{repo}/{d['slug']}: 分野の slug が重複している")
            seen_d.add(d["slug"])
            seen_u = set()
            for u in d["units"]:
                if u["slug"] in seen_u:
                    errors.append(f"{repo}/{d['slug']}/{u['slug']}: 単元の slug が重複している")
                seen_u.add(u["slug"])
    for tid, reqs in requires.items():
        for r in reqs:
            if r == tid:
                errors.append(f"{tid}: requires に自分自身がある")
            elif r not in ids:
                errors.append(f"{tid}: requires の参照先 {r} が無い")
    errors += find_cycles(requires, ids)
    if with_paths:
        for tid, (repo, d, u, t) in ids.items():
            for p in material_paths(repo, d, u, t):
                if not (ROOT / p).exists():
                    errors.append(f"{tid}: 教材 {p} が無い")
    return errors


def find_cycles(requires, ids):
    errors, state = [], {}  # state: 1 = visiting, 2 = done

    def visit(node, stack):
        state[node] = 1
        stack.append(node)
        for nxt in requires.get(node, []):
            if nxt not in ids or nxt == node:
                continue
            if state.get(nxt) == 1:
                cycle = stack[stack.index(nxt):] + [nxt]
                errors.append(f"{nxt}: requires が循環している（{' -> '.join(cycle)}）")
            elif state.get(nxt) is None:
                visit(nxt, stack)
        stack.pop()
        state[node] = 2

    for node in requires:
        if state.get(node) is None:
            visit(node, [])
    return errors


def strip(obj):
    if isinstance(obj, dict):
        return {k: strip(v) for k, v in obj.items() if k not in DROP_ON_SYNC}
    if isinstance(obj, list):
        return [strip(v) for v in obj]
    return obj


def render_copy(repo, tree):
    body = yaml.safe_dump({"repo": repo, **strip(tree)}, allow_unicode=True, sort_keys=False, width=1000)
    return COPY_HEADER + body


def cmd_check(args):
    data = load()
    errors = check_shape(data)
    if not errors:
        errors = check_graph(data, args.paths)
    for e in errors:
        print(f"error: learning/curriculum.yaml: {e}")
    if not errors:
        n = sum(1 for _ in iter_topics(data))
        print(f"ok: learning/curriculum.yaml（{n} トピック）")
    return 1 if errors else 0


def cmd_sync(args):
    data = load()
    errors = check_shape(data) or check_graph(data, False)
    if errors:
        for e in errors:
            print(f"error: learning/curriculum.yaml: {e}")
        print("error: 正本に誤りがあるので書き出さない（`check` で確認する）")
        return 1
    failed = False
    for repo, path in COPIES.items():
        rel = path.relative_to(ROOT).as_posix()
        if not path.parent.is_dir():
            print(f"error: {rel}: 書き出し先のフォルダが無い（サブモジュールを取得したか）")
            failed = True
            continue
        text = render_copy(repo, data["repos"][repo])
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == text:
            continue
        if args.check:
            print(f"error: {rel}: 正本とずれている（`just sync` で書き出す）")
            failed = True
        else:
            path.write_text(text, encoding="utf-8")
            print(f"updated: {rel}")
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p_check = sub.add_parser("check", help="正本を検査する")
    p_check.add_argument("--paths", action="store_true", help="各トピックの教材が新しい位置にあるかも見る")
    p_check.set_defaults(func=cmd_check)
    p_sync = sub.add_parser("sync", help="各サブモジュールへ生成コピーを書き出す")
    p_sync.add_argument("--check", action="store_true", help="書き出さずに、ずれている生成コピーを報告する")
    p_sync.set_defaults(func=cmd_sync)
    args = parser.parse_args()
    try:
        return args.func(args)
    except (OSError, yaml.YAMLError) as e:
        print(f"error: learning/curriculum.yaml: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
