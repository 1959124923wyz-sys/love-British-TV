import copy,hashlib,json
from pathlib import Path
import zanzibar_browser_expectations as z
raw=Path('.github/qa/editor146-jamaica-sugar-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='f00e04a08da8a5a10dbda80f40aae3fa8c0ba29c'
f=json.loads(raw);expected=[dict(r,publication_review='approved') for r in f['routes']];ids={r['id'] for r in expected};source_ids={s['id'] for s in f['sources']}
def checked_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id'] in ids]
    sources=[s for s in catalog['sources'] if s['id'] in source_ids]
    if not routes:
        assert not sources
        return z.checked_routes(catalog)
    assert routes==expected and sources==f['sources']
    return routes+z.checked_routes(catalog)
def checked_public_rows(rows,catalog):
    routes=[r for r in checked_routes(catalog) if r['id'] in ids]
    assert [x for x in rows if x['route']['id'] in ids]==[{'year':r['year'],'mode':'rolling4','route':r} for r in sorted(routes,key=lambda r:r['year'])]
    return {r['id'] for r in routes}|z.checked_public_rows(rows,catalog)
def restore_catalog(catalog):
    checked_routes(catalog);x=z.restore_catalog(catalog)
    x['routes']=[r for r in x['routes'] if r['id'] not in ids]
    x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x
def restore_article(article):
    from new_england_caribbean_browser_expectations import restore_article as restore_ne
    x=restore_ne(article)
    if x['id']!='E6-T08':return x
    claim=dict(f['claim'],publication_approval=True)
    s=next(s for s in x['sections'] if s['id']==f['section_id'])
    claims=[c for c in x['topic_source_claims'] if c['claim_id']==claim['claim_id']]
    sources=[q for q in x['sources'] if q['id'] in source_ids]
    keys=[q['id'] for q in f['sources']]
    if not claims:
        assert not sources and not any(k in source_ids for k in s['source_keys']) and not any(p in f['paragraphs'] for p in s['paragraphs'])
        return x
    assert claims==[claim] and sources==[{k:q[k] for k in ('id','label','url','access')} for q in f['sources']]
    for a,b in ((s['paragraphs'],f['paragraphs']),(s['source_keys'],keys)):
        m=[i for i in range(len(a)) if a[i:i+len(b)]==b];assert len(m)==1
        del a[m[0]:m[0]+len(b)]
    x['sources']=[q for q in x['sources'] if q['id'] not in source_ids]
    x['topic_source_claims']=[c for c in x['topic_source_claims'] if c['claim_id']!=claim['claim_id']]
    return x
