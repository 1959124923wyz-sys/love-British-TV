"""Exact LR87 registry. No generic exclusions."""
import copy,hashlib,json
from pathlib import Path
raw=Path('.github/qa/editor138-australia-phosphate-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='5a1e431c8580be74dae1ad1bd96266105b1c92e4'
f=json.loads(raw);ids=set(f['route_ids']);source_ids={s['id'] for s in f['sources']}
import new_england_caribbean_browser_expectations as ne
def checked_routes(catalog):
    r=[r for r in catalog['routes'] if r['id'] in ids];s=[s for s in catalog['sources'] if s['id'] in source_ids]
    if not r:
        assert not s
        return ne.checked_routes(catalog)
    assert r==f['routes'] and s==f['sources']
    return r+ne.checked_routes(catalog)
def checked_public_rows(rows,catalog):
    r=[v for v in checked_routes(catalog) if v['id'] in ids]
    assert [x for x in rows if x['route']['id'] in ids]==[{'year':v['year'],'mode':'rolling4','route':v} for v in r]
    return {v['id'] for v in r}|ne.checked_public_rows(rows,catalog)
def restore_catalog(catalog):
    checked_routes(catalog);x=ne.restore_catalog(catalog)
    x['routes']=[r for r in x['routes'] if r['id'] not in ids];x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x
def restore_article(article):
    x=copy.deepcopy(article)
    # Undo only the fixed reader-only changes, before the original LR87 inverse.
    prose_raw=Path('.github/qa/editor138-phosphate-reader-round2-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(prose_raw)).encode()+b'\0'+prose_raw).hexdigest()=='e90c51b52a13dd6a50e73643da9fe5193c710e0d'
    prose=next((t for t in json.loads(prose_raw)['articles'] if t['id']==x['id']),None)
    if prose:
        slots=[]
        for v in prose['edits']:
            if v['field']=='lead': slots.append((x,'lead',v))
            else:
                assert v['field']=='paragraph'
                s=[s for s in x['sections'] if s['id']==v['section_id']]
                assert len(s)==1
                slots.append((s[0]['paragraphs'],v['index'],v))
        if any(o[k]==v['after'] for o,k,v in slots):
            for o,k,v in slots:
                assert o[k]==v['after']
                o[k]=v['before']
    t=next((t for t in f['articles'] if t['story_id']==x['id']),None)
    if t is None:return x
    active=any(c.get('claim_id') in {q['claim_id'] for q in t['claims']} for c in x['topic_source_claims'])
    if not active:
        assert not any(s['id'] in {q['id'] for q in t['article_sources']} for s in x['sources'])
        for v in t['deltas']:
            s=next(s for s in x['sections'] if s['id']==v['section_id'])
            assert not any(k in v['source_keys'] for k in s['source_keys']) and not any(p in v['paragraphs'] for p in s['paragraphs'])
        return x
    def remove(items,key,value):
        hits=[i for i,item in enumerate(items) if item.get(key)==value[key]]
        assert len(hits)==1 and items[hits[0]]==value
        items.pop(hits[0])
    def block(items,b):
        hits=[i for i in range(len(items)) if items[i:i+len(b)]==b]
        assert len(hits)==1
        del items[hits[0]:hits[0]+len(b)]
    for v in t['deltas']:
        s=next(s for s in x['sections'] if s['id']==v['section_id'])
        block(s['paragraphs'],v['paragraphs']);block(s['source_keys'],v['source_keys'])
    for v in t['article_sources']:remove(x['sources'],'id',v)
    for v in t['claims']:remove(x['topic_source_claims'],'claim_id',v)
    return x
