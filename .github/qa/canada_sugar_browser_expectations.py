"""Exact reviewed Caribbean sugar import increment for older browser comparisons."""
import copy,hashlib,json
import malaya_additional_markets_browser_expectations as malaya_more
from pathlib import Path
raw=Path('.github/qa/editor143-canada-sugar-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='e80e061d284c4daf3b389df7d1c08b9ce20f9a68'
f=json.loads(raw);ids=set(f['route_ids']);source_ids={s['id'] for s in f['sources']}
def checked_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id'] in ids];sources=[s for s in catalog['sources'] if s['id'] in source_ids]
    if not routes:
        assert not sources
        return malaya_more.checked_routes(catalog)
    assert routes==f['routes'] and sources==f['sources']
    return routes+malaya_more.checked_routes(catalog)
def checked_public_rows(rows,catalog):
    routes=[r for r in checked_routes(catalog) if r['id'] in ids]
    assert [x for x in rows if x['route']['id'] in ids]==[{'year':r['year'],'mode':'rolling4','route':r} for r in sorted(routes,key=lambda r:r['year'])]
    return {r['id'] for r in routes}|malaya_more.checked_public_rows(rows,catalog)
def restore_catalog(catalog):
    checked_routes(catalog);x=malaya_more.restore_catalog(catalog)
    x['routes']=[r for r in x['routes'] if r['id'] not in ids];x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x
def restore_article(article):
    x=copy.deepcopy(article);a=next((v for v in f['articles'] if v['story_id']==x['id']),None)
    if a is None:return x
    active=[s for s in x['sources'] if s['id'] in source_ids]
    if not active:
        for v in a['deltas']:
            s=next(s for s in x['sections'] if s['id']==v['section_id']);c=next(c for c in x['topic_source_claims'] if c['section_id']==v['section_id'])
            assert not (set(s['source_keys'])|set(c['source_keys']))&source_ids and not set(s['paragraphs'])&set(v['paragraphs'])
        return x
    assert active==a['article_sources']
    for v in a['deltas']:
        s=next(s for s in x['sections'] if s['id']==v['section_id']);c=next(c for c in x['topic_source_claims'] if c['section_id']==v['section_id'])
        for k in ('paragraphs','source_keys'):
            b=v[k];hits=[i for i in range(len(s[k])) if s[k][i:i+len(b)]==b];assert len(hits)==1;del s[k][hits[0]:hits[0]+len(b)]
        assert c==v['claim'];x['topic_source_claims'][x['topic_source_claims'].index(c)]=v['prior_claim']
    x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x
