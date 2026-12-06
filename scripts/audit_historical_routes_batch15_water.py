#!/usr/bin/env python3
"""Independent modern shore masks, never historical ship positions."""
import json
from pathlib import Path
from audit_historical_routes_batch03_water import coasts
doc=json.loads(Path('data/historical-routes-batch15.json').read_text(encoding='utf-8'))
masks=coasts()
assert len(doc['routes'])==1
for r in doc['routes']:
    assert len(r['segments'])==3 and r['no_intermediate_stops_implied']
    assert all(a[-1]!=b[0] for a,b in zip(r['segments'],r['segments'][1:]))
    assert all(-180<=p[1]<=180 for seg in r['segments'] for p in seg)
    for name,coast in masks.items():
        meters=coast.overlap_m(r['segments'])
        print('WATER_ONLY',r['id'],name,round(meters,3),flush=True)
        assert meters<1,(r['id'],name,meters)
for name,coast in masks.items():
    assert coast.overlap_m([[[0,0],[50,0]]])>10000,name
print('PASS separate offshore directions, land positive control',flush=True)
