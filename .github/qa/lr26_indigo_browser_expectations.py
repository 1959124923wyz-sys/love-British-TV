"""Exact LR26 evidence registration. No generic filtering."""
import json,hashlib,copy
from editor129_939_copy_expectations import restore_catalog as restore_939
from pathlib import Path
raw=Path('.github/qa/editor125-lr26-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='c1fe15240537cf9c2cfc92a6f7e53f6f258eb964'
f=json.loads(raw);ids=set(f['route_ids']);source_ids={s['id'] for s in f['sources']}
def checked_routes(catalog):
    r=[r for r in catalog['routes'] if r['id'] in ids];s=[s for s in catalog['sources'] if s['id'] in source_ids]
    if not r:
        assert not s
        return []
    assert r==f['routes'] and s==f['sources']
    return r
def checked_public_rows(rows,catalog):
    r=checked_routes(catalog)
    assert [x for x in rows if x['route']['id'] in ids]==[{'year':v['year'],'mode':'rolling4','route':v} for v in r]
    return {v['id'] for v in r}
def restore_catalog(catalog):
    checked_routes(catalog);x=restore_939(catalog)
    x['routes']=[r for r in x['routes'] if r['id'] not in ids];x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x
