#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

def die(s): raise SystemExit('INVALID: '+s)
p=argparse.ArgumentParser(); p.add_argument('path'); a=p.parse_args()
g=json.loads(Path(a.path).read_text(encoding='utf-8'))
for f in ['gate','decision','user_selection','selected_direction','artifacts','feedback_resolved','structured_direction','evidence']:
    if f not in g: die('missing '+f)
if g['gate']!='VISUAL_DIRECTION_GATE': die('bad gate name')
if g['decision'] not in {'PASS','AWAITING_USER','REGENERATE','RESTART','BLOCKED_VISUAL_GENERATION'}: die('bad decision')
if g['decision']=='PASS':
    if not g['user_selection']: die('PASS requires explicit user_selection')
    if not g['selected_direction']: die('PASS requires selected_direction')
    if not g['feedback_resolved']: die('PASS requires feedback_resolved')
    if not g['structured_direction']: die('PASS requires structured_direction')
    required={'style_guide','ui_kit','key_screens','direction_json'}
    missing=[x for x in required if not g.get('artifacts',{}).get(x)]
    if missing: die('PASS missing artifacts: '+', '.join(missing))
    if not g['evidence']: die('PASS requires evidence')
print('VALID')
