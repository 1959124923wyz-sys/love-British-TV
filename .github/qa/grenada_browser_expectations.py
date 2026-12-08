"""Exact Grenada two-route append; preserve historical catalog comparisons."""
import json,hashlib
from pathlib import Path
raw=Path('.github/qa/editor136-grenada-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='ba2ac9e97a7fafb6e8f9547f6ebe72ae2868ef4f'
f=json.loads(raw)
def checked_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id'] in f['route_ids']]
    assert routes==f['routes']
    assert [s for s in catalog['sources'] if s['id'] in {q['id'] for q in f['sources']}]==f['sources']
    return routes
def checked_public_rows(rows,catalog):
    routes=checked_routes(catalog)
    actual=[x for x in rows if x['route']['id'] in f['route_ids']]
    assert actual==[{'year':r['year'],'mode':'rolling4','route':r} for r in routes]
    return {r['id'] for r in routes}
