#!/usr/bin/env python3
"""Batch06: exact independent modern land masks, no synthetic joins across gaps."""
import json
from pathlib import Path
from audit_historical_routes_batch03_water import coasts
doc=json.loads(Path('data/historical-routes-batch06.json').read_text(encoding='utf-8'))
held=json.loads(Path('docs/research/HISTORICAL_ROUTES_BATCH06_UNITY_WITHHELD.json').read_text(encoding='utf-8'))
assert len(doc['routes'])==1 and held['map_eligible'] is False and 'segments' not in held['route']
r=doc['routes'][0]
assert len(r['segments'])==6 and r['no_intermediate_stops_implied']
masks=coasts()
for name,coast in masks.items():
    meters=coast.overlap_m(r['segments'])
    print('WATER_ONLY',r['id'],name,round(meters,3),flush=True)
    assert meters<1,(r['id'],name,meters)
meters=masks['GSHHS-intermediate'].overlap_m([r['coords']])
print('LAND_CROSSING_POSITIVE_CONTROL',r['id'],round(meters/1000,1),'projected km',flush=True)
assert meters>10000
print('PASS partial water-only directions; unknown gaps not joined',flush=True)
