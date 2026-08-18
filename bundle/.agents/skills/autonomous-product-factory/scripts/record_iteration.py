#!/usr/bin/env python3
import argparse, json
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument("--trace",required=True); p.add_argument("--task-id",required=True)
p.add_argument("--strategy",required=True); p.add_argument("--hypothesis",required=True)
p.add_argument("--planned-step",required=True); p.add_argument("--observation",required=True)
p.add_argument("--evaluation",choices=["PROGRESS","NO_PROGRESS","REGRESSION","ACCEPTANCE_MET"],required=True)
p.add_argument("--progress-evidence",action="append",default=[])
p.add_argument("--failure-signature"); p.add_argument("--new-information",default="")
p.add_argument("--next-action",required=True); p.add_argument("--action",action="append",default=[])
p.add_argument("--check",action="append",default=[])
a=p.parse_args()
path=Path(a.trace); path.parent.mkdir(parents=True,exist_ok=True)
records=[]
if path.exists():
    records=[json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
if a.evaluation in {"PROGRESS","ACCEPTANCE_MET"} and not a.progress_evidence:
    raise SystemExit("progress requires evidence")
if a.evaluation in {"NO_PROGRESS","REGRESSION"} and not a.failure_signature:
    raise SystemExit("failure signature required")
r={"task_id":a.task_id,"iteration":len(records)+1,"strategy":a.strategy,"hypothesis":a.hypothesis,
   "planned_step":a.planned_step,"actions":a.action,"checks":a.check,"observation":a.observation,
   "evaluation":a.evaluation,"progress_evidence":a.progress_evidence,"failure_signature":a.failure_signature,
   "new_information":a.new_information,"next_action":a.next_action}
with path.open("a",encoding="utf-8") as f: f.write(json.dumps(r,ensure_ascii=False)+"\n")
print(json.dumps(r,ensure_ascii=False,indent=2))
