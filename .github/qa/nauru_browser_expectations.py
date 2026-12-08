"""Exact independently registered Nauru route. Never drop unverified rows."""
import json,hashlib
from pathlib import Path
raw=Path('.github/qa/editor138-nauru-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='8b739cdbfd998104ff5c2d500531aa8183b32749'
f=json.loads(raw)
def checked_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id']==f['route']['id']]
    assert routes==[f['route']]
    assert [s for s in catalog['sources'] if s['id'] in {q['id'] for q in f['sources']}]==f['sources']
    from south_phosphate_browser_expectations import checked_routes as south_checked
    return routes+south_checked(catalog)
def checked_public_rows(rows,catalog):
    routes=checked_routes(catalog)
    actual=[x for x in rows if x['route']['id'] in {r['id'] for r in routes}]
    assert actual==[{'year':r['year'],'mode':'rolling4','route':r} for r in routes]
    return {r['id'] for r in routes}
