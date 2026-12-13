"""Fixed additional Ceylon market records; reuse source IDs, never sort actual rows."""
import json,hashlib,copy
from pathlib import Path
raw=Path('.github/qa/editor139-ceylon-island-markets-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='295070d9f07809da1cb1b03b8b341c1b5cd937f3'
f=json.loads(raw)
def checked_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id'] in f['route_ids']]
    if not routes:return []
    assert routes==f['routes']
    assert [s for s in catalog['sources'] if s['id'] in {q['id'] for q in f['reused_sources']}]==f['reused_sources']
    return routes
def checked_public_rows(rows,catalog):
    routes=checked_routes(catalog)
    assert [x for x in rows if x['route']['id'] in f['route_ids']]==[{'year':r['year'],'mode':'rolling4','route':r} for r in routes]
    return {r['id'] for r in routes}
editorial=json.loads(Path('.github/qa/editor142-ceylon-encyclopedia-delta.json').read_text(encoding='utf8'))
def restore_editorial(article,required=False):
    import subprocess
    x=copy.deepcopy(article)
    if x['id']!=editorial['story_id']:return x
    if not required and x['lead']==editorial['lead']['before']:return x
    assert x['lead']==editorial['lead']['after']
    x['lead']=editorial['lead']['before']
    for v in editorial['sections']:
        sections=[s for s in x['sections'] if s['id']==v['id']]
        assert len(sections)==1 and sections[0]['paragraphs']==v['after'],v['id']
        sections[0]['paragraphs']=copy.deepcopy(v['before'])
    historical=json.loads(subprocess.check_output(['git','show',editorial['baseline']+':'+editorial['article_file']]))
    assert x==historical,'only approved T18 prose delta'
    return x
def restore_article(article):
    x=restore_editorial(article)
    if x['id']!=f['story_id']:return x
    ids={q['claim_id'] for q in f['claims']}
    active=[c for c in x['topic_source_claims'] if c.get('claim_id') in ids]
    if not active:
        for v in f['deltas']:
            s=next(s for s in x['sections'] if s['id']==v['section_id'])
            assert not set(s['paragraphs'])&set(v['paragraphs'])
        return x
    assert active==f['claims']
    def remove_block(items,block):
        if not block:return
        hits=[i for i in range(len(items)) if items[i:i+len(block)]==block]
        assert len(hits)==1
        del items[hits[0]:hits[0]+len(block)]
    for v in f['deltas']:
        s=next(s for s in x['sections'] if s['id']==v['section_id'])
        remove_block(s['paragraphs'],v['paragraphs'])
        remove_block(s['source_keys'],v['source_keys'])
    x['topic_source_claims']=[c for c in x['topic_source_claims'] if c.get('claim_id') not in ids]
    return x
