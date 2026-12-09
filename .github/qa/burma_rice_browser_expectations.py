"""Exact Burma rice evidence, independently validated before older comparisons."""
import copy,hashlib,json
import bushire_bombay_browser_expectations as gulf
from pathlib import Path
raw=Path('.github/qa/editor128-burma-rice-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='733df4b64370af4ba920f6f598a8bd8b2623eaa9'
f=json.loads(raw);ids=set(f['route_ids']);source_ids={s['id'] for s in f['sources']}
def checked_routes(catalog):
    rows=[r for r in catalog['routes'] if r['id'] in ids];sources=[s for s in catalog['sources'] if s['id'] in source_ids]
    if not rows:
        assert not sources
        return gulf.checked_routes(catalog)
    assert rows==f['routes'] and sources==f['sources']
    return rows+gulf.checked_routes(catalog)
def checked_public_rows(rows,catalog):
    routes=[r for r in checked_routes(catalog) if r['id'] in ids]
    assert [r for r in rows if r['route']['id'] in ids]==[{'year':r['year'],'mode':'rolling4','route':r} for r in sorted(routes,key=lambda r:r['year'])]
    return {r['id'] for r in routes}|gulf.checked_public_rows(rows,catalog)
def restore_catalog(catalog):
    checked_routes(catalog);x=gulf.restore_catalog(catalog)
    x['routes']=[r for r in x['routes'] if r['id'] not in ids];x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x
