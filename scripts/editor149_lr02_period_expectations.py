"""Exact approved LR02 archive-to-display exception; never infer periods from live rows."""
import copy, hashlib, json, subprocess
from pathlib import Path
from functools import lru_cache

ROOT=Path(__file__).resolve().parents[1]
CATALOG='data/long-running-routes.json'
def blob(raw):
    return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()

@lru_cache(None)
def fixture():
    raw=(ROOT/'.github/qa/editor149-lr02-period-increment.json').read_bytes()
    assert blob(raw)=='3b47b9fe41b283c2f37d732b5a555d6cba2c67d2'
    f=json.loads(raw)
    assert f['route_id']=='LR02' and f['source_ids']==f['operating_periods'][0]['source_ids']
    assert [(p['start_year'],p['end_year']) for p in f['operating_periods']]==[(1831,1838)]
    return f

def restore_catalog(doc):
    f=fixture();x=copy.deepcopy(doc);ids=set(f['source_ids'])
    routes=[r for r in x['routes'] if r['id']=='LR02']
    found=[s for s in x['sources'] if s['id'] in ids]
    assert len(routes)<=1 and not any(ids.intersection(r.get('source_ids',[])) for r in x['routes'] if r['id']!='LR02')
    if not routes:
        assert not found
        return x
    r=routes[0]
    if 'operating_periods' in r:
        assert r==f['incremented_route'] and found==f['sources']
        assert r['source_ids'][-len(ids):]==f['source_ids']
        del r['operating_periods'];del r['source_ids'][-len(ids):]
        assert r==f['original_route']
        x['sources']=[s for s in x['sources'] if s['id'] not in ids]
    else:
        assert r==f['original_route'] and not found
    return x

@lru_cache(None)
def formal_catalog():
    f=fixture()
    raw=subprocess.check_output(['git','show',f['base_sha']+':'+CATALOG],cwd=ROOT)
    assert blob(raw)==f['base_catalog_blob']=='c42c026f3da0d5087c82a5495eba6f60b1ec465d'
    return json.loads(raw)

def verify_live():
    f=fixture();raw=(ROOT/CATALOG).read_bytes()
    assert blob(raw)==f['candidate_catalog_blob']
    doc=json.loads(raw)
    expected=copy.deepcopy(formal_catalog())
    idx=next(i for i,r in enumerate(expected['routes']) if r['id']=='LR02')
    assert expected['routes'][idx]==f['original_route']
    expected['routes'][idx]=f['incremented_route']
    expected['sources']+=f['sources']
    assert doc==expected and restore_catalog(doc)==formal_catalog()
    return doc

def expected_visible(r,y):
    if r['id']=='LR02' and 'operating_periods' in r:
        assert r==fixture()['incremented_route']
        return 1831<=y<=1838
    return y in r['valid_years']

def verify_public_row(rows):
    f=fixture();p=f['operating_periods'][0]
    expected={**f['incremented_route'],'_operating_period':p,'_display_year':1831,
              'date_label':'1831年 · 经营时期','note':p['narrative']}
    assert [x for x in rows if x['route']['id']=='LR02']==[{'year':1831,'mode':'rolling4','route':expected}]
