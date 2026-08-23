#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

def die(msg):
    raise SystemExit("INVALID: " + msg)

def issue_payload(t: dict, label_prefix: str) -> dict:
    tid = t.get("id")
    if not tid:
        die("task without id")
    title = f"[{tid}] {t.get('title', 'untitled task')}"
    lines = []
    if t.get("role"):
        lines += [f"**Role:** {t['role']}", ""]
    scope = t.get("scope") or []
    if scope:
        lines.append("**Scope:**")
        lines += [f"- `{s}`" for s in scope]
        lines.append("")
    oos = t.get("out_of_scope") or []
    if oos:
        lines.append("**Out of scope:**")
        lines += [f"- {s}" for s in oos]
        lines.append("")
    deps = t.get("dependencies") or []
    if deps:
        lines.append(f"**Depends on:** {', '.join(deps)}")
        lines.append("")
    ac = t.get("acceptance_criteria") or []
    if ac:
        lines.append("**Acceptance criteria:**")
        lines += [f"- [ ] {c}" for c in ac]
        lines.append("")
    ver = t.get("verification") or []
    if ver:
        lines.append("**Verification:**")
        lines += [f"- {v}" for v in ver]
        lines.append("")
    lines.append(f"<!-- apf-task: {tid} -->")
    labels = [label_prefix]
    if t.get("delivery_priority"):
        labels.append(f"{label_prefix}:priority-{str(t['delivery_priority']).lower()}")
    if t.get("role"):
        labels.append(f"{label_prefix}:role-{t['role']}")
    if t.get("release_blocker"):
        labels.append(f"{label_prefix}:release-blocker")
    return {"title": title, "body": "\n".join(lines).rstrip() + "\n", "labels": labels}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("work_graph")
    p.add_argument("--out", help="write NDJSON here instead of stdout")
    p.add_argument("--only-release-blockers", action="store_true")
    p.add_argument("--label-prefix", default="apf")
    a = p.parse_args()

    try:
        g = json.loads(Path(a.work_graph).read_text(encoding="utf-8-sig"))
    except Exception as e:
        die(f"work graph unreadable ({e})")
    tasks = g.get("tasks")
    if not isinstance(tasks, list):
        die("tasks must be list")

    selected = [
        t for t in tasks
        if not a.only_release_blockers or t.get("release_blocker")
    ]
    payloads = [issue_payload(t, a.label_prefix) for t in selected]
    ndjson = "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in payloads)
    if a.out:
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(ndjson, encoding="utf-8")
        print(f"EXPORTED: {len(payloads)} issues -> {out}")
    else:
        print(ndjson, end="")

if __name__ == "__main__":
    main()
