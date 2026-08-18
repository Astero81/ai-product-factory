#!/usr/bin/env python3
import argparse, json
from pathlib import Path
DEF={"max_execution_iterations":6,"max_consecutive_no_progress":2,"max_same_failure_signature_without_strategy_change":1}
def die(s): raise SystemExit("INVALID: "+s)
p=argparse.ArgumentParser(); p.add_argument("trace"); p.add_argument("--policy"); a=p.parse_args()
pol=DEF.copy()
if a.policy: pol.update(json.loads(Path(a.policy).read_text(encoding="utf-8")))
rs=[json.loads(x) for x in Path(a.trace).read_text(encoding="utf-8").splitlines() if x.strip()]
if not rs: die("empty trace")
if len(rs)>pol["max_execution_iterations"]: die("iteration budget exceeded")
np=0; same=0; psig=pstrat=None
for i,r in enumerate(rs,1):
    if r.get("iteration")!=i: die(f"bad iteration sequence at {i}")
    ev=r.get("evaluation")
    if ev in {"PROGRESS","ACCEPTANCE_MET"} and not r.get("progress_evidence"): die(f"{i}: missing progress evidence")
    if ev in {"NO_PROGRESS","REGRESSION"} and not r.get("failure_signature"): die(f"{i}: missing signature")
    np=np+1 if ev=="NO_PROGRESS" else 0
    if np>pol["max_consecutive_no_progress"]: die("no-progress budget exceeded")
    sig=r.get("failure_signature"); strat=r.get("strategy")
    same=same+1 if ev=="NO_PROGRESS" and sig and sig==psig and strat==pstrat else 0
    if same>pol["max_same_failure_signature_without_strategy_change"]: die("same failure repeated without strategy change")
    if sig: psig,pstrat=sig,strat
print(f"VALID: {len(rs)} iterations")
