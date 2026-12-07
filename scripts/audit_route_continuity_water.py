#!/usr/bin/env python3
"""Review every tracked route record; dual modern coast checks for newly joined lines.
Historical endpoint-only records are flagged, not silently treated as ship tracks.
No historic boundaries or individual daily positions can be inferred from modern masks.
"""
import json, subprocess, math
from pathlib import Path
from audit_historical_routes_batch03_water import coasts
from route_continuity_expectations import FIXTURE, expected_display_geometry
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
gaps=json.loads(Path('docs/research/ROUTE_CONTINUITY_GEOMETRY_20261207.json').read_text(encoding='utf-8'))['gaps']
masks=coasts()
# The old raw TopoJSON Fiji ring falsely crosses the entire Atlantic at 16°S.
# Keep actual land positive controls on BOTH independent masks, plus the
# repository Natural Earth Fiji positive and Atlantic negative controls.
for name,mask in masks.items():
    assert mask.overlap_m([[[48,2],[48,3]]])>100000,name
    assert mask.overlap_m([[[-16.5,-6.5],[-16.5,-5.9]]])<1,name
    print('COAST_CONTROLS',name,'France real land, Atlantic open water',flush=True)
assert masks['Natural-Earth-110m'].overlap_m([[[-16.6,179],[-16.6,179.3]]])>10000

def segments(geom):
    if not isinstance(geom,list) or not geom:return []
    return [geom] if isinstance(geom[0],list) and geom[0] and isinstance(geom[0][0],(int,float)) else geom
def valid(seg):
    return isinstance(seg,list) and len(seg)>=2 and all(isinstance(p,list) and len(p)==2 and all(isinstance(n,(int,float)) and math.isfinite(n) for n in p) and abs(p[0])<=90 and abs(p[1])<=540 for p in seg)
def distance(a,b):return math.hypot(a[0]-b[0],((a[1]-b[1]+180)%360)-180)
def inspect(r,path):
    rid=r.get('id','')
    before=segments(r.get('segments') or r.get('coords'))
    after=segments(expected_display_geometry(r,'candidate')) if before and r.get('coords') else before
    malformed=not before or not all(valid(s) for s in before)
    seam=any(abs(a[1]-b[1])>180 for s in before if valid(s) for a,b in zip(s,s[1:]))
    kind=str(r.get('route_kind',''))
    explicit_sea=r.get('travel_mode')=='sea'
    sea=explicit_sea or any(k in kind for k in ('maritime','voyage','sea-corridor','coastal-commercial'))
    decision='join-evidence' if rid in FIXTURE else 'retain-evidence-gap' if rid in gaps else 'retain-existing'
    overlap={}
    # Do not test a false trans-world straight line for an antimeridian route.
    # Existing Drake world wrapping is verified independently by the browser.
    if not malformed and not seam and sea and all(abs(p[0])<85.051 for s in after for p in s):
        overlap={k:round(mask.overlap_m(after),3) for k,mask in masks.items()}
        if rid in FIXTURE:assert all(v<1 for v in overlap.values()),(rid,overlap)
        elif any(v>=1 for v in overlap.values()):
            decision+='; legacy land-overlap review (endpoint/approach not certified)'
    if malformed:decision+='; malformed-review'
    if seam:decision+='; antimeridian-review (existing Drake wrap retained)'
    return {'id':rid,'file':path,'year':r.get('year'),'name':r.get('name'),
      'travel_mode':r.get('travel_mode'),'kind':kind,'before_parts':len(before),'after_parts':len(after),
      'original_gaps_degrees':[round(distance(a[-1],b[0]),5) for a,b in zip(before,before[1:]) if valid(a) and valid(b)],
      'decision':decision,'reason':FIXTURE.get(rid,{}).get('summary') or gaps.get(rid),
      'projected_land_overlap_m':overlap,'source_ids':r.get('source_ids',[])}
rows=[]
paths=subprocess.check_output(['git','ls-files','data'],text=True).splitlines()
for path in paths:
    if not path.endswith('.json'):continue
    try:d=json.loads(Path(path).read_text(encoding='utf-8'))
    except (ValueError,UnicodeError):continue
    if not isinstance(d,dict) or not isinstance(d.get('routes'),list):continue
    for r in d['routes']:
        if isinstance(r,dict):rows.append(inspect(r,path))
assert set(FIXTURE)<=set(row['id'] for row in rows)
assert set(gaps)<=set(row['id'] for row in rows)
for rid in FIXTURE:
    matched=[row for row in rows if row['id']==rid and row['file']==FIXTURE[rid]['path']]
    assert len(matched)==1 and len(matched[0]['projected_land_overlap_m'])==2 and max(matched[0]['projected_land_overlap_m'].values())<1,matched
    print('DUAL_COAST_PASS',rid,matched[0]['projected_land_overlap_m'],flush=True)
(OUT/'route92-inventory.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'route92-inventory.tsv').open('w',encoding='utf-8') as f:
    import csv
    fields=['id','year','name','file','travel_mode','kind','before_parts','after_parts','original_gaps_degrees','decision','reason','projected_land_overlap_m','source_ids']
    w=csv.DictWriter(f,fieldnames=fields,delimiter='\t');w.writeheader();w.writerows(rows)
print('REVIEWED_DATASET_RECORDS',len(rows),'UNIQUE_IDS',len({r['id'] for r in rows}),'LEGACY_REVIEW',sum('review' in r['decision'] for r in rows),flush=True)
