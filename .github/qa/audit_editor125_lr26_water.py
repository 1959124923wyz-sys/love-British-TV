#!/usr/bin/env python3
"""Run from isolated candidate root. Both original repository masks, no tolerance change."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
from audit_historical_routes_batch03_water import coasts
from public_route_release_gate import split_world_edges
f=json.loads(Path('.github/qa/editor125-lr26-evidence.json').read_text(encoding='utf8'))
live=json.loads(Path(f['catalog_path']).read_text(encoding='utf8'))
assert [r for r in live['routes'] if r['id'] in f['route_ids']]==f['routes']
masks=coasts();rows=[]
for name,mask in masks.items():
 assert mask.overlap_m([[[48,2],[48,3]]])>100000,name
 assert mask.overlap_m([[[-16.5,-6.5],[-16.5,-5.9]]])<1,name
assert masks['Natural-Earth-110m'].overlap_m([[[-16.6,179],[-16.6,179.3]]])>10000
for r in f['routes']:
 assert len(r['segments'])==1 and not r['gap_notes']
 pts=r['segments'][0];assert r['coords']==[pts[0],pts[-1]]
 for i,(a,b) in enumerate(zip(pts,pts[1:])):
  edge=list(split_world_edges([[a,b]]));assert len(edge)==1
  vals={name:mask.overlap_m(edge) for name,mask in masks.items()}
  assert all(v==0 for v in vals.values()),(r['id'],i,vals)
  rows.append(dict(id=r['id'],edge=i,from_=a,to=b,land_overlap_m=vals))
  print('WATER',r['id'],i,vals,flush=True)
assert len(rows)==50==f['water_edges']
out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
(out/'editor125-lr26-water.json').write_text(json.dumps(rows,indent=2))
print('PASS 50 edges x two original masks, zero land overlap',flush=True)
