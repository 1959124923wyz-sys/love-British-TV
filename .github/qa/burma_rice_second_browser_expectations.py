"""Exact second Burma rice evidence, independently validated before older comparisons."""
import copy,hashlib,json
import burma_rice_reader_copy_browser_expectations as reader_copy
import east_africa_trade_browser_expectations as east
from pathlib import Path
raw=Path('.github/qa/editor128-burma-rice-second-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='4e8637f8f845d86c5c300828230f76a0b8e8056f'
f=json.loads(raw);ids=set(f['route_ids']);source_ids={s['id'] for s in f['sources']}
def checked_routes(catalog):
    rows=[r for r in catalog['routes'] if r['id'] in ids];sources=[s for s in catalog['sources'] if s['id'] in source_ids]
    if not rows:
        assert not sources
        return east.checked_routes(catalog)
    assert rows==f['routes'] and sources==f['sources']
    return rows+east.checked_routes(catalog)
def checked_public_rows(rows,catalog):
    routes=[r for r in checked_routes(catalog) if r['id'] in ids]
    assert [r for r in rows if r['route']['id'] in ids]==[{'year':r['year'],'mode':'rolling4','route':r} for r in sorted(routes,key=lambda r:r['year'])]
    return {r['id'] for r in routes}|east.checked_public_rows(rows,catalog)
def restore_catalog(catalog):
    checked_routes(catalog);x=east.restore_catalog(catalog)
    x['routes']=[r for r in x['routes'] if r['id'] not in ids];x['sources']=[s for s in x['sources'] if s['id'] not in source_ids]
    return x

def restore_article(article):
    x=reader_copy.restore_article(article)
    if x['id']!=f['story_id']:return x
    assert x['sources'][-len(f['article_sources']):]==f['article_sources'];del x['sources'][-len(f['article_sources']):]
    assert x['topic_source_claims'][-len(f['claims']):]==f['claims'];del x['topic_source_claims'][-len(f['claims']):]
    for d in f['deltas']:
        s=next(s for s in x['sections'] if s['id']==d['section_id'])
        for k in ('paragraphs','source_keys'):
            assert s[k][-len(d[k]):]==d[k];del s[k][-len(d[k]):]
    return x
