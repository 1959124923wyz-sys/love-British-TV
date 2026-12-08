"""Validate the exact Editor139 increment before excluding it from older baselines."""
import json,hashlib
from pathlib import Path
raw=Path('.github/qa/editor139-caribbean-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='a20388036e5cc6e712efa720523527bd7400da5a'
f=json.loads(raw);ids={r['id'] for r in f['routes']}
def checked_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id'] in ids]
    sources=[s for s in catalog['sources'] if s['id'] in {q['id'] for q in f['sources']}]
    if not routes:
        assert not sources
        return []
    assert routes==f['routes']
    assert sources==f['sources']
    return routes
def checked_public_rows(rows,catalog):
    routes=checked_routes(catalog)
    actual=[x for x in rows if x['route']['id'] in ids]
    assert actual==[{'year':r['year'],'mode':'rolling4','route':r} for r in routes]
    return {r['id'] for r in routes}
