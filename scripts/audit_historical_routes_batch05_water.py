#!/usr/bin/env python3
"""Batch05 exact dual projected modern land masks; no joining of unknown segments."""
import json
from pathlib import Path
from audit_historical_routes_batch03_water import coasts
doc=json.loads(Path('data/historical-routes-batch05.json').read_text(encoding='utf-8'))
assert len(doc['routes'])==2
masks=coasts()
for r in doc['routes']:
    assert len(r['segments'])==2 and r['no_intermediate_stops_implied']
    for name,coast in masks.items():
        meters=coast.overlap_m(r['segments'])
        print('WATER_ONLY',r['id'],name,round(meters,3),flush=True)
        assert meters<1,(r['id'],name,meters)
# The raw port-to-port straight line is not a permitted fallback; the
# already-published R20 line is a fixed positive land-crossing control.
held=json.loads(Path('docs/research/HISTORICAL_ROUTES_BATCH03_R20_WITHHELD.json').read_text(encoding='utf-8'))
meters=masks['GSHHS-intermediate'].overlap_m([held['route']['coords']])
assert meters>10000
print('PASS two separate water-only ship directions; fixed land-crossing positive control',round(meters/1000,1),flush=True)
