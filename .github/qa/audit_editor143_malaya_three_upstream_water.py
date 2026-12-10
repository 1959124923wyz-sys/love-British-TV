#!/usr/bin/env python3
"""Use the existing two release coast masks without tolerance changes."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
from audit_historical_routes_batch03_water import coasts
from public_route_release_gate import split_world_edges
f=json.loads(Path('.github/qa/editor143-malaya-three-upstream-evidence.json').read_text(encoding='utf8'))
masks=coasts();rows=[]
for name,mask in masks.items():
    assert mask.overlap_m([[[48,2],[48,3]]])>100000,name
    assert mask.overlap_m([[[-16.5,-6.5],[-16.5,-5.9]]])<1,name
for r in f['routes']:
    assert len(r['segments'])==1 and not r['gap_notes']
    pts=r['segments'][0];assert r['coords']==[pts[0],pts[-1]]
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        edge=list(split_world_edges([[a,b]]));assert len(edge)==1
        vals={name:mask.overlap_m(edge) for name,mask in masks.items()}
        assert all(v==0 for v in vals.values()),(r['id'],i,vals)
        rows.append({'id':r['id'],'edge':i,'from':a,'to':b,'land_overlap_m':vals})
        print('WATER',r['id'],i,vals,flush=True)
assert len(rows)==f['water_edges']
out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
(out/'editor143-malaya-three-upstream-water.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
print('PASS Malaya three upstream edges x 2 original coast masks, zero overlap',flush=True)
