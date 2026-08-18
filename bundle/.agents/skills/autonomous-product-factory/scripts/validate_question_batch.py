#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

LEVELS={"CRITICAL","IMPORTANT","OPTIONAL"}
STAGES={"INTAKE","DISCOVER","DEFINE","DEVELOP","DELIVERY_PLANNING"}

def die(s): raise SystemExit("INVALID: "+s)

p=argparse.ArgumentParser()
p.add_argument("path")
p.add_argument("--min", type=int, default=1)
p.add_argument("--max", type=int, default=7)
a=p.parse_args()

d=json.loads(Path(a.path).read_text(encoding="utf-8"))
qs=d.get("questions")
if not isinstance(qs,list): die("questions must be list")
if not (a.min <= len(qs) <= a.max): die(f"question count {len(qs)} outside {a.min}..{a.max}")

ids=set()
for i,q in enumerate(qs,1):
    for f in ["id","stage","domain","required_level","question","why_it_matters","options","recommendation","allow_ai_decide","allow_custom","affects","status"]:
        if f not in q: die(f"Q{i} missing {f}")
    if q["id"] in ids: die(f"duplicate id {q['id']}")
    ids.add(q["id"])
    if q["stage"] not in STAGES: die(f"{q['id']}: bad stage")
    if q["required_level"] not in LEVELS: die(f"{q['id']}: bad required_level")
    if q["status"] not in {"UNRESOLVED","RESOLVED","NOT_APPLICABLE","INVALIDATED"}: die(f"{q['id']}: bad status")
    opts=q["options"]
    if not isinstance(opts,list) or not (2 <= len(opts) <= 5): die(f"{q['id']}: need 2..5 substantive options")
    codes=set()
    for o in opts:
        for f in ["code","value","label","description","pros","cons"]:
            if f not in o: die(f"{q['id']}: option missing {f}")
        if o["code"] in codes: die(f"{q['id']}: duplicate option code")
        codes.add(o["code"])
    rec=q["recommendation"]
    if not isinstance(rec,dict) or "option" not in rec or "reason" not in rec: die(f"{q['id']}: bad recommendation")
    if rec["option"] not in codes: die(f"{q['id']}: recommendation must reference substantive option")
    if not isinstance(q["affects"],list): die(f"{q['id']}: affects must be list")
print(f"VALID: {len(qs)} questions")
