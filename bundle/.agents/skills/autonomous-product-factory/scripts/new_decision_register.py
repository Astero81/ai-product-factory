#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("--root", default=".product-factory/decisions")
a = p.parse_args()

root = Path(a.root)
root.mkdir(parents=True, exist_ok=True)

reg = root / "decision-register.json"
graph = root / "decision-graph.json"

if reg.exists() or graph.exists():
    raise SystemExit("Decision state already exists; refusing overwrite.")

reg.write_text(json.dumps({
  "schema_version":"2.5",
  "decisions":[],
  "blocking_unknowns":[],
  "contradictions":[]
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

graph.write_text(json.dumps({
  "schema_version":"2.5",
  "nodes":[],
  "edges":[]
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print(root)
