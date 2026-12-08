"""Exact Editor136 additions; preserve all other routes in historical regression snapshots."""
import json,hashlib
from pathlib import Path
raw=Path('.github/qa/editor136-rio-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='b213343e8d4ea9fcaaa89674a60a3dcb532ed9e9'
f=json.loads(raw)
def checked_rio_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id'] in f['route_ids']]
    assert routes==f['routes']
    assert [s for s in catalog['sources'] if s['id'] in {q['id'] for q in f['sources']}]==f['sources']
    return routes
def checked_public_rows(rows,catalog):
    routes=checked_rio_routes(catalog)
    actual=[x for x in rows if x['route']['id'] in f['route_ids']]
    assert actual==[{'year':r['year'],'mode':'rolling4','route':r} for r in routes]
    from nauru_browser_expectations import checked_public_rows as nauru_rows
    from banaba_browser_expectations import checked_public_rows as banaba_rows
    from grenada_browser_expectations import checked_public_rows as grenada_rows
    from caribbean_browser_expectations import checked_public_rows as car_rows
    return {r['id'] for r in routes}|nauru_rows(rows,catalog)|banaba_rows(rows,catalog)|grenada_rows(rows,catalog)|car_rows(rows,catalog)

def checked_routes(catalog):
    from caribbean_browser_expectations import checked_routes as car_routes
    return checked_rio_routes(catalog)+car_routes(catalog)
