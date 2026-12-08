"""Only the fixed Barbados increment can be removed from prior browser expectations."""
import copy,hashlib,json
import jamaica_sugar_browser_expectations as jm
from pathlib import Path
raw=Path('.github/qa/editor143-barbados-sugar-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='6afa4517f8fccc0dcb0463afec8d456b91b726bd'
f=json.loads(raw);rid=f['route']['id'];source_ids={s['id'] for s in f['sources']}
def checked_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id']==rid]
    sources=[s for s in catalog['sources'] if s['id'] in source_ids]
    if not routes:
        assert not sources
        return jm.checked_routes(catalog)
    assert routes==[f['route']] and sources==f['sources']
    return routes+jm.checked_routes(catalog)
def checked_public_rows(rows,catalog):
    routes=[r for r in checked_routes(catalog) if r['id']==rid]
    assert [x for x in rows if x['route']['id']==rid]==[{'year':r['year'],'mode':'rolling4','route':r} for r in routes]
    return {r['id'] for r in routes}|jm.checked_public_rows(rows,catalog)
def restore_catalog(catalog):
    checked_routes(catalog)
    x=jm.restore_catalog(catalog)
    x['routes']=[r for r in x['routes'] if r['id']!=rid]
    x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x
def restore_article(article):
    x=jm.restore_article(article)
    if x['id']!=f['route']['story_links'][0]['story_id']:return x
    claim=f['claim'];active=[c for c in x['topic_source_claims'] if c['claim_id']==claim['claim_id']]
    s=next(q for q in x['sections'] if q['id']==f['section_id'])
    if not active:
        assert not any(q['id'] in source_ids for q in x['sources'])
        assert not set(s['paragraphs'])&set(f['paragraphs'])
        assert not set(s['source_keys'])&set(f['source_keys'])
        return x
    assert active==[claim]
    for a,b in ((s['paragraphs'],f['paragraphs']),(s['source_keys'],f['source_keys'])):
        hits=[i for i in range(len(a)) if a[i:i+len(b)]==b];assert len(hits)==1
        del a[hits[0]:hits[0]+len(b)]
    assert [q for q in x['sources'] if q['id'] in source_ids]==f['article_sources']
    x['sources']=[q for q in x['sources'] if q['id'] not in source_ids]
    x['topic_source_claims']=[c for c in x['topic_source_claims'] if c['claim_id']!=claim['claim_id']]
    return x
