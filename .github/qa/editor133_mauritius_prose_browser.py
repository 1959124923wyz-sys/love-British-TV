"""Validate the exact new prose through existing real browser route/reader gates."""
import copy,json,hashlib,re
from pathlib import Path
raw=Path('.github/qa/editor133-mauritius-prose.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='dbd1075f2df44401ae278857013dff157d67f2c8'
F=json.loads(raw)
def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def serialize(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
MC=json.loads(Path('.github/qa/editor141-round2-joint-manifest.json').read_bytes())['mauritius_correction']
assert MC['path']==F['path'] and MC['section']=='T03-18' and MC['insert_paragraph_index']==1 and MC['delete_paragraph_index']==3
assert MC['source_id']=='LR11-MU-PORT' and MC['source_url']=='https://aapravasi.govmu.org/aapravasi/?page_id=821'
assert MC['fixture_blob']==blob(raw) and MC['prior_blob']==F['after_blob']
def restore_correction(doc):
    x=copy.deepcopy(doc)
    assert blob(serialize(x))==MC['corrected_blob']
    section=next(q for q in x['sections'] if q['id']==MC['section'])
    sources=[q for q in x['sources'] if q['id']==MC['source_id']]
    assert len(sources)==1 and sources[0]['url']==MC['source_url'] and sources[0]['access']==MC['source_after']
    i,j=MC['insert_paragraph_index'],MC['delete_paragraph_index']
    assert section['paragraphs'][i].startswith(MC['insert']+'[[E19-T03-1849-PORTLOUIS-DEPOT|')
    assert MC['delete'] not in section['paragraphs'][j]
    assert section['source_keys'][-1]==MC['source_id'] and section['source_keys'].count(MC['source_id'])==1
    section['paragraphs'][i]=section['paragraphs'][i][len(MC['insert']):]
    section['paragraphs'][j]+=MC['delete']
    section['source_keys'].pop();sources[0]['access']=MC['source_before']
    assert blob(serialize(x))==F['after_blob']
    assert section==next(q for q in F['sections'] if q['id']==MC['section'])['after']
    return x
article=Path(F['path']).read_bytes()
assert blob(article)==MC['corrected_blob']
live=json.loads(article);restored=restore_correction(live)
assert serialize(live)==article
# Original fixture stays frozen; only the validated reader-facing T03-18
# expectation is projected, all other sections and anchors stay unchanged.
SECTIONS={q['id']:copy.deepcopy(q) for q in F['sections']}
SECTIONS[MC['section']]['after']=next(q for q in live['sections'] if q['id']==MC['section'])
def assert_section_copy(page,sid,old_paragraphs=()):
    q=SECTIONS[sid]
    assert all(t in q['before']['paragraphs'] for t in old_paragraphs),(sid,'old fixture not recognized')
    section=page.locator('#story-section-'+sid)
    body=re.sub(r'\s+','',section.inner_text())
    if sid==MC['section']:
        assert MC['delete'] not in section.inner_text()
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
