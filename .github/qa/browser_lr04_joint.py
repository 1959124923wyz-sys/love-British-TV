#!/usr/bin/env python3
"""Actual public LR04 data only; no fixture response, no JS click."""
import json,os
from pathlib import Path
from lr02_period_browser_compat import restore_catalog as restore_lr02_catalog, candidate as verify_lr02_candidate
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright

BASE=os.environ.get('ATLAS_URL','http://127.0.0.1:8765/')
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
ROUTES=[r for r in json.loads(Path('data/long-running-routes.json').read_text(encoding='utf-8'))['routes'] if r['id'].startswith('LR04-')]
assert {r['id'] for r in ROUTES}=={'LR04-MADRAS','LR04-CALCUTTA'}
RESULTS=[]
PIXEL="""([id,a,b])=>{const h=document.querySelector('#map [data-route-id="'+id+'"]'),rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom();if(!h||!h.getScreenCTM())return null;const x=m.project(a,z),y=m.project(b,z);for(const f of [.5,.4,.6,.3,.7,.2,.8]){const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y);if(xx<=rect.left+8||xx>=rect.right-8||yy<=rect.top+8||yy>=rect.bottom-8||document.elementFromPoint(xx,yy)!==h)continue;const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;if(h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse())))return {x:xx,y:yy};}return null;}"""
FRAME="""()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter();return {year:atlasStoryBridge.currentYear(),lat:c.lat,lng:c.lng,zoom:m.getZoom()};}"""
def run(browser,touch,R):
    ID=R['id'];STORY=R['story_links'][0]['story_id'];SECTION=R['story_links'][0]['section_id'];Y=1898;EVENT=R['related_event_ids'][0]
    POINTS=R['segments'][0];EDGES=list(zip(POINTS,POINTS[1:]))
    assert len(R['segments'])==1 and len(EDGES)==8 and not R['gap_notes']
    name='desktop-touch' if touch else 'desktop-mouse'
    ctx=browser.new_context(viewport={'width':1780,'height':1020},has_touch=touch,is_mobile=False)
    p=ctx.new_page();p.set_default_timeout(30000)
    segment_clicks=[]
    def click(sel):
        loc=p.locator(sel).first
        loc.tap() if touch else loc.click()
    def point(q):
        p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])
    def ready(y):
        p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=240000)
    def load(y,params=''):
        p.goto(BASE+'?year='+str(y)+params,wait_until='domcontentloaded',timeout=90000);ready(y)
    def ensure_map():
        if p.locator('#resetDossier').is_visible():click('#resetDossier')
        p.wait_for_function("!document.querySelector('.map-stage').inert")
        p.wait_for_timeout(350)
    def jump(y):
        ensure_map();f=p.locator('#jumpYear');f.fill(str(y));f.press('Enter');ready(y)
    def selected(y):
        p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[ID,y])
        assert p.locator(f'#map [data-route-id="{ID}"]').count()==1
        assert p.locator(f'#map [data-long-route-endpoint="{ID}"]').count()==2
        assert '跨年多船' in p.locator('#dossierBody').inner_text()
        copy=p.locator('#dossierBody').inner_text()
        assert '契约劳工运输走廊' in copy and '远洋中段' not in copy and '缺段' not in copy and '留白' not in copy
        assert not p.locator('[data-long-route-story="E19-OPIUM-TRADE-CRISIS"]').count()
    def article():
        p.locator(f'.major-story-article[data-story-id="{STORY}"]').wait_for(state='visible')
    def section_visible():
        p.wait_for_function("""section=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),s=document.getElementById('story-section-'+section)?.getBoundingClientRect();return s&&s.top<=b.bottom&&s.bottom>b.top;}""",arg=SECTION)
    def open_story(y):
        click(f'[data-long-route-story="{STORY}"][data-long-route-section="{SECTION}"]')
        article();section_visible()
        params=parse_qs(urlparse(p.url).query)
        assert params.get('route')==[ID] and params.get('section')==[SECTION] and params.get('year')==[str(y)],params
    def view(seg):
        p.evaluate("""seg=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds(seg),{maxZoom:9,padding:[120,120],animate:false});}""",seg)
        p.wait_for_timeout(350)
    def hit_edge(i):
        ensure_map();a,b=EDGES[i];view([a,b])
        p.wait_for_function(PIXEL,arg=[ID,a,b]);q=p.evaluate(PIXEL,[ID,a,b])
        state=p.evaluate("""([id,expected])=>{const m=window.__eighteenthSpatialHost.map,h=document.querySelector('[data-route-id="'+id+'"]'),v=document.querySelector('[data-route-visual-id="'+id+'"]');let hg,vg;m.eachLayer(l=>{const e=l.getElement?.();if(e===h)hg=l.getLatLngs();if(e===v)vg=l.getLatLngs();});const arr=x=>x.map(y=>y.map(p=>[p.lat,p.lng]));return !!h&&!!v&&h.getAttribute('d')===v.getAttribute('d')&&!!v.getAttribute('stroke-dasharray')&&JSON.stringify(arr(hg))===JSON.stringify(expected)&&JSON.stringify(arr(vg))===JSON.stringify(expected);}""",[ID,R['segments']])
        assert state,(name,i,'actual continuous geometry mismatch')
        ll=p.evaluate("""q=>{const m=window.__eighteenthSpatialHost.map,b=m.getContainer().getBoundingClientRect(),v=m.containerPointToLatLng([q.x-b.left,q.y-b.top]);return [v.lat,v.lng];}""",q)
        point(q);selected(Y)
        segment_clicks.append({'edge':i,'actual_pointer_latlng':ll,'pixel':q})
    def hit_endpoint(i):
        ensure_map();p.evaluate("""pt=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(pt,9,{animate:false});}""",POINTS[0 if i==0 else -1]);p.wait_for_timeout(350)
        loc=p.locator(f'[data-long-route-endpoint="{ID}"][data-endpoint-index="{i}"]')
        loc.wait_for(state='visible')
        q=loc.evaluate("""e=>{const b=e.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2;return document.elementFromPoint(x,y)===e?{x,y}:null;}""")
        assert q,(name,i,'endpoint is not a physical clickable cue')
        point(q);selected(Y)
    try:
        load(Y)
        assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
        catalog=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog().map(x=>x.route.id)")
        lr02=json.loads(Path('.github/qa/editor123-lr02-fixed-evidence.json').read_text(encoding='utf-8'))['route']
        published=[r for r in restore_lr02_catalog(verify_lr02_candidate())['routes'] if r['id']=='LR02']
        assert published in ([],[lr02])
        assert ID in catalog and not any(x.startswith('LR03') or (x.startswith('LR02') and x!='LR02') for x in catalog)
        assert catalog.count('LR02')==len(published)
        for y in [1859,1860,1864,1866,1867,1871,1872,1873,1874,1877,1878,1884,1896,1897,1898,1899,1900,1911]:
            jump(y)
            for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
                click('#'+mode)
                assert p.locator(f'#map [data-route-id="{ID}"]').count()==int(y in R['valid_years']),(name,y,mode)
                assert p.locator(f'#map [data-long-route-endpoint="{ID}"]').count()==2*int(y in R['valid_years'])
        jump(Y)
        # Physical pointer at every edge and both offshore endpoints.
        for i in range(len(EDGES)):
            hit_edge(i);open_story(Y);click('.major-story-header [data-story-return]');selected(Y)
        for i in (0,1):
            hit_endpoint(i);open_story(Y);click('.major-story-header [data-story-return]');selected(Y)
        # Actual route archive refresh, then exact-section share refresh and return.
        hit_edge(1)
        assert parse_qs(urlparse(p.url).query).get('route')==[ID]
        p.reload(wait_until='domcontentloaded');ready(Y);selected(Y)
        frame=p.evaluate(FRAME);open_story(Y)
        p.reload(wait_until='domcontentloaded');ready(Y);article();section_visible()
        click('.major-story-header [data-story-return]');selected(Y)
        new=p.evaluate(FRAME)
        assert new['zoom']==frame['zoom'] and abs(new['lat']-frame['lat'])<.4 and abs(new['lng']-frame['lng'])<.4,(frame,new)
        # Ordinary T03 section action returns to the evidenced 1860 route year.
        load(1860,'&story='+STORY+'&event='+EVENT);article()
        click(f'#story-section-{SECTION} [data-long-route-jump="{ID}"]');selected(1860)
        assert p.locator('[data-story-back]').count()==1
        click('[data-story-back]');article();section_visible()
        # Exact route share outside observed years or missing section cannot open.
        load(1871,'&route='+ID+'&story='+STORY+'&section='+SECTION)
        assert not p.locator('.major-story-article').count()
        load(Y,'&route='+ID+'&story='+STORY+'&section=unknown')
        assert not p.locator('.major-story-article').count()
        load(Y);hit_edge(4)
        p.screenshot(path=str(OUT/f'lr04-real-{ID}-{name}-archive.png'))
        open_story(Y);p.screenshot(path=str(OUT/f'lr04-real-{ID}-{name}-section.png'))
        RESULTS.append({'device':name,'result':'PASS','route':ID,'data':'candidate LR04, no intercept','year_modes':54,'line_segments':1,'physical_edges':len(EDGES),'middle_edges_tested':list(range(8)),'actual_segment_clicks':segment_clicks,'endpoint_clicks':2,'archive_refresh':True,'section_refresh_return':True,'ordinary_topic_to_route':True})
        print('PASS real LR04',ID,name,flush=True)
    finally:ctx.close()
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    try:
        for r in ROUTES:
            for touch in (False,True):run(browser,touch,r)
    finally:
        browser.close()
        (OUT/'lr04-real-results.json').write_text(json.dumps(RESULTS,ensure_ascii=False,indent=2),encoding='utf-8')
