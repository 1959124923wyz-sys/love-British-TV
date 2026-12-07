#!/usr/bin/env python3
"""Same two original release masks, no exception, no tolerance changes."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
from audit_historical_routes_batch03_water import coasts
from public_route_release_gate import split_world_edges
doc={'catalog':{'routes':[r for r in json.loads(Path('data/long-running-routes.json').read_text(encoding='utf-8'))['routes'] if r['id'] in set(json.loads(Path('.github/qa/editor114-atlantic-publication-scope.json').read_text())['approved_route_ids'])]}}
masks=coasts();out=[]
for name,mask in masks.items():
    assert mask.overlap_m([[[48,2],[48,3]]])>100000,name
    assert mask.overlap_m([[[-16.5,-6.5],[-16.5,-5.9]]])<1,name
for r in doc['catalog']['routes']:
    assert len(r['segments'])==1 and not r['gap_notes']
    pts=r['segments'][0]
    assert r['coords']==[pts[0],pts[-1]]
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        edge=list(split_world_edges([[a,b]]))
        assert len(edge)==1
        values={name:round(mask.overlap_m(edge),3) for name,mask in masks.items()}
        assert all(v==0 for v in values.values()),(r['id'],i,values)
        out.append({'id':r['id'],'edge':i,'from':a,'to':b,'land_overlap_m':values})
        print('ATLANTIC_WATER_EDGE',r['id'],i,values,flush=True)
assert len(out)==sum({'LR08':6,'LR09':11,'LR05':11,'LR06':12,'LR07':13}[r['id']] for r in doc['catalog']['routes'])
# Deliberate land line blocked by both masks, not added to candidate.
assert all(mask.overlap_m([[[48,2],[48,3]]])>100000 for mask in masks.values())
p=Path('browser-smoke-results');p.mkdir(exist_ok=True)
(p/'editor114-atlantic-production-water.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS',len(out),'physical edges x 2 original coast masks, zero overlap',flush=True)
