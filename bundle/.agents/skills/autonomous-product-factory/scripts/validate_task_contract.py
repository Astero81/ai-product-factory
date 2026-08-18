#!/usr/bin/env python3
import argparse, json
from pathlib import Path

REQ = {"id","title","stage","status","role","delivery_priority","risk","dependencies","inputs","acceptance_criteria","verification","artifacts"}
PRIO = {"Critical","High","Normal","Low"}
STATUS = {"PROPOSED","READY","ASSIGNED","RUNNING","SUBMITTED","VERIFYING","PASSED","DONE","FAILED","REWORK","BLOCKED"}
RISK = {"Low","Medium","High","Critical"}

def fail(s): raise SystemExit("INVALID: "+s)
p=argparse.ArgumentParser(); p.add_argument("path"); a=p.parse_args()
d=json.loads(Path(a.path).read_text(encoding="utf-8"))
missing=sorted(REQ-set(d))
if missing: fail("missing fields: "+", ".join(missing))
if d["delivery_priority"] not in PRIO: fail("bad priority")
if d["status"] not in STATUS: fail("bad status")
if d["risk"] not in RISK: fail("bad risk")
for f in ["dependencies","inputs","acceptance_criteria","verification","artifacts"]:
    if not isinstance(d[f], list): fail(f"{f} must be list")
if not d["acceptance_criteria"]: fail("acceptance criteria empty")
if not d["verification"]: fail("verification empty")
if d["risk"] in {"High","Critical"} and not d.get("review_role"):
    fail("High/Critical task requires review_role")
print("VALID")
