#!/usr/bin/env python3
import argparse, json
from pathlib import Path

ALLOWED={"PASS","NEEDS_REPLAN","BACKTRACK"}
REQ=[
 "solution_selected","task_contracts_valid","dag_valid","acceptance_coverage",
 "verification_topology","parallel_write_conflicts","interfaces_frozen",
 "release_blockers_explicit","role_assignments_plausible","critical_path_identified"
]
def die(s): raise SystemExit("INVALID: "+s)
p=argparse.ArgumentParser(); p.add_argument("path"); a=p.parse_args()
g=json.loads(Path(a.path).read_text(encoding="utf-8"))
if g.get("gate")!="PLANNING_GATE": die("gate must be PLANNING_GATE")
if g.get("decision") not in ALLOWED: die("bad decision")
criteria={c.get("name"):c for c in g.get("criteria",[])}
missing=[x for x in REQ if x not in criteria]
if missing: die("missing criteria: "+", ".join(missing))
if g["decision"]=="PASS":
    bad=[x for x in REQ if criteria[x].get("result")!="PASS"]
    if bad: die("PASS contains failed criteria: "+", ".join(bad))
    if g.get("blockers"): die("PASS cannot contain blockers")
    if not g.get("evidence"): die("PASS needs evidence")
print("VALID")
