#!/usr/bin/env python3
from __future__ import annotations
import argparse,json
from collections import defaultdict,deque
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument("graph")
p.add_argument("--decision", required=True)
p.add_argument("--output")
a=p.parse_args()

g=json.loads(Path(a.graph).read_text(encoding="utf-8"))
nodes={n["id"]:n for n in g.get("nodes",[])}
if a.decision not in nodes: raise SystemExit("decision node not found: "+a.decision)
out=defaultdict(list)
for e in g.get("edges",[]): out[e["from"]].append(e["to"])

seen=set(); q=deque([a.decision])
while q:
    n=q.popleft()
    for m in out[n]:
        if m not in seen:
            seen.add(m); q.append(m)

affected=[]
for nid in sorted(seen):
    node=nodes[nid].copy()
    node["status"]="INVALIDATED"
    affected.append(node)

result={"changed_decision":a.decision,"invalidated":affected}
txt=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
if a.output: Path(a.output).write_text(txt,encoding="utf-8")
print(txt,end="")
