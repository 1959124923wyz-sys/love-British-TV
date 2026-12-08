"""Exact Grenada two-route append; preserve historical catalog comparisons."""
import json,hashlib
from pathlib import Path
raw=Path('.github/qa/editor136-grenada-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='53a29055129e9cd922b726527652a561d0827aa4'
f=json.loads(raw)
def checked_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id'] in f['route_ids']]
    assert routes==f['routes']
    assert [s for s in catalog['sources'] if s['id'] in {q['id'] for q in f['sources']}]==f['sources']
    from gold_coast_cocoa_browser_expectations import checked_routes as cocoa_checked
    return routes+cocoa_checked(catalog)
def checked_public_rows(rows,catalog):
    routes=checked_routes(catalog)
    actual=[x for x in rows if x['route']['id'] in {r['id'] for r in routes}]
    assert actual==[{'year':r['year'],'mode':'rolling4','route':r} for r in routes]
    return {r['id'] for r in routes}
