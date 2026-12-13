#!/usr/bin/env python3
"""Original reader entrances and actual rendered old routes; real desktop, no interception."""
import json,os
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
import newfoundland_round2_browser_expectations as nf
BASE='http://127.0.0.1:8766/'
NEW='http://127.0.0.1:8765/'
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
DEVICE=os.environ['ATLAS_DEVICE'];touch=DEVICE=='touch'
SID=nf.f['story_id'];ARTICLE=nf.f['article_path'];CAT='data/long-running-routes.json'
PIXEL="""([id,a,b])=>{const h=document.querySelector('#map [data-route-id="'+id+'"]'),v=document.querySelector('#map [data-route-visual-id="'+id+'"]'),rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom();if(!h||!v||h.getAttribute('d')!==v.getAttribute('d')||!h.getScreenCTM())return null;const x=m.project(a,z),y=m.project(b,z);for(const f of [.5,.4,.6,.3,.7,.2,.8]){const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y);if(xx<=rect.left+8||xx>=rect.right-8||yy<=rect.top+8||yy>=rect.bottom-8||document.elementFromPoint(xx,yy)!==h)continue;const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;if(h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse())))return {x:xx,y:yy};}return null;}"""
with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1780,'height':1020},has_touch=touch,is_mobile=False)
    p=ctx.new_page();p.set_default_timeout(30000)
    def click(sel):
        el=p.locator(sel).first
        el.tap() if touch else el.click()
    def point(q):
        p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])
    def load(url,y):
        p.goto(url+'?year='+str(y),wait_until='domcontentloaded',timeout=90000)
        p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=90000)
    def selected(rid,y):
        p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[rid,y])
    def article():
        p.locator(f'.major-story-article[data-story-id="{SID}"]').wait_for(state='visible')
        assert p.locator('.major-story-article .story-section').count()==16
        assert p.locator('.major-story-article .story-event-link').count()==16
    def section(sec,url):
        article()
        p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=sec)
        if url==NEW:
            text=p.locator('#story-section-'+sec).inner_text()
            assert all(q in text for q in nf.revised_paragraphs(sec)),('revised text not rendered',sec)
    def entry(url,y,eid):
        load(url,y)
        click(f'#eventList [data-eid="{eid}"]')
        selected(eid,y)
        click(f'#dossierBody [data-story-open="{SID}"]')
        article()
    def map_ready():
        if p.locator('#resetDossier').is_visible():click('#resetDossier')
        p.wait_for_function("()=>!document.querySelector('.map-stage').inert")
    def stable(targets,pts):
        map_ready()
        if not touch:p.mouse.move(5,5)
        p.evaluate("pts=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds(pts),{maxZoom:9,padding:[120,120],animate:false});}",pts)
        for _ in range(30):
            p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
            first=[p.evaluate(PIXEL,t) for t in targets]
            p.wait_for_timeout(120)
            second=[p.evaluate(PIXEL,t) for t in targets]
            if all(first) and first==second and len({(q['x'],q['y']) for q in second})==len(second):return second
        return None
    def route_return(r,y,url):
        rid=r['id'];l=r['story_links'][0];sec=l['section_id']
        selected(rid,y)
        assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
        click(f'[data-long-route-id="{rid}"][data-long-route-story="{SID}"][data-long-route-section="{sec}"]')
        section(sec,url)
        q=parse_qs(urlparse(p.url).query)
        assert q.get('route')==[rid] and q.get('section')==[sec] and q.get('year')==[str(y)],q
        click('.major-story-header [data-story-return]');selected(rid,y)
    try:
        oldcat=ctx.request.get(BASE+CAT);newcat=ctx.request.get(NEW+CAT)
        import editor141_round2_joint_browser_expectations as joint
        assert oldcat.ok and newcat.ok and oldcat.body()==joint.catalog_before_tin(newcat.body())
        oldstory=ctx.request.get(BASE+ARTICLE).json();newstory=ctx.request.get(NEW+ARTICLE).json()
        assert nf.restore_article(newstory)==oldstory and nf.present(newstory)
        cat=json.loads(joint.catalog_before_tin(newcat.body()));routes={r['id']:r for r in cat['routes'] if any(l['story_id']==SID for l in r['story_links'])}
        assert len(cat['routes'])==101 and set(routes)=={'LR37','LR38','LR38-LISBON','LR38-BRITISH-WEST-INDIES','LR38-GIBRALTAR'}
        evidence=[]
        for url in (BASE,NEW):
            # Two ordinary event-list entrances, not a direct story URL.
            for y,eid in [(1610,'1610S-E005'),(1699,'1690S-E103')]:
                entry(url,y,eid)
                if url==NEW:
                    text=p.locator('#story-section-cod-and-atlantic').inner_text()
                    assert all(q in text for q in nf.revised_paragraphs('cod-and-atlantic'))
                click('.major-story-header [data-story-return]');selected(eid,y)
            print('PASS ordinary 1610 and 1699 entries',DEVICE,url,flush=True)
            for rid,r in routes.items():
                sec=r['story_links'][0]['section_id'];y=r['story_links'][0]['year']
                entry(url,1699,'1690S-E103')
                click(f'#story-section-{sec} [data-long-route-jump="{rid}"]');selected(rid,y)
                click('[data-story-back]');section(sec,url)
                # Select actual topmost water stroke at a documented year, all layers still on.
                for y in (r['valid_years'][0],r['valid_years'][-1]):
                    load(url,y);click('#showYearEventsOnly')
                    pts=r['segments'][0];q=None
                    for i in sorted(range(len(pts)-1),key=lambda i:abs(i-(len(pts)-2)//2)):
                        a,z=pts[i:i+2];q=stable([(rid,a,z)],[a,z])
                        if q:break
                    assert q,(rid,y,'no real topmost stroke')
                    point(q[0]);route_return(r,y,url)
                    evidence.append({'origin':url,'route':rid,'year':y,'pointer':q[0],'edge':i,'section':sec})
                print('PASS old route physical clicks and both story directions',DEVICE,url,rid,flush=True)
            # Same-year two simultaneous topmost pixels in the original Iberian view.
            load(url,1793);click('#showYearEventsOnly')
            targets=[(rid,*routes[rid]['segments'][0][4:6]) for rid in ('LR38','LR38-LISBON')]
            pts=[v for _,a,z in targets for v in (a,z)]
            for j,(rid,a,z) in enumerate(targets):
                q=stable(targets,pts);assert q
                assert all(p.locator(f'#map [data-route-id="{i}"]').count()==1 for i,_,_ in targets)
                if j==0:p.screenshot(path=str(OUT/f'editor130-r2-{DEVICE}-{url==NEW}-1793-both.png'))
                point(q[j]);route_return(routes[rid],1793,url)
            print('PASS 1793 both Iberian routes in common view',DEVICE,url,flush=True)
        (OUT/f'editor130-r2-{DEVICE}.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf8')
        print('PASS all five old routes, both origins, original event entry and exact data',DEVICE,flush=True)
    except Exception:
        p.screenshot(path=str(OUT/f'editor130-r2-{DEVICE}-failure.png'))
        raise
    finally:
        ctx.close();b.close()
