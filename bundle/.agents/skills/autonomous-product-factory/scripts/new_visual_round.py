#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('--root', default='.product-factory/design/visual-rounds')
p.add_argument('--directions', default='A,B,C')
p.add_argument('--note', default='')
a=p.parse_args()
root=Path(a.root)
root.mkdir(parents=True, exist_ok=True)
existing=[]
for x in root.glob('round-*'):
    m=re.fullmatch(r'round-(\d+)',x.name)
    if m: existing.append(int(m.group(1)))
num=max(existing, default=0)+1
round_dir=root/f'round-{num:02d}'
round_dir.mkdir()
directions=[]
for raw in [x.strip() for x in a.directions.split(',') if x.strip()]:
    did=raw.upper()
    d=round_dir/f'direction-{did.lower()}-1'
    d.mkdir()
    meta={
      'id':f'{did}.1','round':num,'status':'PROPOSED','parents':[],
      'character':[],'keep':[],'change':[],'avoid':[],
      'artifacts':{'style_guide':None,'ui_kit':None,'key_screens':None},
      'prompt_file':'prompt.md'
    }
    (d/'direction.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (d/'prompt.md').write_text('# ImageGen brief\n\n',encoding='utf-8')
    directions.append(meta['id'])
manifest={'round':num,'status':'OPEN','directions':directions,'note':a.note,'selected':None,'feedback':[]}
(round_dir/'round.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(round_dir)
