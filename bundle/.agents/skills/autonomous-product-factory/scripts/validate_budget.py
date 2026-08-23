#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

REQUIRED_LINE_FIELDS = ["ts", "initiative_id", "task_id", "role", "model", "tokens_in", "tokens_out"]

def die(msg):
    raise SystemExit("INVALID: " + msg)

def as_nonneg_int(v):
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0

def load_budgets(path: Path) -> dict:
    try:
        b = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as e:
        die(f"budgets unreadable ({e})")
    if b.get("unit") not in ("tokens",):
        die("budgets.unit must be 'tokens'")
    for f in ("initiative_limit", "task_default_limit"):
        if not as_nonneg_int(b.get(f)):
            die(f"budgets.{f} must be non-negative int")
    if "cost_usd_limit" in b and not isinstance(b["cost_usd_limit"], (int, float)):
        die("budgets.cost_usd_limit must be number")
    if "task_limits" in b and not isinstance(b["task_limits"], dict):
        die("budgets.task_limits must be object")
    return b

def main():
    p = argparse.ArgumentParser()
    p.add_argument("ledger")
    p.add_argument("budgets")
    p.add_argument("--task", help="check a single task limit only (initiative total still reported)")
    a = p.parse_args()

    budgets = load_budgets(Path(a.budgets))
    ledger = Path(a.ledger)
    if not ledger.is_file():
        die(f"ledger not found: {ledger}")

    initiative_total = 0
    cost_total = 0.0
    per_task = {}
    for lineno, raw in enumerate(ledger.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except Exception as e:
            die(f"line {lineno}: bad json ({e})")
        for f in REQUIRED_LINE_FIELDS:
            if f not in ev:
                die(f"line {lineno}: missing {f}")
        if not as_nonneg_int(ev["tokens_in"]) or not as_nonneg_int(ev["tokens_out"]):
            die(f"line {lineno}: tokens_in/tokens_out must be non-negative ints")
        used = ev["tokens_in"] + ev["tokens_out"]
        initiative_total += used
        task = ev.get("task_id") or None
        if task:
            per_task.setdefault(task, 0)
            per_task[task] += used
        if ev.get("cost_usd") is not None:
            if not isinstance(ev["cost_usd"], (int, float)) or isinstance(ev["cost_usd"], bool):
                die(f"line {lineno}: cost_usd must be number")
            cost_total += ev["cost_usd"]

    violations = []
    if initiative_total > budgets["initiative_limit"]:
        violations.append(
            f"INITIATIVE over budget: used {initiative_total} > limit {budgets['initiative_limit']} {budgets['unit']}"
        )
    if not a.task:
        check_tasks = sorted(per_task)
    else:
        check_tasks = [a.task] if a.task in per_task else []
    for t in check_tasks:
        limit = budgets.get("task_limits", {}).get(t, budgets["task_default_limit"])
        if per_task[t] > limit:
            violations.append(f"TASK {t} over budget: used {per_task[t]} > limit {limit} {budgets['unit']}")
    if "cost_usd_limit" in budgets and cost_total > budgets["cost_usd_limit"]:
        violations.append(
            f"COST over budget: ${cost_total:.2f} > limit ${budgets['cost_usd_limit']:.2f}"
        )

    summary = (
        f"initiative={initiative_total}/{budgets['initiative_limit']}{budgets['unit']}; "
        f"tasks_checked={len(check_tasks)}; cost=${cost_total:.2f}"
    )
    if violations:
        for v in violations:
            print("OVER_BUDGET: " + v)
        print(f"BUDGET FAILED: {summary}")
        raise SystemExit(2)
    print(f"VALID BUDGET: {summary}")

if __name__ == "__main__":
    main()
