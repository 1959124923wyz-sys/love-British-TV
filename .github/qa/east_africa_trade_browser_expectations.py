"""Exact East African trade addition, before older reader comparisons."""
import copy,hashlib,json
import canada_sugar_browser_expectations as canada
from pathlib import Path
raw=Path('.github/qa/editor144-east-africa-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='9c45b3f7f3c39d458e5da973beccbb54dd0a4bda'
f=json.loads(raw);ids=set(f['route_ids']);source_ids={s['id'] for s in f['sources']}
def checked_routes(catalog):
    rows=[r for r in catalog['routes'] if r['id'] in ids];sources=[s for s in catalog['sources'] if s['id'] in source_ids]
    if not rows:
        assert not sources
        return canada.checked_routes(catalog)
    assert rows==f['routes'] and sources==f['sources']
    return rows+canada.checked_routes(catalog)
def checked_public_rows(rows,catalog):
    routes=[r for r in checked_routes(catalog) if r['id'] in ids]
    assert [r for r in rows if r['route']['id'] in ids]==[{'year':r['year'],'mode':'rolling4','route':r} for r in sorted(routes,key=lambda r:r['year'])]
    return {r['id'] for r in routes}|canada.checked_public_rows(rows,catalog)
def restore_catalog(catalog):
    checked_routes(catalog);x=canada.restore_catalog(catalog)
    x['routes']=[r for r in x['routes'] if r['id'] not in ids];x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x
editorial_raw=Path('.github/qa/editor142-zanzibar-encyclopedia-delta.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(editorial_raw)).encode()+b'\0'+editorial_raw).hexdigest()=='20cacfa64d6ba178df4fea80a2c9f95443473209'
editorial=json.loads(editorial_raw)
def restore_editorial(article,required=False):
    import subprocess
    x=copy.deepcopy(article)
    if x['id']!=editorial['story_id']:
        assert not required
        return x
    if not required and x['lead']!=editorial['lead']['after']:return x
    assert x['lead']==editorial['lead']['after']
    x['lead']=editorial['lead']['before']
    for v in editorial['sections']:
        hits=[s for s in x['sections'] if s['id']==v['id']]
        assert len(hits)==1 and hits[0]['paragraphs']==v['after'],v['id']
        hits[0]['paragraphs']=copy.deepcopy(v['before'])
    assert x==json.loads(subprocess.check_output(['git','show',editorial['baseline']+':'+editorial['article_file']]))
    return x
def restore_article(article):
    x=restore_editorial(article);v=next((v for v in f['deltas'] if v['story_id']==x['id']),None)
    if v is None:return x
    s=next(s for s in x['sections'] if s['id']==v['section_id'])
    c=next(c for c in x['topic_source_claims'] if c['section_id']==v['section_id'])
    if not any(q['id'] in v['source_keys'] for q in x['sources']):
        assert not any(k in s['source_keys'] or k in c['source_keys'] for k in v['source_keys'])
        assert not any(p in s['paragraphs'] for p in v['paragraphs'])
        return x
    for k in ('paragraphs','source_keys'):
        b=v[k];hits=[i for i in range(len(s[k])) if s[k][i:i+len(b)]==b];assert len(hits)==1;del s[k][hits[0]:hits[0]+len(b)]
    for q in v['article_sources']:
        hits=[i for i,s in enumerate(x['sources']) if s['id']==q['id']];assert len(hits)==1 and x['sources'][hits[0]]==q;del x['sources'][hits[0]]
    assert c==v['claim'];x['topic_source_claims'][x['topic_source_claims'].index(c)]=v['prior_claim']
    return x
