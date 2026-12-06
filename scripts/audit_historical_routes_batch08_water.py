#!/usr/bin/env python3
"""Independent modern shore masks, never historical ship positions."""
import json
from pathlib import Path
from audit_historical_routes_batch03_water import coasts
doc=json.loads(Path('data/historical-routes-batch08.json').read_text(encoding='utf-8'))
masks=coasts()
assert len(doc['routes'])==1
held=json.loads(Path('docs/research/HISTORICAL_ROUTES_BATCH08_DRUID_WITHHELD.json').read_text(encoding='utf-8'))
assert held['map_eligible'] is False and 'segments' not in held['route']
for r in doc['routes']:
    assert len(r['segments'])==2 and r['no_intermediate_stops_implied']
    assert r['segments'][0][-1]!=r['segments'][1][0]
    for name,coast in masks.items():
        meters=coast.overlap_m(r['segments'])
        print('WATER_ONLY',r['id'],name,round(meters,3),flush=True)
        assert meters<1,(r['id'],name,meters)
for name,coast in masks.items():
    assert coast.overlap_m([[[0,0],[50,0]]])>10000,name
print('PASS separate offshore directions, land positive control',flush=True)
