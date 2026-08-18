#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

OWNERS={"USER","AI_AUTONOMOUS","AI_DELEGATED","INFERRED"}

def die(s): raise SystemExit("INVALID: "+s)

p=argparse.ArgumentParser()
p.add_argument("register")
p.add_argument("answers")
a=p.parse_args()

rp=Path(a.register)
reg=json.loads(rp.read_text(encoding="utf-8"))
answers=json.loads(Path(a.answers).read_text(encoding="utf-8"))
if not isinstance(answers,list): die("answers file must be a list")

by_id={d["id"]:d for d in reg.setdefault("decisions",[]) if "id" in d}

for ans in answers:
    for f in ["id","selected","decision_owner"]:
        if f not in ans: die(f"answer missing {f}")
    if ans["decision_owner"] not in OWNERS: die(f"{ans['id']}: invalid owner")
    old=by_id.get(ans["id"])
    version=(old.get("version",0)+1) if old else 1
    record={
      "id":ans["id"],
      "version":version,
      "stage":ans.get("stage", old.get("stage") if old else None),
      "domain":ans.get("domain", old.get("domain") if old else None),
      "question":ans.get("question", old.get("question") if old else None),
      "selected":ans["selected"],
      "decision_owner":ans["decision_owner"],
      "status":"RESOLVED",
      "reason":ans.get("reason"),
      "confidence":ans.get("confidence","explicit" if ans["decision_owner"]=="USER" else "reasoned"),
      "evidence":ans.get("evidence",[]),
      "affects":ans.get("affects", old.get("affects",[]) if old else []),
      "previous":old.get("selected") if old else None
    }
    if old:
        reg["decisions"].append(record)
    else:
        reg["decisions"].append(record)
    by_id[ans["id"]]=record

rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"APPLIED: {len(answers)} decisions")
