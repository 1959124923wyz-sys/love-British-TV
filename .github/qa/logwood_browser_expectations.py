"""Exact logwood delta; older comparisons must first prove these full records."""
import copy,hashlib,json
import burma_rice_second_browser_expectations as second
from pathlib import Path
raw=Path('.github/qa/editor147-logwood-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='989114bcb45375c5082b5367ceec3041e7e437d0'
f=json.loads(raw);ids=set(f['route_ids']);source_ids={s['id'] for s in f['sources']}
def checked_routes(catalog):
    rows=[r for r in catalog['routes'] if r['id'] in ids];sources=[s for s in catalog['sources'] if s['id'] in source_ids]
    if not rows:
        assert not sources
        return second.checked_routes(catalog)
    assert rows==f['routes'] and sources==f['sources']
    return rows+second.checked_routes(catalog)
def checked_public_rows(rows,catalog):
    routes=[r for r in checked_routes(catalog) if r['id'] in ids]
    assert [r for r in rows if r['route']['id'] in ids]==[{'year':r['year'],'mode':'rolling4','route':r} for r in sorted(routes,key=lambda r:r['year'])]
    return {r['id'] for r in routes}|second.checked_public_rows(rows,catalog)
def restore_catalog(catalog):
    checked_routes(catalog);x=second.restore_catalog(catalog)
    x['routes']=[r for r in x['routes'] if r['id'] not in ids];x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x
