#!/usr/bin/env python3
"""Independent modern shore masks, never historical ship positions."""
import json
from pathlib import Path
from audit_historical_routes_batch03_water import coasts
doc=json.loads(Path('data/historical-routes-batch19.json').read_text(encoding='utf-8'))
masks=coasts()
assert len(doc['routes'])==1
for r in doc['routes']:
    assert len(r['segments'])==2 and r['no_intermediate_stops_implied']
    assert all(a[-1]!=b[0] for a,b in zip(r['segments'],r['segments'][1:]))
    assert all(-180<=p[1]<=180 for seg in r['segments'] for p in seg)
    gap=r['gap_notes'][0]
    assert len(r['gap_notes'])==1 and gap['after_segment']==0 and gap['from']==r['segments'][0][-1] and gap['to']==r['segments'][1][0]
    assert gap['reason'] in r['note'] and gap['source_ids'] and set(gap['source_ids'])<=set(r['source_ids'])
    for name,coast in masks.items():
        for i,part in enumerate(r['segments']):
            for j,(a,b) in enumerate(zip(part,part[1:])):
                edge=coast.overlap_m([[a,b]])
                print('WATER_EDGE',r['id'],name,i,j,round(edge,3),flush=True)
                assert edge<1,(r['id'],name,i,j,edge)
        meters=coast.overlap_m(r['segments'])
        print('WATER_ONLY',r['id'],name,round(meters,3),flush=True)
        assert meters<1,(r['id'],name,meters)
for name,coast in masks.items():
    assert coast.overlap_m([[[0,0],[50,0]]])>10000,name
print('PASS separate offshore directions, land positive control',flush=True)
