#!/usr/bin/env python3
"""Isolated fixture navigation using actual browser pointer and touch.
No JS click or fabricated production history. JS only reads state/geometry
and prepares a test viewport. The fixture is generated in memory by Node.
"""
import json, subprocess, os, math
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright

BASE=os.environ.get('ATLAS_URL','http://127.0.0.1:8765/')
OUT=Path('browser-smoke-results')
OUT.mkdir(exist_ok=True)
FIX=json.loads(subprocess.check_output(['node','.github/qa/test_long_route_contract.cjs','--fixture'],text=True))
BY={r['id']:r for r in FIX['routes']}
LIVE=json.loads(Path('data/long-running-routes.json').read_text(encoding='utf-8'))
MANIFEST=json.loads(Path('data/stories/serial/index.json').read_text(encoding='utf-8'))
CRISIS='E19-OPIUM-TRADE-CRISIS'
T26='E19-T26-OPIUM-WARS-CHINA-TREATY-PORTS'
T03='E19-T03-INDIAN-INDENTURE-PLANTATION-LABOUR-1834-1899'
EVENT='E19-OP-1839-CALCUTTA-AUCTIONS'
RESULTS=[]
PIXEL="""id=>{
 const e=document.querySelector('#map [data-route-id="'+id+'"]'),rect=document.getElementById('map').getBoundingClientRect();
 if(!e||!e.getScreenCTM())return null;
 const len=e.getTotalLength();
 for(const f of [.5,.4,.6,.3,.7,.2,.8,.1,.9]){
  const p=e.getPointAtLength(len*f).matrixTransform(e.getScreenCTM()),x=Math.round(p.x),y=Math.round(p.y);
  if(x>rect.left+8&&x<rect.right-8&&y>rect.top+8&&y<rect.bottom-8&&document.elementFromPoint(x,y)===e)return {x,y};
 }return null;
}"""
FRAME="""()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter();return {year:atlasStoryBridge.currentYear(),lat:c.lat,lng:c.lng,zoom:m.getZoom()};}"""
def run(browser,touch):
    label='desktop-touch' if touch else 'desktop-mouse'
    ctx=browser.new_context(viewport={'width':1780,'height':1020},has_touch=touch,is_mobile=False)
    page=ctx.new_page()
    page.set_default_timeout(25000)
    def click(sel):
        loc=page.locator(sel).first
        loc.tap() if touch else loc.click()
    def point(q):
        page.touchscreen.tap(q['x'],q['y']) if touch else page.mouse.click(q['x'],q['y'])
    def ready(y):
        page.wait_for_function("(y)=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=240000)
    def load(y,params=''):
        page.goto(BASE+'?year='+str(y)+params,wait_until='domcontentloaded',timeout=90000)
        ready(y)
    def route_ids():
        return page.locator('#map [data-route-id]').evaluate_all("els=>els.map(e=>e.dataset.routeId)")
    def ensure_map():
        if page.locator('#resetDossier').is_visible():click('#resetDossier')
        page.wait_for_function("!document.querySelector('.map-stage').inert")
        page.wait_for_timeout(350)
    def jump(y):
        ensure_map()
        field=page.locator('#jumpYear');field.fill(str(y));field.press('Enter');ready(y)
    def view_route(rid):
        r=BY[rid];a,b=r['segments'][0][0],r['segments'][0][-1]
        page.evaluate("""([a,b])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds([a,b]),{maxZoom:7,padding:[100,100],animate:false});}""",[a,b])
        page.wait_for_timeout(350)
    def actual_route(rid,prepare=True):
        if prepare:
            ensure_map();view_route(rid)
        page.wait_for_function(PIXEL,arg=rid)
        q=page.evaluate(PIXEL,rid);assert q,(label,rid,'physical hit stroke unavailable')
        same=page.evaluate("""id=>{const h=document.querySelector('[data-route-id="'+id+'"]'),v=document.querySelector('[data-route-visual-id="'+id+'"]');return h.getAttribute('d')===v.getAttribute('d')&&!!v.getAttribute('stroke-dasharray');}""",rid)
        assert same,(label,rid,'visible/hit geometry diverged')
        point(q)
        page.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=rid)
        page.locator('#dossierBody h2').wait_for(state='visible')
        assert '跨年多船' in page.locator('#dossierBody').inner_text()
    def open_section(rid,story,section):
        sel=f'[data-long-route-id="{rid}"][data-long-route-story="{story}"][data-long-route-section="{section}"]'
        click(sel)
        page.locator(f'.major-story-article[data-story-id="{story}"]').wait_for(state='visible')
        page.wait_for_function("""id=>{const body=document.getElementById('dossierBody'),node=document.getElementById('story-section-'+id);if(!node)return false;const top=body.getBoundingClientRect().top,r=node.getBoundingClientRect();return r.top<=top+55&&r.bottom>top;}""",arg=section)
        params=parse_qs(urlparse(page.url).query)
        assert params.get('route')==[rid] and params.get('section')==[section],params
    def selected(rid,y):
        page.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[rid,y])
        assert rid in route_ids(),(label,rid,y,'no drawn route')
    def article(story):
        page.locator(f'.major-story-article[data-story-id="{story}"]').wait_for(state='visible')
    def origin_return(rid,y,frame=None):
        click('.major-story-header [data-story-return]')
        selected(rid,y)
        if frame:
            new=page.evaluate(FRAME)
            assert new['zoom']==frame['zoom'] and abs(new['lat']-frame['lat'])<.4 and abs(new['lng']-frame['lng'])<.4,(frame,new)
    try:
        # Real production without interception, including a malicious deep link.
        load(1839,'&route=LR01-QA')
        catalog=page.evaluate("atlasStoryBridge.publicRouteAuditCatalog().map(x=>x.route.id)")
        assert set(r['id'] for r in LIVE['routes'])<=set(catalog)
        assert not set(BY)&set(catalog)
        assert not page.locator('[data-long-route-id="LR01-QA"]').count()
        page.route('**/data/long-running-routes.json',lambda route:route.fulfill(json=FIX))
        load(1839)
        assert page.evaluate("matchMedia('(pointer:coarse)').matches")==touch
        assert set(BY)<=set(page.evaluate("atlasStoryBridge.publicRouteAuditCatalog().map(x=>x.route.id)"))
        # Every mode has exactly the same observed-year recurring eligibility.
        for y in (1836,1837,1838,1839,1840,1841,1842,1843,1860,1861,1862,1863):
            jump(y)
            for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
                click('#'+mode)
                expected={r['id'] for r in FIX['routes'] if y in r['valid_years']}
                actual=set(route_ids())&set(BY)
                assert actual==expected,(label,y,mode,actual,expected)
        jump(1839);actual_route('LR01-QA')
        # Current actual short topic is not approved, unless a future real release changes it.
        short=next(t for t in MANIFEST['topics'] if t['id']==CRISIS)
        approved=short['status']=='published' and short['publication_review']=='approved' and not short.get('public_preview')
        assert bool(page.locator(f'[data-long-route-story="{CRISIS}"]').count())==approved
        # Archive refresh restores exact year and a real drawn segment.
        assert parse_qs(urlparse(page.url).query).get('route')==['LR01-QA']
        page.reload(wait_until='domcontentloaded');ready(1839);selected('LR01-QA',1839)
        # Archive -> exact section -> refresh -> other route -> return -> original route.
        frame=page.evaluate(FRAME)
        open_section('LR01-QA',T26,'finance')
        page.reload(wait_until='domcontentloaded');ready(1839);article(T26)
        page.wait_for_function("""()=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),s=document.getElementById('story-section-finance').getBoundingClientRect();return s.top<=b.top+55&&s.bottom>b.top;}""")
        click('#story-section-finance [data-long-route-jump="LR02-QA"]')
        selected('LR02-QA',1840)
        page.wait_for_function(PIXEL,arg='LR02-QA')
        click('[data-story-back]');article(T26)
        page.wait_for_function("""()=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),s=document.getElementById('story-section-finance').getBoundingClientRect();return s.top<=b.bottom&&s.bottom>=b.top;}""")
        origin_return('LR01-QA',1839,frame)
        # LR03 uses a different section; LR04 uses a different published topic and era.
        actual_route('LR03-QA');open_section('LR03-QA',T26,'humen');origin_return('LR03-QA',1839)
        jump(1860);actual_route('LR04-QA');open_section('LR04-QA',T03,'T03-20')
        click('#story-section-T03-20 [data-long-route-jump="LR04-QA"]');selected('LR04-QA',1862)
        click('[data-story-back]');article(T03);origin_return('LR04-QA',1860)
        jump(1861);assert 'LR04-QA' not in route_ids() and page.evaluate("atlasStoryBridge.selectedEventId()")!='LR04-QA'
        # Invalid section and invalid years must not open anything after reload.
        load(1838,'&route=LR01-QA&story='+T26+'&section=finance')
        assert not page.locator('.major-story-article').count()
        load(1839,'&route=LR01-QA&story='+T26+'&section=nonexistent')
        assert not page.locator('.major-story-article').count()
        # Exercise a real event map point, not a JS invocation of openDossier.
        jump(1839)
        page.evaluate("""id=>{const e=atlasStoryBridge.eventById(id),m=window.__eighteenthSpatialHost.map;m.setView([e.lat,e.lng],Math.min(15,m.getMaxZoom()),{animate:false});}""",EVENT)
        page.wait_for_timeout(350)
        marker_js="""id=>{const m=window.__eighteenthSpatialHost.map,e=atlasStoryBridge.eventById(id),title=window.HistoryHeadlines?.eventTitle?.(e)||e.name,at=m.latLngToContainerPoint([e.lat,e.lng]);let exact=null,hub=null,best=100;
          m.eachLayer(l=>{const el=l.getElement?.();if(!el?.classList.contains('leaflet-marker-icon'))return;const r=el.getBoundingClientRect(),q=m.latLngToContainerPoint(l.getLatLng()),dist=q.distanceTo(at);const item={x:r.left+r.width/2,y:r.top+r.height/2};if(typeof l.getTooltip?.()?.getContent()==='string'&&l.getTooltip().getContent().includes(title))exact=item;if(el.querySelector('.atlas-aggregate')&&dist<best){hub=item;best=dist;}});
          return exact?{...exact,exact:true}:hub&&{...hub,exact:false};}"""
        q=page.evaluate(marker_js,EVENT);assert q,(label,'event point not found')
        point(q)
        if not q['exact']:
            page.wait_for_timeout(250)
            q=page.evaluate(marker_js,EVENT)
            if q and q['exact']:point(q)
            else:
                loc=page.locator('.cluster-entry').filter(has_text='加尔各答拍卖鸦片')
                assert loc.count()==1,(label,'event cluster did not expose target')
                loc.tap() if touch else loc.click()
        page.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=EVENT)
        click('[data-long-route-jump="LR01-QA"]');selected('LR01-QA',1839)
        # Test the second requested article through an explicitly synthetic
        # manifest response; normal publication status was verified above.
        manifest=json.loads(json.dumps(MANIFEST))
        t=next(t for t in manifest['topics'] if t['id']==CRISIS)
        t['status']='published';t['publication_review']='approved'
        page.route('**/data/stories/serial/index.json',lambda route:route.fulfill(json=manifest))
        load(1839);actual_route('LR01-QA');open_section('LR01-QA',CRISIS,'auction')
        click('#story-section-auction [data-long-route-jump="LR02-QA"]');selected('LR02-QA',1838)
        click('[data-story-back]');article(CRISIS);origin_return('LR01-QA',1839)
        page.screenshot(path=str(OUT/f'long-route-{label}.png'))
        RESULTS.append({'device':label,'result':'PASS','fixture':'in-memory only','routes':list(BY),'years_and_modes':36,'map_point':EVENT,'topics':[T26,T03,CRISIS],'crisis':'synthetic publication override only'})
        print('PASS',label,flush=True)
    finally:
        ctx.close()

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    try:
        for touch in (False,True):run(browser,touch)
    finally:
        browser.close()
        (OUT/'long-route-reader-results.json').write_text(json.dumps(RESULTS,ensure_ascii=False,indent=2),encoding='utf-8')
