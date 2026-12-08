import json,sys
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
from audit_historical_routes_batch03_water import coasts
from public_route_release_gate import split_world_edges
f=json.loads(Path('.github/qa/editor136-gold-coast-cocoa-evidence.json').read_text())
d=json.loads(Path('data/long-running-routes.json').read_text())
assert [r for r in d['routes'] if r['id'] in f['route_ids']]==f['routes']
masks=coasts();out=[]
for name,m in masks.items():
    assert m.overlap_m([[[48,2],[48,3]]])>100000,name
for r in f['routes']:
    for i,(a,b) in enumerate(zip(r['segments'][0],r['segments'][0][1:])):
        edge=list(split_world_edges([[a,b]]))
        values={name:round(m.overlap_m(edge),3) for name,m in masks.items()}
        assert all(v==0 for v in values.values()),(r['id'],i,values)
        out.append(dict(id=r['id'],edge=i,land_overlap_m=values))
        print('COCOA_WATER_EDGE',r['id'],i,values,flush=True)
assert len(out)==41
p=Path('browser-smoke-results');p.mkdir(exist_ok=True)
(p/'editor136-gold-coast-cocoa-water.json').write_text(json.dumps(out,indent=2))
print('PASS 41 physical edges x two coast masks',flush=True)
