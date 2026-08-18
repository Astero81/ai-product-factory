#!/usr/bin/env python3
import argparse, json
from pathlib import Path
DEC={"PASS","FAIL","NEEDS_EVIDENCE"}
def die(s): raise SystemExit("INVALID: "+s)
p=argparse.ArgumentParser(); p.add_argument("path"); a=p.parse_args()
g=json.loads(Path(a.path).read_text(encoding="utf-8"))
for f in ["gate","decision","evaluated_by","evidence","criteria","blockers","residual_risks","confidence"]:
    if f not in g: die("missing "+f)
if g["decision"] not in DEC: die("bad decision")
if g["decision"]=="PASS":
    if not g["evidence"]: die("PASS needs evidence")
    if g["blockers"]: die("PASS cannot have blockers")
    if not g["criteria"]: die("PASS needs criteria")
    if any(c.get("result")!="PASS" for c in g["criteria"]): die("non-PASS criterion")
print("VALID")
