"""Exact Ryan market evidence, independently validated before older comparisons."""
import copy,hashlib,json
from editor129_939_copy_expectations import restore_catalog as restore_939
import burma_rice_browser_expectations as burma
from pathlib import Path
raw=Path('.github/qa/editor128-ryan-markets-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='f1275957dbb19904e618ec5049473441883c1bc0'
f=json.loads(raw);ids=set(f['route_ids']);source_ids={s['id'] for s in f['sources']}
def checked_routes(catalog):
    rows=[r for r in catalog['routes'] if r['id'] in ids];sources=[s for s in catalog['sources'] if s['id'] in source_ids]
    if not rows:
        assert not sources
        return burma.checked_routes(catalog)
    prior=restore_939(catalog)
    assert [r for r in prior['routes'] if r['id'] in ids]==f['routes'] and sources==f['sources']
    return rows+burma.checked_routes(catalog)
def checked_public_rows(rows,catalog):
    routes=[r for r in checked_routes(catalog) if r['id'] in ids]
    assert [r for r in rows if r['route']['id'] in ids]==[{'year':r['year'],'mode':'rolling4','route':r} for r in routes]
    return {r['id'] for r in routes}|burma.checked_public_rows(rows,catalog)
def restore_catalog(catalog):
    checked_routes(catalog);x=burma.restore_catalog(restore_939(catalog))
    x['routes']=[r for r in x['routes'] if r['id'] not in ids];x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x
