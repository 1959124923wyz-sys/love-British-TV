"""Exact Ceylon four-route append; preserve historical catalog comparisons."""
import json,hashlib
from pathlib import Path
raw=Path('.github/qa/editor140-ceylon-tea-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='4be6ff9f6b62655dd78bad0b6466cf7ed16ee01e'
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
    assert actual==[{'year':r['year'],'mode':'rolling4','route':r} for r in sorted(routes,key=lambda r:r['year'])]
    from ceylon_island_markets_browser_expectations import checked_public_rows as island_rows
    return {r['id'] for r in routes}|island_rows(rows,catalog)

def restore_article(article):
    import copy
    from ceylon_island_markets_browser_expectations import restore_article as restore_island
    x=restore_island(article)
    if x['id']!=f['story_id']:return x
    def remove_one(items,key,value):
        assert key in value
        hits=[i for i,item in enumerate(items) if key in item and item[key]==value[key]]
        assert len(hits)==1 and items[hits[0]]==value
        items.pop(hits[0])
    def remove_block(items,block):
        hits=[i for i in range(len(items)) if items[i:i+len(block)]==block]
        assert len(hits)==1
        del items[hits[0]:hits[0]+len(block)]
    if not any(c.get('claim_id') in {q['claim_id'] for q in f['claims']} for c in x['topic_source_claims']):
        assert not any(s['id'] in {q['id'] for q in f['article_sources']} for s in x['sources'])
        for v in f['deltas']:
            s=next(s for s in x['sections'] if s['id']==v['section_id'])
            assert not set(s['source_keys'])&set(v['source_keys']) and not set(s['paragraphs'])&set(v['paragraphs'])
        return x
    for v in f['deltas']:
        section=next(s for s in x['sections'] if s['id']==v['section_id'])
        remove_block(section['paragraphs'],v['paragraphs'])
        remove_block(section['source_keys'],v['source_keys'])
    for v in f['article_sources']:remove_one(x['sources'],'id',v)
    for v in f['claims']:remove_one(x['topic_source_claims'],'claim_id',v)
    return x
