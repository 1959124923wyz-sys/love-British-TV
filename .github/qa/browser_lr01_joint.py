#!/usr/bin/env python3
"""Actual public LR01 data only; no fixture response, no JS click."""
import json,os
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright

BASE=os.environ.get('ATLAS_URL','http://127.0.0.1:8765/')
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
R=json.loads(Path('data/long-running-routes.json').read_text(encoding='utf-8'))['routes'][0]
ID=R['id'];STORY=R['story_links'][0]['story_id'];SECTION='finance';Y=1832
EVENT='E19-OP-1839-CALCUTTA-AUCTIONS'
RESULTS=[]
PIXEL="""id=>{const h=document.querySelector('#map [data-route-id="'+id+'"]'),r=document.querySelector('#map').getBoundingClientRect();if(!h||!h.getScreenCTM())return null;const n=h.getTotalLength();for(const f of [.5,.4,.6,.3,.7,.2,.8]){const q=h.getPointAtLength(n*f).matrixTransform(h.getScreenCTM()),x=Math.round(q.x),y=Math.round(q.y);if(x>r.left+8&&x<r.right-8&&y>r.top+8&&y<r.bottom-8&&document.elementFromPoint(x,y)===h)return {x,y};}return null;}"""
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
        assert '远洋中段' in p.locator('#dossierBody').inner_text()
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
    def hit_segment(i):
        ensure_map();view(R['segments'][i])
        p.wait_for_function(PIXEL,arg=ID);q=p.evaluate(PIXEL,ID)
        assert p.evaluate("""id=>{const h=document.querySelector('[data-route-id="'+id+'"]'),v=document.querySelector('[data-route-visual-id="'+id+'"]');return h.getAttribute('d')===v.getAttribute('d')&&!!v.getAttribute('stroke-dasharray');}""",ID)
        # Confirm the actual hit lies on the requested regional subpath,
        # not the other subpath or an endpoint cue obscuring the shortened line.
        ll=p.evaluate("""q=>{const m=window.__eighteenthSpatialHost.map,b=m.getContainer().getBoundingClientRect(),v=m.containerPointToLatLng([q.x-b.left,q.y-b.top]);return [v.lat,v.lng];}""",q)
        a,b=R['segments'][i]
        assert min(a[0],b[0])-.01<=ll[0]<=max(a[0],b[0])+.01 and min(a[1],b[1])-.01<=ll[1]<=max(a[1],b[1])+.01,(name,i,ll,a,b)
        point(q);selected(Y)
        segment_clicks.append({'segment':i,'actual_pointer_latlng':ll,'pixel':q})
    def hit_endpoint(i):
        ensure_map();view(R['segments'][i])
        loc=p.locator(f'[data-long-route-endpoint="{ID}"][data-endpoint-index="{i}"]')
        loc.wait_for(state='visible')
        q=loc.evaluate("""e=>{const b=e.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2;return document.elementFromPoint(x,y)===e?{x,y}:null;}""")
        assert q,(name,i,'endpoint is not a physical clickable cue')
        point(q);selected(Y)
    try:
        load(Y)
        assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
        catalog=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog().map(x=>x.route.id)")
        assert ID in catalog and not any(x.startswith(('LR02','LR03')) for x in catalog)
        for y in [1829,1830,1831,1832,1833,1837,1838,1839]:
            jump(y)
            for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
                click('#'+mode)
                assert p.locator(f'#map [data-route-id="{ID}"]').count()==int(y in R['valid_years']),(name,y,mode)
                assert p.locator(f'#map [data-long-route-endpoint="{ID}"]').count()==2*int(y in R['valid_years'])
        jump(Y)
        for i in (0,1):
            hit_segment(i);open_story(Y);click('.major-story-header [data-story-return]');selected(Y)
            hit_endpoint(i);open_story(Y);click('.major-story-header [data-story-return]');selected(Y)
        # Actual route archive refresh, then exact-section share refresh and return.
        hit_segment(0)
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
        load(Y);hit_segment(1)
        p.screenshot(path=str(OUT/f'lr01-real-{name}-archive.png'))
        open_story(Y);p.screenshot(path=str(OUT/f'lr01-real-{name}-finance.png'))
        RESULTS.append({'device':name,'result':'PASS','data':'production LR01, no intercept','year_modes':24,'line_segments':2,'actual_segment_clicks':segment_clicks,'endpoint_clicks':2,'archive_refresh':True,'section_refresh_return':True,'ordinary_topic_to_route':True})
        print('PASS real LR01',name,flush=True)
    finally:ctx.close()
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    try:
        for touch in (False,True):run(browser,touch)
    finally:
        browser.close()
        (OUT/'lr01-real-results.json').write_text(json.dumps(RESULTS,ensure_ascii=False,indent=2),encoding='utf-8')
