"""Exact independently registered South Island routes; no wildcard exclusions."""
import json,hashlib
from pathlib import Path
raw=Path('.github/qa/editor138-south-phosphate-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='c2f83995d26433b38e996323cc04b90ca2811d80'
f=json.loads(raw)
def checked_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id'] in f['route_ids']]
    if not routes:
        assert not any(s['id'] in {q['id'] for q in f['sources']} for s in catalog['sources'])
        return []
    assert routes==f['routes']
    assert [s for s in catalog['sources'] if s['id'] in {q['id'] for q in f['sources']}]==f['sources']
    return routes
def checked_public_rows(rows,catalog):
    routes=checked_routes(catalog)
    actual=[x for x in rows if x['route']['id'] in f['route_ids']]
    assert actual==[{'year':r['year'],'mode':'rolling4','route':r} for r in routes]
    return {r['id'] for r in routes}

def restore_article(article):
    import copy
    from australia_phosphate_browser_expectations import restore_article as au_restore
    x=au_restore(article)
    t=next((t for t in f['articles'] if t['story_id']==x['id']),None)
    if t is None:return x
    def remove_one(items,key,value):
        assert key in value, (key, value)
        hits=[i for i,item in enumerate(items) if key in item and item[key]==value[key]]
        assert len(hits)==1 and items[hits[0]]==value
        items.pop(hits[0])
    def remove_block(items,block):
        hits=[i for i in range(len(items)) if items[i:i+len(block)]==block]
        assert len(hits)==1
        del items[hits[0]:hits[0]+len(block)]
    for v in t['deltas']:
        section=next(s for s in x['sections'] if s['id']==v['section_id'])
        remove_block(section['paragraphs'],v['paragraphs'])
        remove_block(section['source_keys'],v['source_keys'])
    for v in t['article_sources']:remove_one(x['sources'],'id',v)
    for v in t['claims']:remove_one(x['topic_source_claims'],'claim_id',v)
    return x
