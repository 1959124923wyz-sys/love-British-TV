#!/usr/bin/env python3
"""LR96 local-only technical preview; never edits tracked files or publishes.
Run: python research/editor127-lr96-preview-check.py --repo /path/to/full/clone --out /tmp/lr96-proof
Requires git, node, Python 3.12+, original coast dependencies, Playwright Chromium.
A failed assertion is a failed test, not a publication clearance.
"""
import argparse, hashlib, json, os, subprocess, sys, tarfile, tempfile, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

F = json.loads(Path(__file__).with_name('editor127-lr96-preview.json').read_text(encoding='utf-8'))
IDS = [r['id'] for r in F['routes']]
SID, SEC, EVENT = F['story_id'], F['section_id'], F['original_event']
YEARS = F['preview_years']
CAT = 'data/long-running-routes.json'
CONTRACT = 'js/long-route-contract.js'
# Read withheld numbers only from the separate evidence file; never embed them here.
import re
evidence=Path(__file__).with_name('editor127-lr96-falklands-trade-evidence.md').read_text(encoding='utf-8')
amount_rows=re.findall(r'^\|[^|\n]*→[^|\n]*\|(\d+)\|(\d+)\|',evidence,re.M)
assert len(amount_rows)==2
AMOUNTS=[v for row in amount_rows for n in row for v in (n,format(int(n),','))]
def dump(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def fingerprint(b):
    return hashlib.sha256(b).hexdigest()
def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args])

def fixture_check():
    assert not F['release_authorized'] and YEARS == [1894,1896] and F['excluded_years']==[1895]
    assert len(set(IDS))==2
    assert F['routes'][0]['coords']==list(reversed(F['routes'][1]['coords']))
    for r in F['routes']:
        assert r['valid_years']==YEARS and r['story_links']==[dict(story_id=SID,section_id=SEC,year=1894)]
        assert r['segments'][0][0]==r['coords'][0] and r['segments'][0][-1]==r['coords'][1]
        assert r['dash_only'] and not r['fill_authorized'] and not r['territorial_claim']
        assert r['no_intermediate_stops_implied'] and r['exclude_from_area_aggregation']
        assert all(o['kind']=='trade_confirmed' and o['value'] is None for o in r['annual_records'])
        assert [o['year'] for o in r['annual_records']]==YEARS
    assert all(a not in json.dumps(F['routes'],ensure_ascii=False) for a in AMOUNTS)

def archive(repo, root):
    # Exactly the pinned formal baseline; no checkout or ref changes to the input clone.
    assert git(repo,'rev-parse',F['base']).decode().strip()==F['base']
    with subprocess.Popen(['git','-C',str(repo),'archive','--format=tar',F['base']],stdout=subprocess.PIPE) as p:
        with tarfile.open(fileobj=p.stdout,mode='r|') as t:
            t.extractall(root,filter='data')
        assert p.wait()==0

def prepare(root):
    # Strict production validator MUST reject these withheld-value records.
    # Only a disposable copy has an exception, scoped to the two exact IDs.
    # Do not ever commit this exception or the generated catalog.
    c = root/CAT
    original = json.loads(c.read_text(encoding='utf-8'))
    assert len(original['routes'])==101
    assert not set(IDS)&{r['id'] for r in original['routes']}
    assert not {s['id'] for s in F['sources']}&{s['id'] for s in original['sources']}
    candidate = {**original,'routes':original['routes']+F['routes'],'sources':original['sources']+F['sources']}
    assert candidate['routes'][:-2]==original['routes']
    assert candidate['sources'][:-len(F['sources'])]==original['sources']
    article = root/F['story_file']
    article_sha=fingerprint(article.read_bytes())
    data=json.loads(article.read_text(encoding='utf-8'))
    sec=next(s for s in data['sections'] if s['id']==SEC)
    assert data['id']==SID and sec['primary_event_id']==EVENT
    assert sec['period_start_year']==sec['period_end_year']==1833
    dump(c,candidate)
    # Verify old validator rejects only the isolated missing quantitative-year rule.
    validator = "const a=require('./js/long-route-contract.js');a.validate(require('./data/long-running-routes.json'));"
    check=subprocess.run(['node','-e',validator],cwd=root,capture_output=True,text=True)
    assert check.returncode!=0 and 'qualitative shipment requires independent quantitative trade year LR96-' in check.stderr,check.stderr
    p=root/CONTRACT
    src=p.read_text(encoding='utf-8')
    old="if(r.annual_records.some(o=>o.kind==='trade_confirmed'))check("
    new="if(r.annual_records.some(o=>o.kind==='trade_confirmed')&&!(['LR96-UK-FALKLANDS','LR96-FALKLANDS-UK'].includes(r.id)&&r.annual_records.every(o=>o.kind==='trade_confirmed'&&o.value===null)))check("
    assert src.count(old)==1
    p.write_text(src.replace(old,new),encoding='utf-8')
    subprocess.run(['node','-e',validator],cwd=root,check=True)
    assert fingerprint(article.read_bytes())==article_sha
    print('PASS exact original 101 routes and original T08-4 bytes; strict production contract rejects withheld values; local-only exception applied',flush=True)
    return original, article_sha

def coast_check(root):
    # Use exactly the two independent masks and Mercator edge algorithm from the repository.
    sys.path.insert(0,str(root/'scripts'))
    from audit_historical_routes_batch03_water import coasts
    old=os.getcwd()
    try:
        os.chdir(root)
        masks=coasts()
        assert set(masks)=={'GSHHS-intermediate','Natural-Earth-110m'}
        results=[]
        for name,m in masks.items():
            assert m.overlap_m([[[48,2],[48,3]]])>100000,(name,'positive land control')
            assert m.overlap_m([[[-16.5,-6.5],[-16.5,-5.9]]])<1,(name,'negative sea control')
        for r in F['routes']:
            for i,(a,b) in enumerate(zip(r['segments'][0],r['segments'][0][1:])):
                vals={name:float(m.overlap_m([[a,b]])) for name,m in masks.items()}
                print('LR96_WATER_EDGE',r['id'],i,vals,flush=True)
                assert all(v==0 for v in vals.values()),(r['id'],i,vals)
                results.append(dict(id=r['id'],edge=i,meters=vals))
        return results
    finally:
        os.chdir(old)
        sys.path.pop(0)

# A visible and hit SVG path must agree with the exact reviewed geometry;
# search for a real topmost point of the hit stroke, not a forced locator click.
PIXEL = """id=>{
 const h=document.querySelector('#map [data-route-id="'+id+'"]'),
 v=document.querySelector('#map [data-route-visual-id="'+id+'"]'),
 r=document.getElementById('map').getBoundingClientRect();
 if(!h||!v||!h.getScreenCTM()||!v.getAttribute('stroke-dasharray')||h.getAttribute('d')!==v.getAttribute('d'))return null;
 const l=h.getTotalLength(),m=h.getScreenCTM();
 for(let i=1;i<40;i++){
  const pt=h.getPointAtLength(l*i/40).matrixTransform(m),x=Math.round(pt.x),y=Math.round(pt.y);
  if(x<=r.left+12||x>=r.right-12||y<=r.top+12||y>=r.bottom-12||document.elementFromPoint(x,y)!==h)continue;
  const q=h.ownerSVGElement.createSVGPoint();q.x=x;q.y=y;
  if(h.isPointInStroke(q.matrixTransform(m.inverse())))return {x,y};
 }
 return null;
}"""
PAIR = """([id,g])=>{
 const m=window.__eighteenthSpatialHost.map,
 h=document.querySelector('#map [data-route-id="'+id+'"]'),
 v=document.querySelector('#map [data-route-visual-id="'+id+'"]');
 if(!h||!v||h.getAttribute('d')!==v.getAttribute('d')||!v.getAttribute('stroke-dasharray'))return false;
 const arr=x=>Array.isArray(x)?x.map(arr):[x.lat,x.lng];let a,b;
 m.eachLayer(l=>{if(l.getElement?.()===h)a=arr(l.getLatLngs());if(l.getElement?.()===v)b=arr(l.getLatLngs())});
 return JSON.stringify(a)===JSON.stringify(g)&&JSON.stringify(b)===JSON.stringify(g);
}"""
FRAME = """()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter(),s=m.getSize(),r=m.getContainer().getBoundingClientRect();return {year:atlasStoryBridge.currentYear(),center:[c.lat,c.lng],zoom:m.getZoom(),size:[s.x,s.y],rect:[r.x,r.y,r.width,r.height]};}"""
SETTLED = """()=>{const m=window.__eighteenthSpatialHost.map,w=document.getElementById('workspace'),c=m.getContainer(),s=m.getSize();return !m._animatingZoom&&!m._panAnim?._inProgress&&!w.getAnimations({subtree:true}).some(a=>a.transitionProperty==='grid-template-columns'&&a.playState==='running')&&s.x===c.clientWidth&&s.y===c.clientHeight;}"""

def catalog_check(baseline, candidate, original, device, out):
    # The real bridge enumerates ALL route types, with one row per geometry/source
    # identity (not necessarily per ID). Compare exact ordered old rows, not a
    # subset of IDs; separately freeze the long-running objects and their count.
    from collections import Counter
    def descriptor(row):
        r=row['route']
        return dict(id=r['id'],category=r.get('category'),scope=r.get('route_scope'),
                    kind=r.get('route_kind'),travel_mode=r.get('travel_mode'),
                    year=row['year'],mode=row['mode'])
    def descs(rows):
        return [descriptor(row) for row in rows]
    def key(row):
        return json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(',',':'))
    def difference(a,b):
        # Multiset comparison retains duplicate IDs/geometry variants.
        remaining=Counter(key(row) for row in b)
        result=[]
        for row in a:
            k=key(row)
            if remaining[k]:remaining[k]-=1
            else:result.append(descriptor(row))
        return result
    def long(rows):
        return [row for row in rows if row['route'].get('route_scope')=='long-running']
    old_ids={r['id'] for r in original['routes']}
    expected_ids=old_ids|set(IDS)
    old_long=long(baseline);new_long=long(candidate)
    base_ids={row['route']['id'] for row in old_long}
    candidate_ids={row['route']['id'] for row in new_long}
    full_candidate_ids={row['route']['id'] for row in candidate}
    old_candidate=[row for row in candidate if row['route']['id'] not in IDS]
    added=[row for row in candidate if row['route']['id'] in IDS]
    baseline_legacy=[row for row in baseline if row['route'].get('route_scope')!='long-running']
    candidate_legacy=[row for row in candidate if row['route'].get('route_scope')!='long-running']
    diagnostics=dict(device=device,baseline_count=len(baseline),candidate_count=len(candidate),
        baseline_long_count=len(old_long),candidate_long_count=len(new_long),
        baseline_legacy_count=len(baseline_legacy),candidate_legacy_count=len(candidate_legacy),
        original_assertion_missing=sorted(expected_ids-full_candidate_ids),
        original_assertion_extra=descs([row for row in candidate if row['route']['id'] not in expected_ids]),
        baseline_long_missing=sorted(old_ids-base_ids),baseline_long_extra=sorted(base_ids-old_ids),
        candidate_long_missing=sorted(expected_ids-candidate_ids),candidate_long_extra=sorted(candidate_ids-expected_ids),
        missing_old_rows=difference(baseline,old_candidate),extra_old_rows=difference(old_candidate,baseline),
        missing_legacy_rows=difference(baseline_legacy,candidate_legacy),
        extra_legacy_rows=difference(candidate_legacy,baseline_legacy),
        added_rows=descs(added))
    dump(out/f'{device}-catalog-diff.json',diagnostics)
    print('LR96_CATALOG_DIFF',json.dumps(diagnostics,ensure_ascii=False),flush=True)
    assert len(old_long)==len(old_ids)==101 and base_ids==old_ids,diagnostics
    assert len(new_long)==len(expected_ids)==103 and candidate_ids==expected_ids,diagnostics
    # Full long-running route objects must match on-disk evidence exactly.
    assert {row['route']['id']:row['route'] for row in old_long}=={r['id']:r for r in original['routes']},diagnostics
    assert {row['route']['id']:row['route'] for row in new_long}=={r['id']:r for r in original['routes']+F['routes']},diagnostics
    assert len(added)==2 and {row['route']['id'] for row in added}==set(IDS),diagnostics
    assert all(row['year']==1894 and row['mode']=='rolling4' for row in added),diagnostics
    assert old_candidate==baseline,diagnostics
    assert candidate_legacy==baseline_legacy,diagnostics
    print('PASS LR96_CATALOG exact 101 old + 2 new long-running; every old route row/type/order preserved',device,flush=True)

def browser_check(root,baseline_root,out,original):
    from playwright.sync_api import sync_playwright
    # Bind only to loopback. No public or external deployment.
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/'
    baseline_server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(baseline_root)))
    threading.Thread(target=baseline_server.serve_forever,daemon=True).start()
    baseline_url=f'http://127.0.0.1:{baseline_server.server_port}/'
    results=[]
    try:
      with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
        try:
          for touch in (False,True):
            device='touch' if touch else 'mouse'
            ctx=browser.new_context(viewport={'width':1780,'height':1020},is_mobile=False,has_touch=touch)
            p=ctx.new_page();p.set_default_timeout(30000)
            def click(selector):
                l=p.locator(selector)
                assert l.count()==1,(device,selector,l.count())
                l.tap() if touch else l.click()
            def load(y,params='',origin=url):
                p.goto(origin+'?year='+str(y)+params,wait_until='domcontentloaded',timeout=120000)
                p.wait_for_function("y=>document.getElementById('workspace')?.dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=120000)
            def settle():
                p.wait_for_function(SETTLED)
                for _ in range(30):
                    a=p.evaluate(FRAME);p.wait_for_timeout(100);b=p.evaluate(FRAME)
                    if a==b:return b
                raise AssertionError('map frame not settled')
            def selected(rid,y):
                p.wait_for_function("([r,y])=>atlasStoryBridge.selectedEventId()===r&&atlasStoryBridge.currentYear()===y",arg=[rid,y])
            def map_ready():
                if p.locator('#resetDossier').is_visible():click('#resetDossier')
                p.wait_for_function("()=>!document.querySelector('.map-stage').inert")
                settle()
            def same_frame(a,b):
                assert all(a[k]==b[k] for k in ('year','zoom','size','rect')),(a,b)
                assert p.evaluate("([a,b,z])=>{const m=window.__eighteenthSpatialHost.map;return m.project(a,z).distanceTo(m.project(b,z))<=1;}",[a['center'],b['center'],a['zoom']]),(a,b)
            def paired():
                assert all(p.evaluate(PAIR,[r['id'],r['segments']]) for r in F['routes'])
            def common_view(y):
                map_ready()
                for center,zoom in [([0,-27],3),([0,-27],4),([-15,-31],4),([15,-27],4)]:
                    p.evaluate("([c,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(c,z,{animate:false});}",[center,zoom])
                    for _ in range(12):
                        a=settle();one=[p.evaluate(PIXEL,i) for i in IDS]
                        p.wait_for_timeout(100);b=settle();two=[p.evaluate(PIXEL,i) for i in IDS]
                        if all(one) and one==two and a==b and len({(q['x'],q['y']) for q in two})==2:
                            paired()
                            return two,b
                raise AssertionError((y,'no simultaneous distinct topmost route pixels'))
            def story(require_visible=True):
                p.locator(f'.major-story-article[data-story-id="{SID}"]').wait_for(state='visible')
                sec=p.locator('#story-section-'+SEC)
                assert sec.count()==1
                assert '1833年' in sec.inner_text() and '外交抗议' in sec.inner_text()
                for rid in IDS:assert sec.locator(f'[data-long-route-jump="{rid}"][data-long-route-year="1894"]').count()==1
                assert all(a not in sec.inner_text() for a in AMOUNTS)
                if require_visible:
                    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=SEC)
            try:
                load(1894,origin=baseline_url)
                assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
                baseline_cat=p.evaluate('atlasStoryBridge.publicRouteAuditCatalog()')
                load(1894)
                assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
                cat=p.evaluate('atlasStoryBridge.publicRouteAuditCatalog()')
                catalog_check(baseline_cat,cat,original,device,out)
                for y in (1893,1894,1895,1896,1897):
                    load(y)
                    for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
                        click('#'+mode)
                        for rid in IDS:
                            for attr,n in [('data-route-id',1),('data-route-visual-id',1),('data-long-route-endpoint',2)]:
                                assert p.locator(f'#map [{attr}="{rid}"]').count()==n*int(y in YEARS),(device,y,mode,rid,attr)
                for y in YEARS:
                    load(y)
                    pixels,frame=common_view(y)
                    p.screenshot(path=str(out/f'{device}-{y}-both.png'))
                    for i,rid in enumerate(IDS):
                        # Both lines are visible and individually hit in the SAME camera;
                        # after dossier layout changes restore that camera without hiding either line.
                        if i:
                            map_ready()
                            p.evaluate("([c,z])=>{const m=window.__eighteenthSpatialHost.map;m.setView(c,z,{animate:false});}",[frame['center'],frame['zoom']])
                            current=settle()
                            same_frame(frame,current)
                            pixels=[p.evaluate(PIXEL,x) for x in IDS]
                            assert all(pixels) and pixels[0]!=pixels[1]
                        paired()
                        q=pixels[i]
                        assert p.evaluate(PIXEL,rid)==q
                        (p.touchscreen.tap if touch else p.mouse.click)(q['x'],q['y'])
                        selected(rid,y)
                        before=settle()
                        assert all(a not in p.locator('#dossierBody').inner_text() for a in AMOUNTS)
                        click(f'[data-long-route-id="{rid}"][data-long-route-story="{SID}"][data-long-route-section="{SEC}"]')
                        story()
                        p.screenshot(path=str(out/f'{device}-{y}-{rid}-story.png'))
                        click('.major-story-header [data-story-return]')
                        selected(rid,y)
                        same_frame(before,settle())
                        results.append(dict(device=device,year=y,route=rid,pixel=q,camera=frame,roundtrip=True))
                        load(y,'&route='+rid);selected(rid,y)
                        p.reload(wait_until='domcontentloaded');selected(rid,y)
                    print('PASS simultaneous native pointer and map/story return',device,y,flush=True)
                # Actual original event-list entry, not direct article URL.
                load(1833)
                click(f'#eventList [data-eid="{EVENT}"]')
                selected(EVENT,1833)
                click(f'#dossierBody [data-story-open="{SID}"][data-story-source="{EVENT}"]')
                story(False)
                for rid in IDS:
                    btn=p.locator(f'#story-section-{SEC} [data-long-route-jump="{rid}"]')
                    btn.scroll_into_view_if_needed()
                    click(f'#story-section-{SEC} [data-long-route-jump="{rid}"]')
                    selected(rid,1894)
                    click('[data-story-back]')
                    story(False)
                for rid in IDS:
                    load(1895,'&route='+rid)
                    assert p.evaluate('atlasStoryBridge.selectedEventId()')!=rid
                print('PASS original event entry and both return buttons',device,flush=True)
            except BaseException:
                p.screenshot(path=str(out/f'{device}-failure.png'))
                raise
            finally:
                ctx.close()
        finally:
            browser.close()
    finally:
        server.shutdown();server.server_close()
        baseline_server.shutdown();baseline_server.server_close()
    return results

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--repo',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args();a.repo=a.repo.resolve();a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=True)
    fixture_check()
    report={'base':F['base'],'preview_only':True,'release_authorized':False,'status':'INCOMPLETE'}
    try:
        with tempfile.TemporaryDirectory(prefix='lr96-local-only-') as d:
            root=Path(d)/'candidate'
            baseline_root=Path(d)/'baseline'
            root.mkdir();baseline_root.mkdir()
            archive(a.repo,root)
            archive(a.repo,baseline_root)
            old,article_hash=prepare(root)
            report['original_article_sha256']=article_hash
            report['water']=coast_check(root)
            report['browser']=browser_check(root,baseline_root,a.out,old)
            assert fingerprint((root/F['story_file']).read_bytes())==article_hash
            report['status']='PASS_ISOLATED_TECHNICAL_PREVIEW_NOT_PUBLICATION'
    finally:
        dump(a.out/'lr96-report.json',report)
    print(report['status'],flush=True)

if __name__=='__main__':
    main()
