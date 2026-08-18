#!/usr/bin/env python3
from __future__ import annotations
import argparse,json
from pathlib import Path

ALLOWED={"PASS","NEEDS_QUESTIONS","CONTRADICTION","BLOCKED"}
def die(s): raise SystemExit("INVALID: "+s)

p=argparse.ArgumentParser(); p.add_argument("path"); a=p.parse_args()
g=json.loads(Path(a.path).read_text(encoding="utf-8"))
for f in ["gate","decision","stage","coverage","requirements_auditor","blocking_unknowns","contradictions","evidence"]:
    if f not in g: die("missing "+f)
if g["gate"]!="INTERVIEW_GATE": die("bad gate")
if g["decision"] not in ALLOWED: die("bad decision")
if g["decision"]=="PASS":
    c=g["coverage"]
    if c.get("critical_pct")!=100: die("critical coverage must be 100")
    if c.get("important_pct")!=100: die("important coverage must be 100")
    if g["requirements_auditor"]!="PASS": die("auditor must PASS")
    if g["blocking_unknowns"]: die("blocking unknowns remain")
    if g["contradictions"]: die("contradictions remain")
    if not g["evidence"]: die("PASS needs evidence")
print("VALID")
