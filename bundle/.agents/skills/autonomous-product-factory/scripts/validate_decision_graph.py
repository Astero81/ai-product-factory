#!/usr/bin/env python3
from __future__ import annotations
import argparse,json
from collections import defaultdict,deque
from pathlib import Path

def die(s): raise SystemExit("INVALID: "+s)
p=argparse.ArgumentParser(); p.add_argument("path"); a=p.parse_args()
g=json.loads(Path(a.path).read_text(encoding="utf-8"))
nodes=g.get("nodes"); edges=g.get("edges")
if not isinstance(nodes,list) or not isinstance(edges,list): die("nodes/edges must be lists")
ids=set()
for n in nodes:
    nid=n.get("id")
    if not nid: die("node without id")
    if nid in ids: die("duplicate node "+nid)
    ids.add(nid)
ind={x:0 for x in ids}; out=defaultdict(list)
for e in edges:
    s=e.get("from"); t=e.get("to")
    if s not in ids or t not in ids: die(f"edge references missing node: {s}->{t}")
    if s==t: die("self edge "+s)
    ind[t]+=1; out[s].append(t)
q=deque([x for x,v in ind.items() if v==0]); seen=[]
while q:
    n=q.popleft(); seen.append(n)
    for m in out[n]:
        ind[m]-=1
        if ind[m]==0:q.append(m)
if len(seen)!=len(ids): die("cycle detected")
print(f"VALID: {len(ids)} nodes, {len(edges)} edges")
