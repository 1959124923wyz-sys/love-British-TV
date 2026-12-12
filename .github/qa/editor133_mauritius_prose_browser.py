"""Validate the exact new prose through existing real browser route/reader gates."""
import json,hashlib,re
from pathlib import Path
raw=Path('.github/qa/editor133-mauritius-prose.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='dbd1075f2df44401ae278857013dff157d67f2c8'
F=json.loads(raw)
article=Path(F['path']).read_bytes()
assert hashlib.sha1(b'blob '+str(len(article)).encode()+b'\0'+article).hexdigest()==F['after_blob']
SECTIONS={q['id']:q for q in F['sections']}
def assert_section_copy(page,sid,old_paragraphs=()):
    q=SECTIONS[sid]
    assert all(t in q['before']['paragraphs'] for t in old_paragraphs),(sid,'old fixture not recognized')
    section=page.locator('#story-section-'+sid)
    body=re.sub(r'\s+','',section.inner_text())
    cursor=0
    for paragraph in q['after']['paragraphs']:
        for piece in re.split(r'\[\[([^|]+)\|([^\]]+)\]\]',paragraph):
            # Anchor ids are attributes, their reader labels remain visible.
            if not piece or re.fullmatch(r'E19-[A-Za-z0-9-]+',piece):continue
            token=re.sub(r'\s+','',piece)
            at=body.find(token,cursor)
            assert at>=0,(sid,token,body)
            cursor=at+len(token)
        for eid in re.findall(r'\[\[([^|]+)\|',paragraph):
            assert section.locator('[data-story-event="'+eid+'"]').count()==1,(sid,eid)
