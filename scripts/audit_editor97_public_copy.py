#!/usr/bin/env python3
"""Editor97 exact-change guard and non-destructive full-scope candidate inventory."""
import collections, json, re, subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'data/stories/serial'
OUT=ROOT/'browser-smoke-results'
OUT.mkdir(exist_ok=True)
MAN='docs/qa/editor97-public-copy-1800-1999-exact-edits.json'
def load(p):
    return json.loads(p.read_text(encoding='utf-8'))
def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT,text=True,encoding='utf-8')
m=load(ROOT/MAN)
base=m['base']
idx=load(D/'index.json')['topics']
deferred={t['id'] for t in m['deferred_topics']}
deferred_paths={t['path'] for t in m['deferred_topics']}
blocked_events={eid for t in idx if t['id'] in deferred for eid in t.get('event_ids',[])}
byfile=collections.defaultdict(list)
for e in m['edits']:
    byfile[e['path']].append(e)
qa={MAN,'docs/qa/EDITOR97_PUBLIC_COPY_1800_1999.md','scripts/audit_editor97_public_copy.py','scripts/browser_editor97_public_copy.py','.github/workflows/editor97-public-copy-1800-1999.yml','scripts/editor97_exact_copy.cjs','scripts/test_palawa_guide.cjs','scripts/test_indian_ocean_primary_767.cjs','scripts/test_historical_routes_batch01.cjs','scripts/test_t20_fiscal_reader_edit.cjs','.github/workflows/t074-child-migration-editorial.yml','.github/workflows/t20-fiscal-reader-edit.yml'}
changed=set(git('diff','--name-only',base,'HEAD').splitlines())
expected_paths=set(byfile)|qa
# Keep the isolated path proof strict on #845. On a deliberately separate combined
# PR the original isolated proof remains fixed; this specialist check owns only
# its exact paths, and does not authorize the other editors' changes.
if __import__('os').environ.get('EDITOR97_INTEGRATED')=='true':
    isolated='b64e5128fa234bce98191522c19208ca79fca21c'
    historical=set(git('diff','--name-only',base,isolated).splitlines())
    assert historical==expected_paths-{'.github/workflows/t20-fiscal-reader-edit.yml'}, historical
    assert expected_paths<=changed, expected_paths-changed
    print('EDITOR97_INTEGRATION_OTHER_PATHS_NOT_CERTIFIED='+json.dumps(sorted(changed-expected_paths),ensure_ascii=False))
else:
    assert changed==expected_paths, (changed-expected_paths,expected_paths-changed)
anchor=re.compile(r'\[\[[^\]]+\]\]')
def val(obj,key):
    return obj[int(key)] if isinstance(obj,list) else obj[key]
for path,edits in byfile.items():
    assert path.startswith('data/stories/serial/') and path not in deferred_paths
    expected=json.loads(git('show',base+':'+path))
    for e in edits:
        loc=e['locator']; key=loc[-1]
        if 'event_id' in e:
            assert re.fullmatch(r'data/stories/serial/chronology-(?:18|19)\d\d-(?:18|19)\d\d\.json',path)
            assert len(loc)==3 and loc[0]=='events' and key in {'name','description','short_description'}
            assert expected['events'][int(loc[1])]['id']==e['event_id'] and e['event_id'] not in blocked_events
        else:
            assert re.fullmatch(r'data/stories/serial/e(?:19|20)-.*\.json',path)
            assert (loc==['geography_guide','summary'] or
                    len(loc)==4 and loc[:2]==['geography_guide','places'] and key in {'label','note'} or
                    len(loc)==3 and loc[0]=='sections' and key=='heading' or
                    len(loc)==4 and loc[0]=='sections' and loc[2]=='paragraphs' or
                    len(loc)==3 and loc[0]=='sources' and key=='label'),loc
        obj=expected
        for k in loc[:-1]:
            obj=val(obj,k)
        assert val(obj,key)==e['old'],(path,loc)
        assert e['old']!=e['new'] and e['new'].strip()
        assert anchor.findall(e['old'])==anchor.findall(e['new']),(path,loc,'anchor changed')
        if isinstance(obj,list):
            obj[int(key)]=e['new']
        else:
            obj[key]=e['new']
    assert expected==load(ROOT/path),path
print('PASS exact field changes:',len(m['edits']),'files:',len(byfile),'deferred event IDs:',len(blocked_events),flush=True)

# Mirror normal reader registration, not the archive status alone.
def public(t):
    if t['status']=='published' and t.get('publication_review')=='approved':
        return 'approved'
    if t['status']=='editorial_review' and t.get('publication_review')=='not_submitted':
        if t['id'].startswith('E20-') and t.get('public_preview') is True:
            return 'public-preview'
        if not t.get('review_entry_required') and 1820<=t.get('review_chapter_start',0)<=1990:
            return 'chapter-entry'
    return 'review-only'

# Reuse existing Atlas46 broad candidate groups, plus additional process language.
# These are leads, not a ban list. Historical legal distinctions and uncertainty stay.
broad=load(OUT/'atlas46-editorial-copy-audit.json')
hits_by=collections.defaultdict(list)
for h in broad['findings']:
    hits_by[(h['file'],h['where'])].append(h)
extra=re.compile(r'审稿|编审|复核尚未完成|公开初稿|研究初稿|不绘|不画|不标|不划边界|地图标|地图上哪些|地图点|参考点|参考位置|仅作.{0,8}(?:定位|参照|参考|示意)|不代表|不意味着|不能据此|不应|不得|本专题|本展|待核|候审|仅供|复用.{0,8}(?:地图|点位|T\d+)|精确航路')
def scan(path,fields):
    candidates=[]
    for loc,value,identity in fields:
        if not isinstance(value,str):
            continue
        where='$'+''.join('['+k+']' if k.isdigit() else '.'+k for k in loc)
        broad_hits=hits_by.get((path,where),[])
        if broad_hits or extra.search(value):
            candidates.append({'locator':loc,'identity':identity,'text':value,
                'atlas46_groups':sorted({g for h in broad_hits for g in h['groups']}),
                'additional_hits':sorted(set(extra.findall(value)))})
    return candidates
def article_fields(a):
    fields=[]
    def add(loc,v):
        fields.append((loc,v,a.get('id')))
    for k in ['title','subtitle','lead','region']:
        add([k],a.get(k))
    g=a.get('geography_guide') or {}
    add(['geography_guide','summary'],g.get('summary'))
    for i,p in enumerate(g.get('places',[])):
        for k in ['label','note']:
            add(['geography_guide','places',str(i),k],p.get(k))
    for i,s in enumerate(a.get('sections',[])):
        add(['sections',str(i),'heading'],s.get('heading'))
        for j,v in enumerate(s.get('paragraphs',[])):
            add(['sections',str(i),'paragraphs',str(j)],v)
    for i,s in enumerate(a.get('sources',[])):
        add(['sources',str(i),'label'],s.get('label'))
    return fields
topics=[]
for t in idx:
    if not t['id'].startswith(('E19-','E20-')) or not t.get('article_file'):
        continue
    path=t['article_file']
    a=load(ROOT/path)
    fields=article_fields(a)
    # Registry title is reader-facing but index is expressly outside this batch.
    candidates=scan(path,fields)
    if extra.search(t.get('title','')):
        candidates.append({'locator':['index','title'],'identity':t['id'],'text':t['title'],'out_of_scope':'index'})
    topics.append({'id':t['id'],'path':path,'entry':public(t),'deferred':t['id'] in deferred,
        'field_count':sum(isinstance(v,str) for _,v,_ in fields),'edited_fields':len(byfile.get(path,[])),
        'candidates':candidates})
decades=[]
for file in sorted(D.glob('chronology-*.json')):
    if not re.fullmatch(r'chronology-(?:18|19)\d\d-(?:18|19)\d\d\.json',file.name):
        continue
    data=load(file); path=file.relative_to(ROOT).as_posix()
    fields=[]
    for i,e in enumerate(data['events']):
        for k in ['name','title','description','short_description']:
            fields.append((['events',str(i),k],e.get(k),e['id']))
    for i,s in enumerate(data.get('sources',[])):
        fields.append((['sources',str(i),'label'],s.get('label'),s['id']))
    candidates=scan(path,fields)
    for h in candidates:
        h['deferred_event']=h['identity'] in blocked_events
    decades.append({'path':path,'event_count':len(data['events']),'field_count':sum(isinstance(v,str) for _,v,_ in fields),
        'edited_fields':len(byfile.get(path,[])),'candidates':candidates})
result={'base':base,'head':git('rev-parse','HEAD').strip(),'scope_note':'ordinary registry candidates, not exhaustive browser visits; broad matches require human classification',
    'topics':topics,'chronologies':decades,'runtime_handoff':[
        {'path':'js/history-stories.js','surface':'public preview entry and article header','text':'公开初稿 · 史料独立复核尚未完成'},
        {'path':'js/history-stories.js','surface':'guide hint','text':'没有可靠坐标的地点仅提供文字导读。'},
        {'path':'js/history-stories.js','surface':'full title details and chronology title attribute','text':'registry/title renderer and raw event name are separate visible routes'}]}
(OUT/'editor97-full-scope.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
counts=collections.Counter(t['entry'] for t in topics)
md=['# Editor97 1800–1999 inventory','', '候选命中不是最终判定；保留历史否定、法律争议和来源异文。','', '## 专题及细档（含明确避让）',
    '| ID | ordinary entry | deferred | fields | edited | remaining candidates |','|---|---|---:|---:|---:|---:|']
for t in topics:
    md.append('| {id} | {entry} | {deferred} | {field_count} | {edited_fields} | {n} |'.format(**t,n=len(t['candidates'])))
md+=['','## 19份年表','| file | events | fields | edited | candidates |','|---|---:|---:|---:|---:|']
for d in decades:
    md.append('| {path} | {event_count} | {field_count} | {edited_fields} | {n} |'.format(**d,n=len(d['candidates'])))
md+=['','## 候选原文与位置（逐项人工裁决）']
for t in topics+decades:
    if t['candidates']:
        md+=['','### '+t['path']]
        for h in t['candidates']:
            md.append('- '+h['identity']+' / '+'.'.join(h['locator'])+'：'+h['text'].replace('\n',' '))
(OUT/'editor97-full-scope.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
print('EDITOR97_SCOPE='+json.dumps({'topics':dict(counts),'deferred':sum(t['deferred'] for t in topics),'topic_candidates':sum(len(t['candidates']) for t in topics),'chronologies':len(decades),'events':sum(d['event_count'] for d in decades),'event_candidates':sum(len(d['candidates']) for d in decades)},ensure_ascii=False),flush=True)
