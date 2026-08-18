#!/usr/bin/env python3
import argparse, json
from collections import defaultdict, deque
from pathlib import Path

def die(s): raise SystemExit("INVALID: "+s)
p=argparse.ArgumentParser(); p.add_argument("path"); a=p.parse_args()
d=json.loads(Path(a.path).read_text(encoding="utf-8"))
tasks=d.get("tasks")
if not isinstance(tasks,list): die("tasks must be list")
by={}
for t in tasks:
    tid=t.get("id")
    if not tid: die("task without id")
    if tid in by: die("duplicate "+tid)
    by[tid]=t
ind={k:0 for k in by}; out=defaultdict(list)
for tid,t in by.items():
    deps=t.get("dependencies",[])
    if not isinstance(deps,list): die(f"{tid} dependencies must be list")
    for dep in deps:
        if dep not in by: die(f"{tid}: missing dependency {dep}")
        if dep==tid: die(f"{tid}: self dependency")
        ind[tid]+=1; out[dep].append(tid)
q=deque([k for k,v in ind.items() if v==0]); seen=[]
while q:
    n=q.popleft(); seen.append(n)
    for m in out[n]:
        ind[m]-=1
        if ind[m]==0: q.append(m)
if len(seen)!=len(by):
    die("cycle detected: "+", ".join(sorted(k for k,v in ind.items() if v>0)))
for tid,t in by.items():
    if t.get("status")=="READY":
        bad=[dep for dep in t.get("dependencies",[]) if by[dep].get("status")!="DONE"]
        if bad: die(f"{tid} READY but dependencies not DONE: {', '.join(bad)}")
print(f"VALID: {len(by)} tasks; DAG acyclic")
