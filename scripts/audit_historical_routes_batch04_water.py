#!/usr/bin/env python3
"""Batch04: independent dual modern-land masks; no joins across gaps."""
import json
from pathlib import Path
from audit_historical_routes_batch03_water import coasts
doc=json.loads(Path('data/historical-routes-batch04.json').read_text(encoding='utf-8'))
held=json.loads(Path('docs/research/HISTORICAL_ROUTES_BATCH04_LEONIDAS_WITHHELD.json').read_text(encoding='utf-8'))
assert len(doc['routes'])==2 and held['map_eligible'] is False and 'segments' not in held['route']
masks=coasts()
for r in doc['routes']:
    assert len(r['segments'])>=2 and r['no_intermediate_stops_implied']
    for name,coast in masks.items():
        meters=coast.overlap_m(r['segments'])
        print('WATER_ONLY',r['id'],name,round(meters,3),flush=True)
        assert meters<1,(r['id'],name,meters)
    meters=masks['GSHHS-intermediate'].overlap_m([r['coords']])
    print('LAND_CROSSING_POSITIVE_CONTROL',r['id'],round(meters/1000,1),'projected km',flush=True)
    assert meters>10000
print('PASS both migration corridors water-only; unknown gaps not joined',flush=True)
