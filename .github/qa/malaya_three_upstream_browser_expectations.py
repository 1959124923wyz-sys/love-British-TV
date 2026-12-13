"""Exact Malaya three upstream imports increment for historical comparisons."""
import copy,hashlib,json
import australia_phosphate_browser_expectations as au
import straits_tin_browser_expectations as tin
from pathlib import Path
raw=Path('.github/qa/editor143-malaya-three-upstream-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='cd1041fd1a402d527f1cb46f8447e78e3da988bd'
f=json.loads(raw);ids=set(f['route_ids']);source_ids={s['id'] for s in f['sources']};claim_ids={c['claim_id'] for c in f['claims']}
def checked_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id'] in ids];sources=[s for s in catalog['sources'] if s['id'] in source_ids]
    if not routes:
        assert not sources
        return au.checked_routes(catalog)
    assert routes==f['routes'] and sources==f['sources']
    return routes+au.checked_routes(catalog)
def checked_public_rows(rows,catalog):
    routes=[r for r in checked_routes(catalog) if r['id'] in ids]
    assert [x for x in rows if x['route']['id'] in ids]==[{'year':r['year'],'mode':'rolling4','route':r} for r in sorted(routes,key=lambda r:r['year'])]
    return {r['id'] for r in routes}|au.checked_public_rows(rows,catalog)
def restore_catalog(catalog):
    checked_routes(catalog);x=au.restore_catalog(catalog)
    x['routes']=[r for r in x['routes'] if r['id'] not in ids];x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x
def restore_article(article):
    x=tin.restore_article(article)
    if x['id']!=f['story_id']:return x
    active=[s for s in x['sources'] if s['id'] in source_ids]
    claims=[c for c in x['topic_source_claims'] if c.get('claim_id') in claim_ids]
    if not active:
        assert not claims
        for v in f['deltas']:
            s=next(s for s in x['sections'] if s['id']==v['section_id'])
            assert not set(s['source_keys'])&source_ids and not set(s['paragraphs'])&set(v['paragraphs'])
        return x
    assert active==f['article_sources'] and claims==f['claims']
    for v in f['deltas']:
        s=next(s for s in x['sections'] if s['id']==v['section_id'])
        for k in ('paragraphs','source_keys'):
            b=v[k];hits=[i for i in range(len(s[k])) if s[k][i:i+len(b)]==b];assert len(hits)==1;del s[k][hits[0]:hits[0]+len(b)]
    x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    x['topic_source_claims']=[c for c in x['topic_source_claims'] if c.get('claim_id') not in claim_ids]
    return x
