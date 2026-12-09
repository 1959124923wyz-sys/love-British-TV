"""Exact Bombay cotton evidence, independently validated before older comparisons."""
import copy,hashlib,json
from pathlib import Path
raw=Path('.github/qa/editor145-bombay-cotton-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='3b8679d026ec8674b61750a000664cabc3193512'
f=json.loads(raw);ids=set(f['route_ids']);source_ids={s['id'] for s in f['sources']}
def checked_routes(catalog):
    rows=[r for r in catalog['routes'] if r['id'] in ids];sources=[s for s in catalog['sources'] if s['id'] in source_ids]
    if not rows:
        assert not sources
        return []
    assert rows==f['routes'] and sources==f['sources']
    return rows
def checked_public_rows(rows,catalog):
    routes=checked_routes(catalog)
    assert [r for r in rows if r['route']['id'] in ids]==[{'year':r['year'],'mode':'rolling4','route':r} for r in routes]
    return {r['id'] for r in routes}
def restore_catalog(catalog):
    checked_routes(catalog);x=copy.deepcopy(catalog)
    x['routes']=[r for r in x['routes'] if r['id'] not in ids];x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x
