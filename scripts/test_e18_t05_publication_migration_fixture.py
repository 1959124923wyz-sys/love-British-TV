#!/usr/bin/env python3
"""No production writes. Exercise a hypothetical T05 release in a detached temporary worktree."""
import argparse
import copy
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen
from contextlib import contextmanager

ROOT=Path(__file__).resolve().parents[1]
CANDIDATE=ROOT/'docs/research/E18_T05_PUBLICATION_MIGRATION_CANDIDATE_20261206.json'
C=json.loads(CANDIDATE.read_text(encoding='utf-8'))
PIN=C['frozen_commit']; TOPIC=C['topic_id']
ARTICLE=C['proposed_registry_fields']['article_file']
DATA='data/stories/serial/chronology-preview-garifuna-1763-1797.json'
GEO='research/continuity/1763-1797-garifuna/BRITISH_GARIFUNA_EXILE_LAND_CONTROL_TRANSITIONS.json'
INDEX='data/stories/serial/index.json'
PREVIEW='data/stories/serial/preview-18c-index.json'
CONTRACT='scripts/test_serial_story_contract.js'
GATE='scripts/browser_e18_t05_publication_gate.py'
ROATAN='E18C-GAR-1797-APR-ROATAN-ARRIVE'
TRUJILLO='E18C-GAR-1797-TRUJILLO-REBUILD'

def git(*args,cwd=ROOT):
    return subprocess.check_output(['git',*args],cwd=cwd)
def read(root,path): return json.loads((root/path).read_bytes())
def write(root,path,obj):
    (root/path).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def drop(obj,*keys): return {k:v for k,v in obj.items() if k not in keys}
def run(root,*args):
    print('FIXTURE COMMAND:', ' '.join(map(str,args)),flush=True)
    subprocess.run(list(map(str,args)),cwd=root,check=True)
def digest(b): return hashlib.sha256(b).hexdigest()
def exact_replace(text,old,new):
    assert text.count(old)==1, 'migration anchor changed: '+old[:100]
    return text.replace(old,new,1)
def check_pending(root):
    a,d,idx=read(root,ARTICLE),read(root,DATA),read(root,INDEX)
    assert (a['publication_status'],a['publication_review'],a['publication_approval'])==('research_only','not_submitted','not_submitted')
    assert (d['publication']['status'],d['publication']['review'])==('research_only','not_submitted')
    assert all(x['publication_status']=='research_only' for x in d['events'])
    assert not any(t['id']==TOPIC for t in idx['topics'])
    assert all(x['review_status']=='not_submitted' for x in a['topic_source_claims'])
    assert len(a['sections'])==26 and sum(len(s['paragraphs']) for s in a['sections'])==79
    assert len(a['sources'])==len(d['sources'])==28
    links=[m for s in a['sections'] for p in s['paragraphs'] for m in re.findall(r'\[\[([^|\]]+)\|[^\]]+\]\]',p)]
    assert len(links)==len(set(links))==23
    assert set(links)==set(a['related_event_ids'])=={x['id'] for x in d['events']}
    assert [{'id':x['id'],'year':x['year'],'lat':x['lat'],'lng':x['lng']} for x in d['events']]==C['point_years']
    assert sum(x['lat'] is not None for x in d['events'])==13
    assert not any(d[k] for k in ['places','routes','colonial_polygons'])
    assert d['publication']['actual_control_polygons_approved']==0
    assert d['statistics']['verified_all_detainee_deaths'] is None
    assert d['statistics']['verified_military_killings'] is None
    assert d['statistics']['verified_english_actual_area_sqkm'] is None
    assert d['provenance']['original_candidate_ids']==9 and d['provenance']['original_A_keys']==5
    preview=read(root,PREVIEW)
    row=next(t for t in preview['stories'] if t['id']==TOPIC)
    assert row['status']=='research_preview' and row['publication_review']=='not_submitted'
    assert row['event_ids']==a['related_event_ids']
    geo=read(root,GEO)
    assert len(geo['transitions'])==23 and all(not t['polygon_allowed'] and t['area_sqkm'] is None for t in geo['transitions'])
    print('PASS pending fixture: exact 26 sections/79 paragraphs/28 sources/23 events/13 points; no approval or polygon',flush=True)
    return a,d,idx

def activate_simulation(root):
    # ONLY in the disposable worktree. The JSON candidate contains no approved flags.
    a,d,idx=check_pending(root)
    original_a,original_d,original_idx=copy.deepcopy((a,d,idx))
    preview_bytes=(root/PREVIEW).read_bytes()
    a.update(schema='atlas-major-story-v1',publication_status='published',publication_review='approved',publication_approval='approved',editorial_status='published')
    for claim in a['topic_source_claims']: claim['review_status']='approved'
    d['editorial_status']='published'
    d['publication'].update(status='published',review='approved')
    for event in d['events']:
        event.update(publication_status='published',editorial_status='published')
        event['significance']['review_status']='approved'
    entry=copy.deepcopy(C['proposed_registry_fields'])
    entry.update(status='published',publication_review='approved')
    idx['topics'].append(entry)
    write(root,ARTICLE,a);write(root,DATA,d);write(root,INDEX,idx)
    assert drop(a,'schema','publication_status','publication_review','publication_approval','editorial_status','topic_source_claims')==drop(original_a,'schema','publication_status','publication_review','publication_approval','editorial_status','topic_source_claims')
    for n,o in zip(a['topic_source_claims'],original_a['topic_source_claims']):
        assert drop(n,'review_status')==drop(o,'review_status')
    assert drop(d,'editorial_status','publication','events')==drop(original_d,'editorial_status','publication','events')
    assert drop(d['publication'],'status','review')==drop(original_d['publication'],'status','review')
    for n,o in zip(d['events'],original_d['events']):
        assert drop(n,'publication_status','editorial_status','significance')==drop(o,'publication_status','editorial_status','significance')
        assert drop(n['significance'],'review_status')==drop(o['significance'],'review_status')
    assert idx['topics'][:-1]==original_idx['topics']
    assert drop(idx,'topics')==drop(original_idx,'topics')
    assert (root/PREVIEW).read_bytes()==preview_bytes
    # T05 only: the existing loader accepts either its existing research tuple
    # or an exact published tuple backed by the corresponding approved registry row.
    app=(root/'app.js').read_text(encoding='utf-8')
    start=app.index('// 18th T05 British forced Garifuna displacement')
    end=app.index('// Nineteenth T06',start)
    block=app[start:end]
    old="if(ds.schema!=='atlas-18c-garifuna-forced-deportation-v1'||ds.editorial_status!=='research_preview_not_published'||"
    new="""const research=ds.editorial_status==='research_preview_not_published'&&ds.publication?.status==='research_only'&&ds.publication?.review==='not_submitted';
    let published=false;
    if(ds.editorial_status==='published'&&ds.publication?.status==='published'&&ds.publication?.review==='approved'){
     const rr=await fetch('data/stories/serial/index.json',{cache:'no-store'});
     if(!rr.ok)throw new Error('T05 publication registry unavailable');
     const reg=await rr.json(),rows=(reg.topics||[]).filter(t=>t.id==='"""+TOPIC+"""');
     const ids=new Set(e.map(x=>x.id));
     published=reg.schema==='atlas-serial-stories-v1'&&rows.length===1&&rows[0].status==='published'&&rows[0].publication_review==='approved'&&rows[0].article_file==='"""+ARTICLE+"""'&&Array.isArray(rows[0].event_ids)&&rows[0].event_ids.length===23&&new Set(rows[0].event_ids).size===23&&ids.size===23&&rows[0].event_ids.every(id=>ids.has(id));
    }
    if(ds.schema!=='atlas-18c-garifuna-forced-deportation-v1'||(!research&&!published)||"""
    block=exact_replace(block,old,new)
    block=exact_replace(block,"x.publication_status!=='research_only'||","x.publication_status!==(published?'published':'research_only')||")
    (root/'app.js').write_text(app[:start]+block+app[end:],encoding='utf-8')
    # Existing strict allowlist: add exactly one ID in the temporary copy.
    contract=(root/CONTRACT).read_text(encoding='utf-8')
    marker="].sort() ,'only explicitly editor-audited completed story stages may publish'"
    contract=exact_replace(contract,marker,",'"+TOPIC+"']"+marker[1:])
    (root/CONTRACT).write_text(contract,encoding='utf-8')
    assert (root/PREVIEW).read_bytes()==preview_bytes
    print('SIMULATION ONLY: single T05 registry row, article schema and state tuple; original source/geometry/body immutable',flush=True)

@contextmanager
def server(root):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    url=f'http://127.0.0.1:{port}/'
    log=root.parent/'fixture-http.log'
    with log.open('ab') as output:
        proc=subprocess.Popen([sys.executable,'-m','http.server',str(port),'--bind','127.0.0.1','--directory',str(root)],stdout=output,stderr=output)
        try:
            for _ in range(100):
                try:
                    with urlopen(url+'data/stories/serial/index.json',timeout=1):break
                except OSError:time.sleep(.1)
            else:raise RuntimeError('fixture server did not start')
            yield url
        finally:
            proc.terminate()
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()

def browser_gate(root,url,mode):
    # The old publication test uses the label PUBLIC_ACCEPTANCE_PASS; explicitly
    # relabel stdout so a fixture run can never be misreported as live acceptance.
    p=subprocess.run([sys.executable,GATE,'--base-url',url,'--mode',mode],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    print(p.stdout.replace('PUBLIC_ACCEPTANCE_PASS','SIMULATED_FIXTURE_PASS_NOT_PRODUCTION'),flush=True)
    p.check_returncode()

def browser_snapshot(root,url,active):
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.common.by import By
    opts=Options()
    for flag in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):opts.add_argument(flag)
    driver=webdriver.Chrome(options=opts);wait=WebDriverWait(driver,150)
    js=driver.execute_script
    rows=read(root,PREVIEW)['stories']
    targets=[{'id':x['id'],'event':x['event_ids'][0]} for x in rows if x['id']!=TOPIC]
    sentinel=next(t['event'] for t in targets if t['id'].startswith('E18-T24-'))
    review_sentinel=next(t['event'] for t in targets if t['id'].startswith('E18-T06-'))
    results={}
    try:
        for query in ('','&review18c=1','&review19c=1'):
            driver.get(url+'?year=1797'+query)
            wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')",sentinel))
            if query:wait.until(lambda _:js("return window.HistoryStories.isLinkedEvent({id:arguments[0]},'event')",review_sentinel))
            # Compare each other preview's own entry, not merely whether a
            # different topic happens to use the same event.
            results[query]=js("""return arguments[0].map(t=>({id:t.id,count:(window.HistoryStories.eventLinkMarkup({id:t.event},'event').split('data-story-open="'+t.id+'"').length-1)}))""",targets)
            for event in (ROATAN,TRUJILLO):
                count=js("""return window.HistoryStories.eventLinkMarkup({id:arguments[0]},'event').split('data-story-open="'+arguments[1]+'"').length-1""",event,TOPIC)
                assert count==(1 if active or query else 0),(query,event,count)
                assert js("return window.atlasStoryBridge.activeHasEvent(arguments[0])",event)
            actual=js("""return arguments[0].map(p=>{const x=window.atlasStoryBridge.eventById(p.id);return x&&{id:x.id,year:x.year,lat:x.lat??null,lng:x.lng??null}})""",C['point_years'])
            assert actual==C['point_years'],(query,'runtime event/point preservation')
            print('PASS FIXTURE registrations:',query or 'ordinary',len(targets),'other preview topics; 23 original events',flush=True)
        return results
    finally:driver.quit()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--browser',action='store_true')
    ap.add_argument('--report-dir',type=Path)
    args=ap.parse_args()
    assert C['candidate_state']=='pending_formal_approval' and not C['production_entry_enabled']
    assert all(v is None for v in C['approval_record'].values())
    assert C['review_recommendation']['formal_approval'] is False
    # Refuse to operate on a source checkout that already contains this published row.
    assert not any(t['id']==TOPIC for t in read(ROOT,INDEX)['topics'])
    assert read(ROOT,ARTICLE)['publication_review']=='not_submitted'
    protected=[ARTICLE,DATA,INDEX,PREVIEW,'app.js',CONTRACT,GEO]
    before={p:digest((ROOT/p).read_bytes()) for p in protected}
    head=git('rev-parse','HEAD').decode().strip()
    status=git('status','--porcelain','--untracked-files=no')
    for path,blob in C['frozen_git_blobs'].items():
        assert git('rev-parse',PIN+':'+path).decode().strip()==blob,path
    print('PASS frozen Git object identities:',len(C['frozen_git_blobs']),PIN,flush=True)
    with tempfile.TemporaryDirectory(prefix='atlas-t05-isolated-') as tmp:
        root=Path(tmp)/'worktree'
        git('worktree','add','--detach',str(root),head)
        try:
            for p in C['overlay_paths']:
                target=root/p;target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(git('show',PIN+':'+p))
                assert git('hash-object',str(target)).decode().strip()==C['frozen_git_blobs'][p]
            for p in ('research/18c/consolidated/series/T05.json','research/18c/consolidated/COMPLETE_1126_ARCHIVE_CROSSWALK.csv','research/18c/consolidated/18C_Consolidated_Research_Handoff_20261108.zip'):
                assert git('hash-object',str(root/p)).decode().strip()==C['frozen_git_blobs'][p]
            check_pending(root)
            run(root,'node','scripts/test_18c_garifuna_deportation_map.js')
            run(root,sys.executable,'scripts/audit_18c_garifuna_original_A_sources.py')
            run(root,'node',CONTRACT)
            if args.browser:
                with server(root) as url:
                    browser_gate(root,url,'blocked')
                    old=browser_snapshot(root,url,False)
            activate_simulation(root)
            run(root,'node','--check','app.js')
            run(root,'node',CONTRACT)
            if args.browser:
                with server(root) as url:
                    browser_gate(root,url,'published')
                    new=browser_snapshot(root,url,True)
                    assert old==new,'another preview registration changed'
                # Roll back ALL temporary changes to the frozen, unapproved tuple
                # and rerun the true ordinary gate, not a simulated success label.
                for p in (INDEX,PREVIEW,'app.js',CONTRACT):
                    (root/p).write_bytes(git('show',head+':'+p))
                for p in (ARTICLE,DATA):
                    (root/p).write_bytes(git('show',PIN+':'+p))
                check_pending(root)
                with server(root) as url:
                    browser_gate(root,url,'blocked')
                print('PASS fixture withdrawal: ordinary two entries blocked again; other original entries preserved',flush=True)
        finally:
            if args.report_dir:
                args.report_dir.mkdir(parents=True,exist_ok=True)
                if (root/'browser-smoke-results').exists():
                    shutil.copytree(root/'browser-smoke-results',args.report_dir/'browser-smoke-results',dirs_exist_ok=True)
                if (root.parent/'fixture-http.log').exists():shutil.copy2(root.parent/'fixture-http.log',args.report_dir/'fixture-http.log')
            git('worktree','remove','--force',str(root))
    assert {p:digest((ROOT/p).read_bytes()) for p in protected}==before
    assert git('status','--porcelain','--untracked-files=no')==status
    assert git('rev-parse','HEAD').decode().strip()==head
    print('PASS source checkout unmodified; PENDING_FORMAL_APPROVAL; no production entry enabled',flush=True)

if __name__=='__main__':main()
