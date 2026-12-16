#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Learning records under learning/: create, summarize, suggest the next topic, and check.

Usage (from the repository root):
    uv run learning/tools/learn.py start {topic-id}   # create the record folder (and the learner profile)
    uv run learning/tools/learn.py status [--all]     # progress by domain and the learner's records
    uv run learning/tools/learn.py next               # what to study next, with reasons
    uv run learning/tools/learn.py due [--days N]     # reviews due today (or within N days)
    uv run learning/tools/learn.py review 3.5/5       # next_review and whether level may rise (△ counts 0.5)
    uv run learning/tools/learn.py lint               # check every record

Common options: --learner NAME (default: `git config user.name` in lowercase kebab-case),
--date YYYY-MM-DD (default: today), --json (machine-readable output for agents).

Only the frontmatter of the records and the date headings under `## テスト` are read. The format is defined in learning/AGENTS.md.
The topic hierarchy (order and `requires`) comes from learning/curriculum.yaml via curriculum.py.
"""

import argparse
import datetime as dt
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

from curriculum import ROOT, SLUG, check_graph, check_shape, iter_topics, load, topic_id

LEARNING = ROOT / "learning"
TOPICS_DIR = LEARNING / "topics"
LEARNERS_DIR = LEARNING / "learners"

RECORD_KEYS = ("learner", "topic", "level", "read", "read_completed", "last_studied", "last_score", "next_review")
PROFILE_KEYS = ("learner", "focus")
README_KEYS = ("authors", "created", "updated")
RECORD_SECTIONS = ("## 学習ログ", "## テスト", "## AI 講評")
README_SECTIONS = ("## 問題集", "## よくあるつまずき")
LEVELS = {0: "未着手", 1: "読んだ", 2: "説明できた", 3: "応用できた"}
CHAPTER = re.compile(r"^\d{2}-.+\.md$")
# 正答数は 0.5 刻み（○=1・△=0.5・×=0）。例: "3.5/5"
SCORE = re.compile(r"^(\d+(?:\.5)?)/(\d+)$")
TEST_HEADING = re.compile(r"^### (\d{4}-\d{2}-\d{2})", re.M)
IGNORED_FILES = {".DS_Store", "Thumbs.db", "desktop.ini"}

# 復習間隔: テストの正答率がこの値以上なら、この日数後に復習する（上から順に判定）
REVIEW_INTERVALS = ((1.0, 21), (0.6, 7), (0.0, 2))
# この正答率未満なら level を上げない
LEVEL_UP_MIN_RATIO = 0.6
# next で各区分に出す件数
NEXT_LIMIT = 3


# ---------- curriculum ----------


class Topic:
    def __init__(self, repo, d, u, t, prev):
        self.id = topic_id(repo, d, u, t)
        self.repo, self.slug, self.title = repo, t["slug"], t["title"]
        self.domain, self.unit = f"{repo}/{d['slug']}", f"{repo}/{d['slug']}/{u['slug']}"
        self.domain_title, self.unit_title = d["title"], u["title"]
        self.requires = list(t.get("requires", []))
        self.prev = prev  # 同じ単元の直前のトピック（暗黙の前提）
        self.materials = list(t.get("materials", []))
        self.sub = f"{d['slug']}/{u['slug']}/{t['slug']}"

    def material_links(self):
        """Material paths relative to ROOT."""
        if self.repo == "concepts":
            return [f"concepts/knowledge/{self.sub}/README.md"]
        links = []
        if "reading" in self.materials:
            links.append(f"design/reading/{self.sub}/README.md")
        if "practice" in self.materials:
            links.append(f"design/practice/{self.sub}.md")
        return links

    def chapters(self):
        """File names that count as 'all chapters read' (level 1)."""
        if self.repo == "concepts":
            folder = ROOT / "concepts" / "knowledge" / self.sub
            return sorted(p.name for p in folder.glob("*.md") if CHAPTER.match(p.name)) if folder.is_dir() else []
        if "reading" in self.materials:
            return ["01-design.md"]
        return [f"{self.slug}.md"]  # お題だけのトピックはお題ファイルを読めば level 1


def load_topics():
    data = load()
    errors = check_shape(data) or check_graph(data, False)
    if errors:
        raise SystemExit("error: learning/curriculum.yaml に誤りがある（`just lint` で確認する）")
    topics, prev = {}, {}
    for repo, d, u, t in iter_topics(data):
        unit_key = (repo, d["slug"], u["slug"])
        topic = Topic(repo, d, u, t, prev.get(unit_key))
        topics[topic.id] = topic
        prev[unit_key] = topic.id
    domains = {f"{r}/{d['slug']}": d["title"] for r, tree in data["repos"].items() for d in tree["domains"]}
    units = {
        f"{r}/{d['slug']}/{u['slug']}": u["title"]
        for r, tree in data["repos"].items()
        for d in tree["domains"]
        for u in d["units"]
    }
    return topics, domains, units


# ---------- files ----------


def split_frontmatter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError("frontmatter（先頭の `---`）が無い")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise ValueError("frontmatter の終わりの `---` が無い")
    meta = yaml.safe_load(text[4:end]) or {}
    if not isinstance(meta, dict):
        raise ValueError("frontmatter がマッピングでない")
    return meta, text[end + 5 :]


def as_date(value):
    if isinstance(value, dt.datetime):
        return None
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str):
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            return None
    return None


def rel(path):
    return path.relative_to(ROOT).as_posix()


def record_files():
    if not TOPICS_DIR.is_dir():
        return []
    return sorted(TOPICS_DIR.glob("*/*/*/*/learners/*.md"))


def last_test_date(body):
    """Date of the newest `### YYYY-MM-DD` heading in the `## テスト` section, or None."""
    m = re.search(r"^## テスト\s*$(.*?)(?=^## |\Z)", body, re.M | re.S)
    dates = [as_date(d) for d in TEST_HEADING.findall(m.group(1))] if m else []
    dates = [d for d in dates if d]
    return max(dates) if dates else None


def load_records(learner=None):
    """Return {learner: {topic_id: meta}} for records that parse. Errors are reported by `lint`.

    meta also gets `_last_test` (the newest test date in the body's `## テスト`, or None).
    """
    out = {}
    for path in record_files():
        if learner and path.stem != learner:
            continue
        try:
            meta, body = split_frontmatter(path)
        except (ValueError, yaml.YAMLError):
            continue
        meta["_last_test"] = last_test_date(body)
        tid = path.parent.parent.relative_to(TOPICS_DIR).as_posix()
        out.setdefault(path.stem, {})[tid] = meta
    return out


def git_user_name():
    try:
        name = subprocess.run(
            ["git", "config", "user.name"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        raise SystemExit("error: `git config user.name` が取れない。--learner で指定する")
    if not name:
        raise SystemExit("error: `git config user.name` が空。--learner で指定する")
    return name


def default_learner():
    name = git_user_name()
    learner = re.sub(r"[\s_]+", "-", name.lower())
    if not SLUG.match(learner):
        raise SystemExit(f"error: user.name {name!r} から学習者名を作れない（英数字とハイフンだけ）。--learner で指定する")
    return learner


def level_of(meta):
    lv = meta.get("level") if meta else 0
    return lv if isinstance(lv, int) and not isinstance(lv, bool) else 0


def read_of(meta):
    r = meta.get("read") if meta else None
    return [x for x in r if isinstance(x, str)] if isinstance(r, list) else []


def parse_score(score):
    """Return (correct, total) for `正答数/問題数` (correct in 0.5 steps), or None if malformed."""
    m = SCORE.match(score) if isinstance(score, str) else None
    if not m:
        return None
    correct, total = float(m.group(1)), int(m.group(2))
    return (correct, total) if 0 < total and correct <= total else None


def score_text(meta):
    s = meta.get("last_score") if meta else None
    return s if parse_score(s) else ""


def tested_after_reading(meta):
    """True if the newest test is on or after the day all chapters were read (read_completed).

    Without read_completed (older records) a score alone counts as tested.
    """
    if not score_text(meta):
        return False
    done, tested = as_date(meta.get("read_completed")), meta.get("_last_test")
    if not done:
        return True
    return bool(tested and tested >= done)


def date_text(value):
    d = as_date(value)
    return d.isoformat() if d else ""


# ---------- start ----------


def cmd_start(args):
    topics, _, _ = load_topics()
    tid = args.topic.strip("/")
    if tid not in topics:
        close = difflib.get_close_matches(tid, list(topics), n=3, cutoff=0.5)
        hint = f"（近いもの: {', '.join(close)}）" if close else ""
        print(f"error: {tid}: 正本 learning/curriculum.yaml に無いトピック{hint}")
        return 1
    t, learner, today = topics[tid], args.learner, args.date.isoformat()
    author = args.author or learner  # 共有物の authors は git config user.name（共通ベースライン 3）
    if not re.match(r"^[\w][\w .-]*$", author):
        author = json.dumps(author, ensure_ascii=False)
    folder = TOPICS_DIR / tid
    created = []

    readme = folder / "README.md"
    if not readme.exists():
        up = "../" * (len(Path(tid).parts) + 2)  # topics/{repo}/{分野}/{単元}/{トピック}/ → ルート
        links = "・".join(f"[{p}]({up}{p})" for p in t.material_links())
        readme.parent.mkdir(parents=True, exist_ok=True)
        readme.write_text(
            f"---\nauthors: [{author}]\ncreated: {today}\nupdated: {today}\n---\n\n"
            f"# {t.title} — 学習記録\n\n"
            f"トピック `{tid}` の、学習者に共通の記録。教材: {links}\n\n"
            "## 問題集\n\n## よくあるつまずき\n",
            encoding="utf-8",
        )
        created.append(readme)

    record = folder / "learners" / f"{learner}.md"
    if not record.exists():
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(
            f"---\nlearner: {learner}\ntopic: {tid}\nlevel: 0\nread: []\nread_completed:\nlast_studied: {today}\n"
            "last_score:\nnext_review:\n---\n\n"
            f"# {t.title} — {learner}\n\n## 学習ログ\n\n## テスト\n\n## AI 講評\n",
            encoding="utf-8",
        )
        created.append(record)

    profile = LEARNERS_DIR / f"{learner}.md"
    if not profile.exists():
        profile.parent.mkdir(parents=True, exist_ok=True)
        profile.write_text(
            f"---\nlearner: {learner}\nfocus: []\n---\n\n# {learner}\n\n## 目標\n",
            encoding="utf-8",
        )
        created.append(profile)

    if args.json:
        print(json.dumps({"topic": tid, "record": rel(record), "created": [rel(p) for p in created]}, ensure_ascii=False))
    else:
        for p in created:
            print(f"created: {rel(p)}")
        if record not in created:
            print(f"exists: {rel(record)}")
    return 0


# ---------- status ----------


def record_row(tid, meta, topics):
    t = topics.get(tid)
    chapters = t.chapters() if t else []
    read = [r for r in read_of(meta) if r in chapters]
    return {
        "topic": tid,
        "title": t.title if t else "（正本に無い）",
        "level": level_of(meta),
        "read": f"{len(read)}/{len(chapters)}",
        "unread": [c for c in chapters if c not in read],
        "read_completed": date_text(meta.get("read_completed")),
        "last_studied": date_text(meta.get("last_studied")),
        "last_score": score_text(meta),
        "next_review": date_text(meta.get("next_review")),
    }


def summarize(topics, domains, recs):
    rows = []
    for dom, title in domains.items():
        ids = [t.id for t in topics.values() if t.domain == dom]
        levels = [level_of(recs.get(i)) for i in ids]
        rows.append({
            "domain": dom,
            "title": title,
            "topics": len(ids),
            "started": sum(1 for i in ids if i in recs),
            "level1": sum(1 for lv in levels if lv >= 1),
            "level2": sum(1 for lv in levels if lv >= 2),
            "level3": sum(1 for lv in levels if lv >= 3),
        })
    return rows


def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(lines)


def cmd_status(args):
    topics, domains, _ = load_topics()
    all_recs = load_records()
    learners = sorted(all_recs) if args.all else [args.learner]
    out = []
    for learner in learners:
        recs = all_recs.get(learner, {})
        order = {tid: n for n, tid in enumerate(topics)}
        ids = sorted(recs, key=lambda i: (order.get(i, len(order)), i))
        out.append({
            "learner": learner,
            "date": args.date.isoformat(),
            "domains": summarize(topics, domains, recs),
            "records": [record_row(i, recs[i], topics) for i in ids],
        })
    if args.json:
        print(json.dumps(out if args.all else out[0], ensure_ascii=False, indent=1))
        return 0
    if not out:
        print("記録が1件も無い（`learn.py start {topic}` で始める）")
    for s in out:
        print(f"# {s['learner']}（{s['date']}）\n")
        print("## 分野ごとの進み具合\n")
        print(table(
            ["分野", "トピック数", "記録あり", "読んだ(1+)", "説明できた(2+)", "応用できた(3)"],
            [[f"{d['title']}（{d['domain']}）", d["topics"], d["started"], d["level1"], d["level2"], d["level3"]]
             for d in s["domains"]],
        ))
        print("\n## 記録のあるトピック\n")
        if not s["records"]:
            print("（まだ無い。`just next` で候補を出し、`learn.py start {topic}` で始める）\n")
            continue
        print(table(
            ["トピック", "level", "読んだ章", "最後に学習", "最後のテスト", "次の復習"],
            [[f"{r['title']}（{r['topic']}）", f"{r['level']} {LEVELS.get(r['level'], '?')}", r["read"],
              r["last_studied"], r["last_score"] or "-", r["next_review"] or "-"] for r in s["records"]],
        ))
        print()
    return 0


# ---------- due ----------


def due_items(recs, topics, today, days=0):
    limit = today + dt.timedelta(days=days)
    items = []
    for tid, meta in recs.items():
        d = as_date(meta.get("next_review"))
        if d and d <= limit:
            t = topics.get(tid)
            items.append({
                "topic": tid,
                "title": t.title if t else "（正本に無い）",
                "next_review": d.isoformat(),
                "overdue_days": (today - d).days,
                "last_score": score_text(meta),
                "level": level_of(meta),
            })
    return sorted(items, key=lambda x: (x["next_review"], x["topic"]))


def cmd_due(args):
    topics, _, _ = load_topics()
    recs = load_records(args.learner).get(args.learner, {})
    items = due_items(recs, topics, args.date, args.days)
    if args.json:
        print(json.dumps({"learner": args.learner, "date": args.date.isoformat(), "days": args.days, "due": items},
                         ensure_ascii=False, indent=1))
        return 0
    span = "今日まで" if args.days == 0 else f"{args.days} 日後まで"
    print(f"# {args.learner} の復習（{args.date.isoformat()}・{span}）\n")
    if not items:
        print("期限の来た復習は無い")
        return 0
    print(table(
        ["トピック", "期限", "超過", "最後のテスト", "level"],
        [[f"{i['title']}（{i['topic']}）", i["next_review"],
          f"{i['overdue_days']} 日" if i["overdue_days"] >= 0 else f"あと {-i['overdue_days']} 日",
          i["last_score"] or "-", i["level"]] for i in items],
    ))
    return 0


# ---------- next ----------


def focus_rank(t, focus):
    for n, f in enumerate(focus):
        if t.id.startswith(f + "/"):
            return n
    return len(focus)


def suggest(topics, recs, focus, today, limit=NEXT_LIMIT):
    def lv(tid):
        return level_of(recs.get(tid))

    groups = []

    def retest(tid):  # 全章を読み終えたあとのテストが無い → 復習ではなく「テストしていない」に出す
        meta = recs.get(tid)
        return bool(meta) and lv(tid) == 1 and not tested_after_reading(meta)

    overdue = [i for i in due_items(recs, topics, today) if i["topic"] in topics and not retest(i["topic"])]
    groups.append(("review", "復習の期限が来ている", [
        {"topic": i["topic"], "title": i["title"],
         "reason": f"復習期限 {i['next_review']}（{i['overdue_days']} 日超過）。前回のテスト {i['last_score'] or '-'}"}
        for i in overdue[:limit]]))

    reading, untested, practice, new = [], [], [], []
    for tid, t in topics.items():
        meta = recs.get(tid)
        chapters = t.chapters()
        read = [r for r in read_of(meta) if r in chapters]
        if meta and read and len(read) < len(chapters):
            unread = [c for c in chapters if c not in read]
            reading.append({"topic": tid, "title": t.title,
                            "reason": f"{len(read)}/{len(chapters)} 章を読んだ。続きは {unread[0]}"})
        elif retest(tid):
            if score_text(meta):
                why = (f"全章を読み終えた（{date_text(meta.get('read_completed'))}）あとのテストが無い。"
                       f"前回のテスト {score_text(meta)} は読みかけの途中のもの")
            else:
                why = "読み終えたがテストをしていない"
            untested.append({"topic": tid, "title": t.title, "reason": why})
        elif meta and lv(tid) == 2 and t.repo == "design" and "practice" in t.materials:
            practice.append({"topic": tid, "title": t.title,
                             "reason": f"説明はできた（テスト {score_text(meta) or '-'}）。お題に回答していない"})
        elif lv(tid) == 0 and not read:
            pre = [r for r in t.requires] + ([t.prev] if t.prev and t.prev not in t.requires else [])
            missing = [r for r in pre if lv(r) < 1]
            if missing:
                continue
            if t.requires:
                why = f"前提 {', '.join(t.requires)} を読んだ"
            elif t.prev:
                why = f"同じ単元の前のトピック {t.prev} を読んだ"
            else:
                why = "前提の無い、単元の最初のトピック"
            rank = focus_rank(t, focus)
            if rank < len(focus):
                why += f"。重点 {focus[rank]} の中"
            new.append((rank, {"topic": tid, "title": t.title, "reason": why}))

    groups.append(("reading", "読みかけ", reading[:limit]))
    groups.append(("test", "読んだがテストしていない", untested[:limit]))
    groups.append(("practice", "design のお題に回答していない（level 2）", practice[:limit]))
    new.sort(key=lambda x: x[0])  # 安定ソート: 重点の順 → 正本の並び順
    groups.append(("new", "前提を満たした未着手のトピック", [x for _, x in new[:limit]]))
    return [{"kind": k, "label": label, "items": items} for k, label, items in groups]


def read_focus(learner):
    path = LEARNERS_DIR / f"{learner}.md"
    if not path.exists():
        return []
    try:
        meta, _ = split_frontmatter(path)
    except (ValueError, yaml.YAMLError):
        return []
    focus = meta.get("focus")
    return [f.strip("/") for f in focus if isinstance(f, str)] if isinstance(focus, list) else []


def cmd_next(args):
    topics, _, _ = load_topics()
    recs = load_records(args.learner).get(args.learner, {})
    focus = read_focus(args.learner)
    groups = suggest(topics, recs, focus, args.date, args.limit)
    if args.json:
        print(json.dumps({"learner": args.learner, "date": args.date.isoformat(), "focus": focus, "groups": groups},
                         ensure_ascii=False, indent=1))
        return 0
    print(f"# {args.learner} の次の題材（{args.date.isoformat()}）\n")
    if focus:
        print(f"重点: {', '.join(focus)}\n")
    n = 0
    for g in groups:
        if not g["items"]:
            continue
        print(f"## {g['label']}\n")
        for i in g["items"]:
            n += 1
            print(f"{n}. {i['title']}（`{i['topic']}`）— {i['reason']}")
        print()
    if n == 0:
        print("候補が無い（すべて学習済みか、前提が満たせない）")
    return 0


# ---------- review ----------


def review_for(score, today):
    parsed = parse_score(score)
    if not parsed:
        raise ValueError(f"点数 {score!r} は `正答数/問題数`（例: 4/5。△ を 0.5 と数えて 3.5/5）で書く")
    ratio = parsed[0] / parsed[1]
    days = next(d for r, d in REVIEW_INTERVALS if ratio >= r)
    return {
        "score": score,
        "ratio": round(ratio, 3),
        "days": days,
        "next_review": (today + dt.timedelta(days=days)).isoformat(),
        "level_up": ratio >= LEVEL_UP_MIN_RATIO,
    }


def cmd_review(args):
    try:
        r = review_for(args.score, args.date)
    except ValueError as e:
        print(f"error: {e}")
        return 1
    if args.json:
        print(json.dumps(r, ensure_ascii=False))
    else:
        up = "level を上げてよい" if r["level_up"] else f"level は上げない（正答率 {LEVEL_UP_MIN_RATIO:.0%} 未満）"
        print(f"next_review: {r['next_review']}（{r['days']} 日後・正答率 {r['ratio']:.0%}）。{up}")
    return 0


# ---------- lint ----------


def check_sections(body, sections):
    pos, missing = -1, []
    for s in sections:
        m = re.search(rf"^{re.escape(s)}\s*$", body, re.M)
        if not m:
            missing.append(s)
        elif m.start() < pos:
            return f"節の順序が違う（{' → '.join(sections)}）"
        else:
            pos = m.start()
    return f"節 {', '.join(missing)} が無い" if missing else None


def lint_profile(path, domains, units, errors):
    where = rel(path)
    try:
        meta, _ = split_frontmatter(path)
    except (ValueError, yaml.YAMLError) as e:
        errors.append(f"{where}: {e}")
        return
    keys = set(meta)
    if keys != set(PROFILE_KEYS):
        errors.append(f"{where}: frontmatter のキーは {list(PROFILE_KEYS)}（過不足: {sorted(keys ^ set(PROFILE_KEYS))}）")
    if not SLUG.match(path.stem):
        errors.append(f"{where}: ファイル名は英小文字・数字・ハイフンだけ")
    if meta.get("learner") != path.stem:
        errors.append(f"{where}: learner {meta.get('learner')!r} がファイル名 {path.stem!r} と違う")
    focus = meta.get("focus")
    if not isinstance(focus, list) or not all(isinstance(f, str) for f in focus):
        errors.append(f"{where}: focus は分野・単元 ID（例: concepts/db、concepts/db/postgres）のリスト")
    else:
        for f in focus:
            if f not in domains and f not in units:
                errors.append(f"{where}: focus の {f!r} が正本の分野・単元に無い")


def lint_readme(path, errors):
    where = rel(path)
    try:
        meta, body = split_frontmatter(path)
    except (ValueError, yaml.YAMLError) as e:
        errors.append(f"{where}: {e}")
        return
    if set(meta) != set(README_KEYS):
        errors.append(f"{where}: frontmatter のキーは {list(README_KEYS)}")
    a = meta.get("authors")
    if not (isinstance(a, list) and a and all(isinstance(x, str) and x for x in a)):
        errors.append(f"{where}: authors は名前のリスト")
    for k in ("created", "updated"):
        if not as_date(meta.get(k)):
            errors.append(f"{where}: {k} は YYYY-MM-DD")
    problem = check_sections(body, README_SECTIONS)
    if problem:
        errors.append(f"{where}: {problem}")


def lint_record(path, tid, topics, errors, warnings):
    where = rel(path)
    try:
        meta, body = split_frontmatter(path)
    except (ValueError, yaml.YAMLError) as e:
        errors.append(f"{where}: {e}")
        return
    keys = set(meta)
    if keys != set(RECORD_KEYS):
        errors.append(f"{where}: frontmatter のキーは {list(RECORD_KEYS)}（過不足: {sorted(keys ^ set(RECORD_KEYS))}）")
    if not SLUG.match(path.stem):
        errors.append(f"{where}: ファイル名は英小文字・数字・ハイフンだけ")
    if meta.get("learner") != path.stem:
        errors.append(f"{where}: learner {meta.get('learner')!r} がファイル名 {path.stem!r} と違う")
    if meta.get("topic") != tid:
        errors.append(f"{where}: topic {meta.get('topic')!r} がフォルダのパス {tid!r} と違う")
    lv = meta.get("level")
    if not isinstance(lv, int) or isinstance(lv, bool) or lv not in LEVELS:
        errors.append(f"{where}: level は 0〜3 の整数")
    read = meta.get("read")
    if not isinstance(read, list) or not all(isinstance(r, str) for r in read):
        errors.append(f"{where}: read はファイル名の文字列のリスト（例: [\"01-basics.md\"]。数値の 01 は不可）")
        read = []
    elif len(set(read)) != len(read):
        errors.append(f"{where}: read に重複がある")
    t = topics.get(tid)
    if t:
        chapters = t.chapters()
        stray = [r for r in read if r not in chapters]
        if stray and chapters:
            warnings.append(f"{where}: read の {stray} が教材の章（{chapters}）に無い（改名されたか）")
        if lv == 0 and chapters and set(chapters) <= set(read):
            warnings.append(f"{where}: 全章を読んでいるのに level 0（1 に上げ忘れか）")
    done = meta.get("read_completed")
    if done not in (None, "") and not as_date(done):
        errors.append(f"{where}: read_completed は空か YYYY-MM-DD")
    elif t and t.chapters():
        all_read = isinstance(read, list) and set(t.chapters()) <= set(read)
        if all_read and done in (None, ""):
            warnings.append(f"{where}: 全章を読んでいるのに read_completed が空（読み終えた日を書き忘れたか）")
        elif not all_read and done not in (None, ""):
            warnings.append(f"{where}: read_completed があるのに未読の章がある（章が増えたなら、読み終えたときに日付を更新する）")
    if not as_date(meta.get("last_studied")):
        errors.append(f"{where}: last_studied は YYYY-MM-DD")
    score = meta.get("last_score")
    if score not in (None, "") and not parse_score(score):
        errors.append(f"{where}: last_score は空か `正答数/問題数`（正答数は 0.5 刻み。例: \"4/5\"・\"3.5/5\"）")
    nr = meta.get("next_review")
    if nr not in (None, "") and not as_date(nr):
        errors.append(f"{where}: next_review は空か YYYY-MM-DD")
    problem = check_sections(body, RECORD_SECTIONS)
    if problem:
        errors.append(f"{where}: {problem}")
    if not (LEARNERS_DIR / f"{path.stem}.md").exists():
        warnings.append(f"{where}: 学習者のプロフィール learning/learners/{path.stem}.md が無い")


def cmd_lint(args):
    topics, domains, units = load_topics()
    errors, warnings = [], []
    if LEARNERS_DIR.is_dir():
        for path in sorted(LEARNERS_DIR.iterdir()):
            if path.name in IGNORED_FILES:
                continue
            if path.is_file() and path.suffix == ".md":
                lint_profile(path, domains, units, errors)
            else:
                errors.append(f"{rel(path)}: learning/learners/ には {{学習者}}.md だけを置く")
    if TOPICS_DIR.is_dir():
        topic_dirs = set()
        for path in sorted(TOPICS_DIR.rglob("*")):
            if path.name in IGNORED_FILES or path.is_dir():
                continue
            parts = path.relative_to(TOPICS_DIR).parts
            if len(parts) == 5 and parts[4] == "README.md":
                topic_dirs.add("/".join(parts[:4]))
            elif len(parts) == 6 and parts[4] == "learners" and parts[5].endswith(".md"):
                topic_dirs.add("/".join(parts[:4]))
            else:
                errors.append(f"{rel(path)}: 置けない場所（topics/{{repo}}/{{分野}}/{{単元}}/{{トピック}}/README.md か learners/{{学習者}}.md だけ）")
        for tid in sorted(topic_dirs):
            folder = TOPICS_DIR / tid
            if tid not in topics:
                errors.append(f"{rel(folder)}: 正本に無いトピックの記録（孤立）。正本で改名・移動したなら記録フォルダも新しい ID の位置へ git mv する")
            readme = folder / "README.md"
            if readme.exists():
                lint_readme(readme, errors)
            else:
                errors.append(f"{rel(folder)}: トピック共通の README.md が無い")
            for rec in sorted((folder / "learners").glob("*.md")):
                lint_record(rec, tid, topics, errors, warnings)
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    n = len(record_files())
    print(f"learn lint: {n} record(s), {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


# ---------- main ----------


def parse_date(s):
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{s!r} は YYYY-MM-DD でない")


def main():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--learner", help="学習者名（既定: git config user.name の小文字）")
    common.add_argument("--date", type=parse_date, default=dt.date.today(), help="今日の日付（既定: 今日）")
    common.add_argument("--json", action="store_true", help="AI 向けの JSON で出す")

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("start", parents=[common], help="トピックの記録フォルダを作る")
    p.add_argument("topic", help="トピック ID（例: concepts/db/postgres/mvcc）")
    p.set_defaults(func=cmd_start)
    p = sub.add_parser("status", parents=[common], help="現状（分野ごとの進み具合と記録の一覧）")
    p.add_argument("--all", action="store_true", help="全学習者の分を出す")
    p.set_defaults(func=cmd_status)
    p = sub.add_parser("next", parents=[common], help="次の題材の候補を理由付きで出す")
    p.add_argument("--limit", type=int, default=NEXT_LIMIT, help=f"区分ごとの件数（既定: {NEXT_LIMIT}）")
    p.set_defaults(func=cmd_next)
    p = sub.add_parser("due", parents=[common], help="復習の期限が来たトピック")
    p.add_argument("--days", type=int, default=0, help="N 日後までに期限が来るものも出す")
    p.set_defaults(func=cmd_due)
    p = sub.add_parser("review", parents=[common], help="テストの点数から next_review と level を上げてよいかを出す")
    p.add_argument("score", help="正答数/問題数（例: 4/5。△ は 0.5 として 3.5/5）")
    p.set_defaults(func=cmd_review)
    p = sub.add_parser("lint", parents=[common], help="記録の形を検査する")
    p.set_defaults(func=cmd_lint)

    args = parser.parse_args()
    args.author = None
    if args.command not in ("review", "lint") and not args.learner:
        args.learner = default_learner()
        args.author = git_user_name()
    if args.learner and not SLUG.match(args.learner):
        print(f"error: 学習者名 {args.learner!r} は英小文字・数字・ハイフンだけ")
        return 1
    try:
        return args.func(args)
    except (OSError, yaml.YAMLError) as e:
        print(f"error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
