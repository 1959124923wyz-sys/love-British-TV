#!/usr/bin/env python3
"""Run from repo root with existing release coast resources; no exemptions."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
from audit_historical_routes_batch03_water import coasts
from public_route_release_gate import split_world_edges
masks=coasts()
assert len(masks)==2
for name,m in masks.items():
    assert m.overlap_m([[[48,2],[48,3]]])>100000,name
for name in ('bombay','madras'):
    f=json.loads(Path(f'docs/research/editor132-mauritius/{name}.json').read_text())
    r=f['route'];pts=r['segments'][0]
    assert r['coords']==[pts[0],pts[-1]] and not r['gap_notes']
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        edge=list(split_world_edges([[a,b]]))
        assert len(edge)==1
        vals={k:m.overlap_m(edge) for k,m in masks.items()}
        print(r['id'],i,vals,flush=True)
        assert all(v==0 for v in vals.values()),(name,i,vals)
print('PASS both original coast masks, every physical edge')
