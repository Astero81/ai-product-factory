#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('round_dir')
p.add_argument('--action', choices=['SELECT','REGENERATE','HYBRID','RESTART'], required=True)
p.add_argument('--direction')
p.add_argument('--parents')
p.add_argument('--keep', action='append', default=[])
p.add_argument('--change', action='append', default=[])
p.add_argument('--avoid', action='append', default=[])
p.add_argument('--comment', default='')
a=p.parse_args()
rd=Path(a.round_dir)
manifest_path=rd/'round.json'
m=json.loads(manifest_path.read_text(encoding='utf-8'))
entry={'action':a.action,'direction':a.direction,'parents':a.parents,'keep':a.keep,'change':a.change,'avoid':a.avoid,'comment':a.comment}
m.setdefault('feedback',[]).append(entry)
if a.action=='SELECT':
    if not a.direction: raise SystemExit('SELECT requires --direction')
    m['selected']=a.direction
    m['status']='SELECTED'
elif a.action in {'REGENERATE','HYBRID','RESTART'}:
    m['status']='FEEDBACK_PENDING'
manifest_path.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(entry,ensure_ascii=False,indent=2))
