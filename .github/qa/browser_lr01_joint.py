#!/usr/bin/env python3
"""Actual public LR01 data only; no fixture response, no JS click."""
import json,os,sys
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
from editor149_lr02_period_expectations import verify_live,restore_catalog,expected_visible
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright

BASE=os.environ.get('ATLAS_URL','http://127.0.0.1:8765/')
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
R=json.loads(Path('data/long-running-routes.json').read_text(encoding='utf-8'))['routes'][0]
ID=R['id'];STORY=R['story_links'][0]['story_id'];SECTION='finance';Y=1832
EVENT='E19-OP-1839-CALCUTTA-AUCTIONS'
RESULTS=[]
POINTS=R['segments'][0];EDGES=list(zip(POINTS,POINTS[1:]))
assert len(R['segments'])==1 and len(EDGES)==24 and not R['gap_notes']
PIXEL="""([id,a,b])=>{const h=document.querySelector('#map [data-route-id="'+id+'"]'),rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom();if(!h||!h.getScreenCTM())return null;const x=m.project(a,z),y=m.project(b,z);for(const f of [.5,.4,.6,.3,.7,.2,.8]){const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y);if(xx<=rect.left+8||xx>=rect.right-8||yy<=rect.top+8||yy>=rect.bottom-8 )continue;const top=document.elementFromPoint(xx,yy),other=document.querySelector('#map [data-route-id="LR02"]');const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;if(!h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse())))continue;const shared=!!(other&&other.getScreenCTM()&&other.isPointInStroke(q.matrixTransform(other.getScreenCTM().inverse())));if(top===h||(shared&&top===other))return {x:xx,y:yy,shared};}return null;}"""
FRAME="""()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter();return {year:atlasStoryBridge.currentYear(),lat:c.lat,lng:c.lng,zoom:m.getZoom()};}"""
def run(browser,touch):
    name='desktop-touch' if touch else 'desktop-mouse'
    ctx=browser.new_context(viewport={'width':1780,'height':1020},has_touch=touch,is_mobile=False)
    p=ctx.new_page();p.set_default_timeout(30000)
    segment_clicks=[]
    def click(sel):
        loc=p.locator(sel).first
        loc.tap() if touch else loc.click()
    def point(q):
        p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])
    def select_point(q):
        point(q)
        if q.get('shared'):
            choices=p.locator('#dossierBody button.cluster-entry[data-route-choice]')
            choices.first.wait_for(state='visible')
            assert sorted(choices.evaluate_all('els=>els.map(e=>e.dataset.routeChoice)'))==['LR01','LR02']
            click('#dossierBody button[data-route-choice="LR01"]')
        selected(Y)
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
        assert '贸易走廊' in copy and '远洋中段' not in copy and '缺段' not in copy and '留白' not in copy
        assert not p.locator('[data-long-route-story="E19-OPIUM-TRADE-CRISIS"]').count()
    def article():
        p.locator(f'.major-story-article[data-story-id="{STORY}"]').wait_for(state='visible')
    def section_visible():
        p.wait_for_function("""()=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),s=document.getElementById('story-section-finance')?.getBoundingClientRect();return s&&s.top<=b.bottom&&s.bottom>b.top;}""")
    def open_story(y):
        click(f'[data-long-route-story="{STORY}"][data-long-route-section="finance"]')
        article();section_visible()
        params=parse_qs(urlparse(p.url).query)
        assert params.get('route')==[ID] and params.get('section')==['finance'] and params.get('year')==[str(y)],params
    def view(seg):
        p.evaluate("""seg=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds(seg),{maxZoom:9,padding:[120,120],animate:false});}""",seg)
        p.wait_for_timeout(350)
    def hit_edge(i):
        ensure_map();a,b=EDGES[i];view([a,b])
        p.wait_for_function(PIXEL,arg=[ID,a,b]);q=p.evaluate(PIXEL,[ID,a,b])
        state=p.evaluate("""([id,expected])=>{const m=window.__eighteenthSpatialHost.map,h=document.querySelector('[data-route-id="'+id+'"]'),v=document.querySelector('[data-route-visual-id="'+id+'"]');let hg,vg;m.eachLayer(l=>{const e=l.getElement?.();if(e===h)hg=l.getLatLngs();if(e===v)vg=l.getLatLngs();});const arr=x=>x.map(y=>y.map(p=>[p.lat,p.lng]));return !!h&&!!v&&h.getAttribute('d')===v.getAttribute('d')&&!!v.getAttribute('stroke-dasharray')&&JSON.stringify(arr(hg))===JSON.stringify(expected)&&JSON.stringify(arr(vg))===JSON.stringify(expected);}""",[ID,R['segments']])
        assert state,(name,i,'actual continuous geometry mismatch')
        ll=p.evaluate("""q=>{const m=window.__eighteenthSpatialHost.map,b=m.getContainer().getBoundingClientRect(),v=m.containerPointToLatLng([q.x-b.left,q.y-b.top]);return [v.lat,v.lng];}""",q)
        select_point(q)
        segment_clicks.append({'edge':i,'actual_pointer_latlng':ll,'pixel':q})
    def hit_endpoint(i):
        ensure_map();view(EDGES[0 if i==0 else -1])
        loc=p.locator(f'[data-long-route-endpoint="{ID}"][data-endpoint-index="{i}"]')
        loc.wait_for(state='visible')
        q=loc.evaluate("""e=>{const b=e.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2;const top=document.elementFromPoint(x,y),other=document.querySelector('#map [data-long-route-endpoint="LR02"][data-endpoint-index="1"]'),ob=other?.getBoundingClientRect();const shared=!!(e.dataset.endpointIndex==='1'&&ob&&Math.abs(ob.x+ob.width/2-x)<1&&Math.abs(ob.y+ob.height/2-y)<1);return top===e||(shared&&top===other)?{x,y,shared}:null;}""")
        assert q,(name,i,'endpoint is not a physical clickable cue')
        select_point(q)
    try:
        load(Y)
        assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
        catalog=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog().map(x=>x.route.id)")
        lr02=json.loads(Path('.github/qa/editor123-lr02-fixed-evidence.json').read_text(encoding='utf-8'))['route']
        live=verify_live()
        published=[r for r in live['routes'] if r['id']=='LR02']
        assert [r for r in restore_catalog(live)['routes'] if r['id']=='LR02']==[lr02]
        assert ID in catalog and not any(x.startswith('LR03') or (x.startswith('LR02') and x!='LR02') for x in catalog)
        assert catalog.count('LR02')==len(published)
        for y in [1829,1830,1831,1832,1833,1837,1838,1839]:
            jump(y)
            for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
                click('#'+mode)
                assert p.locator(f'#map [data-route-id="{ID}"]').count()==int(y in R['valid_years']),(name,y,mode)
                assert p.locator(f'#map [data-long-route-endpoint="{ID}"]').count()==2*int(y in R['valid_years'])
                assert p.locator('#map [data-route-id="LR02"]').count()==int(bool(published) and expected_visible(published[0],y))
                assert p.locator('#map [data-long-route-endpoint="LR02"]').count()==2*int(bool(published) and expected_visible(published[0],y))
        jump(Y)
        # Actual physical pointer at both original cues, and four new mid-ocean/strait edges.
        for i in (0,1,10,15,21,len(EDGES)-1):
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
        # Ordinary published topic entry at 1839 still has the original dated events;
        # its finance route action jumps to the real 1832 evidence year.
        load(1839,'&story='+STORY+'&event='+EVENT);article()
        click('#story-section-finance [data-long-route-jump="LR01"]');selected(Y)
        assert p.locator('[data-story-back]').count()==1
        click('[data-story-back]');article();section_visible()
        # Exact route share outside observed years or missing section cannot open.
        load(1833,'&route=LR01&story='+STORY+'&section=finance')
        assert not p.locator('.major-story-article').count()
        load(Y,'&route=LR01&story='+STORY+'&section=unknown')
        assert not p.locator('.major-story-article').count()
        load(Y);hit_edge(21)
        p.screenshot(path=str(OUT/f'lr01-real-{name}-archive.png'))
        open_story(Y);p.screenshot(path=str(OUT/f'lr01-real-{name}-finance.png'))
        RESULTS.append({'device':name,'result':'PASS','data':'production LR01, no intercept','year_modes':24,'line_segments':1,'physical_edges':len(EDGES),'middle_edges_tested':[1,10,15,21],'actual_segment_clicks':segment_clicks,'endpoint_clicks':2,'archive_refresh':True,'section_refresh_return':True,'ordinary_topic_to_route':True})
        print('PASS real LR01',name,flush=True)
    finally:ctx.close()
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    try:
        for touch in (False,True):run(browser,touch)
    finally:
        browser.close()
        (OUT/'lr01-real-results.json').write_text(json.dumps(RESULTS,ensure_ascii=False,indent=2),encoding='utf-8')
