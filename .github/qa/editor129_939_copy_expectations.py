"""Exact #939 inverse for legacy release comparisons; no rendered content is intercepted."""
import copy,hashlib,json
from pathlib import Path
raw=Path('.github/qa/editor129-939-cod-copy.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='487b7ed7af451d7e0fc59778c564119cdb5b6048'
f=json.loads(raw)
def restore_catalog(doc):
    x=copy.deepcopy(doc)
    for e in f['entries']:
        hits=[(i,r) for i,r in enumerate(x['routes']) if r['id']==e['id']]
        additions=[s for s in x['sources'] if s['id'] in {q['id'] for q in e['added_sources']}]
        assert len(hits)<=1
        if not hits:
            assert not additions
            continue
        i,r=hits[0]
        if not additions:
            assert r==e['before']
            continue
        assert r==e['after'] and additions==e['added_sources']
        x['routes'][i]=copy.deepcopy(e['before'])
        for s in additions:x['sources'].remove(s)
    return x
