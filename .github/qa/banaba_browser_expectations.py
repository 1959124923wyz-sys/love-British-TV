"""Exact independently registered Banaba route. Never drop unverified rows."""
import json,hashlib
from pathlib import Path
raw=Path('.github/qa/editor135-banaba-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='1b09f0822ef422f3f58534cf2a870aac3f6dc8f9'
f=json.loads(raw)
def checked_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id']==f['route']['id']]
    assert routes==[f['route']]
    assert [s for s in catalog['sources'] if s['id'] in {q['id'] for q in f['sources']}]==f['sources']
    return routes
def checked_public_rows(rows,catalog):
    routes=checked_routes(catalog)
    actual=[x for x in rows if x['route']['id']==f['route']['id']]
    assert actual==[{'year':r['year'],'mode':'rolling4','route':r} for r in routes]
    return {r['id'] for r in routes}
