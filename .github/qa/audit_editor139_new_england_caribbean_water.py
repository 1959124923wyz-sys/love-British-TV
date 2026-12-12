#!/usr/bin/env python3
"""Same two original release masks, no exception, no tolerance changes."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
from audit_historical_routes_batch03_water import coasts
from public_route_release_gate import split_world_edges
fixture=json.loads(Path('.github/qa/editor139-new-england-caribbean-evidence.json').read_text(encoding='utf-8'))
doc=json.loads(Path('data/long-running-routes.json').read_text(encoding='utf-8'))
routes=[r for r in doc['routes'] if r['id'] in fixture['route_ids']]
assert routes==fixture['routes']
masks=coasts();out=[]
for name,mask in masks.items():
    assert mask.overlap_m([[[48,2],[48,3]]])>100000,name
    assert mask.overlap_m([[[-16.5,-6.5],[-16.5,-5.9]]])<1,name
for r in routes:
    assert len(r['segments'])==1 and not r['gap_notes']
    pts=r['segments'][0]
    assert r['coords']==[pts[0],pts[-1]]
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        edge=list(split_world_edges([[a,b]]))
        assert len(edge)==1
        values={name:round(mask.overlap_m(edge),3) for name,mask in masks.items()}
        assert all(v==0 for v in values.values()),(r['id'],i,values)
        out.append({'id':r['id'],'edge':i,'from':a,'to':b,'land_overlap_m':values})
        print('NEW_ENGLAND_CARIBBEAN_WATER_EDGE',r['id'],i,values,flush=True)
assert len(out)==23
assert {rid:sum(e['id']==rid for e in out) for rid in fixture['route_ids']}=={'LR41-BARBADOS-NEW-ENGLAND':6,'LR42-NEW-ENGLAND-JAMAICA':8,'LR43-JAMAICA-NEW-ENGLAND':9}
# Deliberate land line blocked by both masks, not added to candidate.
assert all(mask.overlap_m([[[48,2],[48,3]]])>100000 for mask in masks.values())
p=Path('browser-smoke-results');p.mkdir(exist_ok=True)
(p/'editor139-new-england-caribbean-water.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS 23 physical edges x 2 original coast masks, zero overlap',flush=True)
