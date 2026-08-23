#!/usr/bin/env python3
import argparse, json, re
from pathlib import Path

POLICY = {
  "max_execution_iterations": 6,
  "max_consecutive_no_progress": 2,
  "max_same_failure_signature_without_strategy_change": 1,
  "max_task_replans": 3,
  "max_external_rework_cycles": 3,
  "max_solution_iterations": 4
}

def slug(s):
    return re.sub(r"[^a-z0-9._-]+", "-", s.strip().lower()).strip("-") or "initiative"

p = argparse.ArgumentParser()
p.add_argument("--id", required=True)
p.add_argument("--title", required=True)
p.add_argument("--root", default=".product-factory/initiatives")
p.add_argument("--business-priority", choices=["High","Medium","Low"], default="Medium")
a = p.parse_args()

base = Path(a.root) / slug(a.id)
for d in ["gates","evidence","artifacts","runs","decisions","learning","tasks","planning","documentation","interviews"]:
    (base/d).mkdir(parents=True, exist_ok=True)

files = {
  "initiative.json": {
    "id": a.id, "title": a.title, "stage": "DISCOVER", "status": "ACTIVE",
    "business_priority": a.business_priority, "execution_mode": None, "execution_mode_history": [], "goal": None, "baseline": None,
    "target": None, "constraints": [], "assumptions": [], "evidence_gaps": []
  },
  "work-graph.json": {"initiative_id": a.id, "tasks": []},
  "decisions/decision-register.json": {"schema_version":"2.5","decisions":[],"blocking_unknowns":[],"contradictions":[]},
  "decisions/decision-graph.json": {"schema_version":"2.5","nodes":[],"edges":[]},
  "execution-policy.json": POLICY
}
for name, data in files.items():
    path = base/name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise SystemExit(f"Refusing to overwrite: {path}")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(base)
