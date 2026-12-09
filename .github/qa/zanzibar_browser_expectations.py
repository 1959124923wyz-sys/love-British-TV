"""Exact, locked Zanzibar increment only; leave every prior route and topic in place."""
import copy,hashlib,json
import nigeria_palm_browser_expectations as palm
from pathlib import Path
raw=Path('.github/qa/editor146-zanzibar-production-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='f60fc5c7b7fd4a694b265e5b26334904d1838162'
f=json.loads(raw);ids={r['id'] for r in f['routes']};source_ids={s['id'] for s in f['sources']}
def checked_routes(catalog):
    rows=[r for r in catalog['routes'] if r['id'] in ids];sources=[s for s in catalog['sources'] if s['id'] in source_ids]
    if not rows:
        assert not sources
        return palm.checked_routes(catalog)
    assert rows==f['routes'] and sources==f['sources']
    return rows+palm.checked_routes(catalog)
def checked_public_rows(rows,catalog):
    routes=[r for r in checked_routes(catalog) if r['id'] in ids]
    assert [r for r in rows if r['route']['id'] in ids]==[{'year':r['year'],'mode':'rolling4','route':r} for r in routes]
    return {r['id'] for r in routes}|palm.checked_public_rows(rows,catalog)
def restore_catalog(catalog):
    checked_routes(catalog);x=palm.restore_catalog(catalog)
    x['routes']=[r for r in x['routes'] if r['id'] not in ids];x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x
def restore_manifest(manifest):
    x=copy.deepcopy(manifest);hits=[(i,t) for i,t in enumerate(x['topics']) if t['id']==f['story_id']]
    assert len(hits)==1
    i,t=hits[0]
    if t['status']=='published':
        assert t==f['approved_topic'];x['topics'][i]=copy.deepcopy(f['prior_topic'])
    else:
        assert t==f['prior_topic']
    return x
