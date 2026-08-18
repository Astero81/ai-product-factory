#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from collections import defaultdict
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument("questions")
p.add_argument("--output")
a=p.parse_args()

d=json.loads(Path(a.questions).read_text(encoding="utf-8"))
qs=d.get("questions",[])
stats=defaultdict(lambda:defaultdict(lambda:{"total":0,"disposed":0}))
blocking=[]

for q in qs:
    lvl=q.get("required_level","OPTIONAL")
    dom=q.get("domain","UNKNOWN")
    st=q.get("status","UNRESOLVED")
    applicable=st!="NOT_APPLICABLE"
    if applicable:
        stats[dom][lvl]["total"]+=1
        if st=="RESOLVED":
            stats[dom][lvl]["disposed"]+=1
        elif lvl in {"CRITICAL","IMPORTANT"}:
            blocking.append(q.get("id"))
    else:
        # N/A is dispositioned but not part of applicable denominator.
        pass

summary={}
for dom,levels in stats.items():
    summary[dom]={}
    for lvl,v in levels.items():
        total=v["total"]; disp=v["disposed"]
        summary[dom][lvl]={"resolved":disp,"total":total,"pct":100.0 if total==0 else round(disp*100/total,2)}

crit=[v["CRITICAL"] for v in summary.values() if "CRITICAL" in v]
imp=[v["IMPORTANT"] for v in summary.values() if "IMPORTANT" in v]
crit_total=sum(x["total"] for x in crit); crit_res=sum(x["resolved"] for x in crit)
imp_total=sum(x["total"] for x in imp); imp_res=sum(x["resolved"] for x in imp)

out={
 "domains":summary,
 "critical":{"resolved":crit_res,"total":crit_total,"pct":100.0 if crit_total==0 else round(crit_res*100/crit_total,2)},
 "important":{"resolved":imp_res,"total":imp_total,"pct":100.0 if imp_total==0 else round(imp_res*100/imp_total,2)},
 "blocking_unresolved":blocking,
 "pass_candidate":(crit_res==crit_total and imp_res==imp_total and not blocking)
}
txt=json.dumps(out,ensure_ascii=False,indent=2)+"\n"
if a.output: Path(a.output).write_text(txt,encoding="utf-8")
print(txt,end="")
