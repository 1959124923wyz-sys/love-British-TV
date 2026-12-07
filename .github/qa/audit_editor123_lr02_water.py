#!/usr/bin/env python3
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
from audit_historical_routes_batch03_water import coasts
r=next(r for r in json.loads(Path('data/long-running-routes.json').read_text(encoding='utf-8'))['routes'] if r['id']=='LR02')
masks=coasts()
assert len(r['segments'])==1 and not r['gap_notes']
for name,m in masks.items():
    assert m.overlap_m([[[48,2],[48,3]]])>100000
    assert m.overlap_m([[[-16.5,-6.5],[-16.5,-5.9]]])<1
for i,(a,b) in enumerate(zip(r['segments'][0],r['segments'][0][1:])):
    v={name:round(m.overlap_m([[a,b]]),3) for name,m in masks.items()}
    print('LR02_WATER_EDGE',i,v,flush=True)
    assert all(x==0 for x in v.values()),(i,v)
print('PASS LR02 all edges on both original coast masks',flush=True)
