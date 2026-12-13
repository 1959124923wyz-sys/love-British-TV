"""Exact T011-1 editorial replacement; legacy snapshots remain untouched."""
import copy,hashlib,json
from pathlib import Path
raw=Path('.github/qa/editor141-burma-rice-reader-copy.json').read_bytes()
def blob(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
assert blob(raw)=='4afa17e61b3de8cef6f80424259645f1682ba0d5'
f=json.loads(raw)
def section(doc):
    rows=[s for s in doc['sections'] if s['id']==f['section']]
    assert len(rows)==1
    return rows[0]
def restore_article(doc):
    x=copy.deepcopy(doc)
    if x['id']!=f['story_id']:return x
    s=section(x)
    if s['paragraphs']!=f['after']:return x
    assert blob((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())==f['revised_blob']
    s['paragraphs']=copy.deepcopy(f['before'])
    assert blob((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())==f['original_blob']
    return x
def assert_section(p,s):
    if s!=f['section']:return False
    text=p.locator('#story-section-'+s).inner_text()
    for paragraph in f['after']:
        assert paragraph in text,(s,paragraph)
    return True
