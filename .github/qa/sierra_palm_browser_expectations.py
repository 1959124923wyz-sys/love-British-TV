"""Exact Sierra Leone palm kernel registration. No generic filtering."""
import json,hashlib,copy
from pathlib import Path
raw=Path('.github/qa/editor142-sierra-palm-kernels-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='1b96265c862e7f807494574fd5c836cdc39ab202'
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
    checked_routes(catalog);x=copy.deepcopy(catalog)
    x['routes']=[r for r in x['routes'] if r['id'] not in ids];x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x

def restore_article(article):
    x=copy.deepcopy(article)
    if x['id']!=f['story_id']:return x
    cids={q['claim_id'] for q in f['claims']}
    active=[c for c in x['topic_source_claims'] if c.get('claim_id') in cids]
    if not active:
        assert not any(s['id'] in source_ids for s in x['sources'])
        for v in f['deltas']:
            s=next(q for q in x['sections'] if q['id']==v['section_id'])
            assert not set(s['source_keys'])&source_ids and not set(s['paragraphs'])&set(v['paragraphs'])
        return x
    assert active==f['claims']
    assert [s for s in x['sources'] if s['id'] in source_ids]==f['article_sources']
    for v in f['deltas']:
        s=next(q for q in x['sections'] if q['id']==v['section_id'])
        for k in ('paragraphs','source_keys'):
            b=v[k];hits=[i for i in range(len(s[k])) if s[k][i:i+len(b)]==b];assert len(hits)==1;del s[k][hits[0]:hits[0]+len(b)]
    x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    x['topic_source_claims']=[c for c in x['topic_source_claims'] if c.get('claim_id') not in cids]
    return x
