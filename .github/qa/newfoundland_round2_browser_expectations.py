"""Exact reviewed Newfoundland reader delta for original browser checks."""
import copy,hashlib,json
from pathlib import Path
raw=Path('.github/qa/editor130-newfoundland-revision.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='0ba8de491f9dcffc2a9565b4eb0b388abc2bfefd'
f=json.loads(raw)
ids={s['id'] for s in f['added_sources']}
claim=f['added_claim']
changed={p for row in f['sections'] for i,p in enumerate(row['after']) if p!=row['before'][i]}
def present(a):
    return a and a['id']==f['story_id'] and (any(c['claim_id']==claim['claim_id'] for c in a['topic_source_claims']) or any(s['id'] in ids for s in a['sources']) or any(ids.intersection(s['source_keys']) or changed.intersection(s['paragraphs']) for s in a['sections']))
def restore_article(doc):
    if not present(doc):return doc
    a=copy.deepcopy(doc)
    for row in f['sections']:
        sections=[s for s in a['sections'] if s['id']==row['id']]
        assert len(sections)==1,row['id']
        s=sections[0]
        assert s['paragraphs']==row['after'] and s['source_keys']==row['after_source_keys'],row['id']
        s['paragraphs']=copy.deepcopy(row['before']);s['source_keys']=copy.deepcopy(row['before_source_keys'])
    n=len(f['added_sources'])
    assert a['sources'][-n:]==f['added_sources'] and a['topic_source_claims'][-1]==claim
    del a['sources'][-n:];a['topic_source_claims'].pop()
    data=(json.dumps(a,ensure_ascii=False,indent=2)+'\n').encode()
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==f['baseline_blob']
    return a
def expected_paragraphs(delta,story):
    old=delta['append_paragraphs']
    if not present(story):return old
    restore_article(story)
    if delta['story_id']!=f['story_id']:return old
    row=next(s for s in f['sections'] if s['id']==delta['section_id'])
    assert all(p in row['before'] for p in old),delta['route_id']
    # Old evidence was integrated across the complete original paragraph block.
    # Require all revised evidence paragraphs (the original inline event text stays separate).
    return [p for p,b in zip(row['after'],row['before']) if p!=b]
def revised_paragraphs(section):
    row=next(s for s in f['sections'] if s['id']==section)
    return [p for p,b in zip(row['after'],row['before']) if p!=b]
