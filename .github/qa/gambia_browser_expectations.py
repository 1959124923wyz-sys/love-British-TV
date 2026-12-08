"""Exact Gambia six-route append; preserve historical catalog comparisons."""
import json,hashlib
from pathlib import Path
raw=Path('.github/qa/editor136-gambia-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='50f06899351e3fb6b205dad811abe2c75e7f3ae0'
f=json.loads(raw)
def checked_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id'] in f['route_ids']]
    if not routes:
        assert not any(s['id'] in {q['id'] for q in f['sources']} for s in catalog['sources'])
        return []
    assert routes==f['routes']
    assert [s for s in catalog['sources'] if s['id'] in {q['id'] for q in f['sources']}]==f['sources']
    return routes
def checked_public_rows(rows,catalog):
    routes=checked_routes(catalog)
    actual=[x for x in rows if x['route']['id'] in f['route_ids']]
    assert actual==[{'year':r['year'],'mode':'rolling4','route':r} for r in routes]
    return {r['id'] for r in routes}
