"""Touch-browser regression of real map-marker entry and return; no fixture DOM."""
import os, math, json, traceback
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
CABOT='cabot-bristol-atlantic-voyages-1496-1498'
AWADH='E19-T14-SINDH-PUNJAB-AWADH-CONQUEST-EXPROPRIATION'
def state(p):
    return p.evaluate("()=>({year:atlasStoryBridge.currentYear(),selected:atlasStoryBridge.selectedEventId(),...atlasReadViewport()})")
def same_map(a,b):
    # Compare actual Web Mercator world pixels, not decimal degrees at unlike zooms.
    if a['zoom']!=b['zoom']:return False
    def y(lat):
        lat=max(-85.05112878,min(85.05112878,lat))
        return (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2
    n=256*2**a['zoom']
    dx=abs((b['center']['lng']-a['center']['lng']+180)%360-180)*n/360
    dy=abs(y(b['center']['lat'])-y(a['center']['lat']))*n
    return max(dx,dy)<=3
def tap(p,sel):p.locator(sel).first.tap(timeout=12000)
def wait_map(p):
    p.wait_for_selector('#map',state='visible')
    p.wait_for_function("!document.querySelector('.map-stage').inert")
    p.wait_for_timeout(600)
def home(p,w,h,year):
    p.set_viewport_size({'width':w,'height':h})
    p.goto(BASE+'?review18c=1&review19c=1&year='+str(year),wait_until='domcontentloaded',timeout=90000)
    p.wait_for_function("(y)=>document.getElementById('workspace')?.dataset.atlasReady==='true'&&!!window.HistoryStories&&!!document.getElementById('atlasMobileLegendToggle')&&atlasStoryBridge.currentYear()===y",arg=year,timeout=240000)
    wait_map(p)
    assert p.evaluate("matchMedia('(pointer:coarse)').matches"),'test requires a coarse primary pointer'
def drag(p,session,dx=46,dy=18):
    b=p.locator('#map').bounding_box();x=int(b['x']+b['width']*.57);y=int(b['y']+b['height']*.63)
    before=state(p)
    session.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':0}]})
    for k in range(1,7):
        session.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+dx*k/6,'y':y+dy*k/6,'id':0}]});p.wait_for_timeout(60)
    session.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    p.wait_for_timeout(900)
    assert p.evaluate("matchMedia('(pointer:coarse)').matches"),'touch emulation lost its coarse pointer'
    assert not same_map(before,state(p)),('touch pan did not move map',before,state(p))
def pinch(p,session):
    b=p.locator('#map').bounding_box();x=int(b['x']+b['width']*.58);y=int(b['y']+b['height']*.64)
    before=state(p)
    def points(d):return [{'x':x-d,'y':y,'id':0},{'x':x+d,'y':y,'id':1}]
    session.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':points(20)})
    for d in [25,35,45,55,65]:
        session.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':points(d)});p.wait_for_timeout(50)
    session.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    p.wait_for_function("(z)=>atlasReadViewport().zoom>z",arg=before['zoom'],timeout=6000)
    p.wait_for_timeout(800)
    assert p.evaluate("matchMedia('(pointer:coarse)').matches"),'pinch lost coarse pointer emulation'
    print('PINCH ZOOM',before['zoom'],'->',state(p)['zoom'],flush=True)
def place_map(p,eid):
    # Use the existing list-to-map action only to prepare the geographic viewport.
    tap(p,'#mobileEventsToggle')
    p.wait_for_function("!document.getElementById('sidebar').inert")
    tap(p,'[data-eid="'+eid+'"]')
    tap(p,'[data-locate-event="'+eid+'"]')
    p.wait_for_selector('#atlasMobileResumeDossier',state='visible')
    p.wait_for_function("(id)=>atlasStoryBridge.activeFocusId()===id",arg=eid)
    p.wait_for_timeout(1350)
    tap(p,'#atlasMobileResumeDossier')
    p.wait_for_selector('[data-locate-event="'+eid+'"]',state='visible')
    tap(p,'#resetDossier')
    wait_map(p)
def marker_entry(p,eid,topic):
    item=p.evaluate("(id)=>atlasStoryBridge.eventById(id)",eid)
    sel='#map .map-pin[aria-label^='+json.dumps(item['name']+' · ',ensure_ascii=False)+']'
    def hits():
        return p.locator(sel).evaluate_all("""es=>es.map(e=>{let r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;return {x,y,hit:!!document.elementFromPoint(x,y)?.closest('.leaflet-marker-icon')&&e.closest('.leaflet-marker-icon')===document.elementFromPoint(x,y).closest('.leaflet-marker-icon')}}).filter(x=>x.hit)""")
    # At world scale, large clusters intentionally open a scrollable collection,
    # rather than individual child pins. Follow that real visitor path too.
    title=p.locator('[data-eid="'+eid+'"] strong').first.evaluate("(e)=>e.firstChild.textContent.trim()")
    original=state(p)
    if hits():
        q=hits()[0];p.touchscreen.tap(q['x'],q['y'])
    else:
        tried=[]
        found=False
        for attempt in range(8):
            current=state(p);b=p.locator('#map').bounding_box()
            n=256*2**current['zoom']
            def my(lat):return (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2
            tx=b['x']+b['width']/2+((item['lng']-current['center']['lng']+180)%360-180)*n/360
            ty=b['y']+b['height']/2+(my(item['lat'])-my(current['center']['lat']))*n
            groups=p.locator('#map .atlas-aggregate').evaluate_all("""(es,t)=>es.map(e=>{let r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;return {x,y,d:Math.hypot(x-t[0],y-t[1]),hit:document.elementFromPoint(x,y)?.closest('.atlas-aggregate')===e}}).filter(x=>x.hit).sort((a,b)=>a.d-b.d)""",[tx,ty])
            g=next((g for g in groups if not any(math.hypot(g['x']-x,g['y']-y)<8 for x,y in tried)),None)
            if not g:break
            tried.append((g['x'],g['y']))
            original=state(p);p.touchscreen.tap(g['x'],g['y']);p.wait_for_timeout(450)
            entry=p.locator('#dossierBody .cluster-entry').filter(has=p.get_by_text(title,exact=True))
            if entry.count() and entry.first.is_visible():
                entry.first.tap(timeout=12000);found=True;break
            if hits():
                q=hits()[0];p.touchscreen.tap(q['x'],q['y']);found=True;break
            if p.locator('#resetDossier').is_visible():
                tap(p,'#resetDossier');wait_map(p)
        assert found,('target not reached through actual map pin/collection',eid,title,tried,state(p))
    p.wait_for_function("(id)=>atlasStoryBridge.selectedEventId()===id",arg=eid,timeout=10000)
    tap(p,'#dossierBody [data-story-open="'+topic+'"]')
    p.wait_for_selector('.major-story-article[data-story-id="'+topic+'"]',timeout=20000)
    print('MAP TAP ENTRY',eid,original,flush=True)
    return original
def peek(p):
    print('PEEK DIAGNOSTIC',p.evaluate("""()=>{const e=document.getElementById('atlasMobilePeekMap'),r=e.getBoundingClientRect();return {w:innerWidth,h:innerHeight,coarse:matchMedia('(pointer:coarse)').matches,narrow:matchMedia('(max-width:680px), (max-width:980px) and (max-height:480px) and (pointer:coarse)').matches,display:getComputedStyle(e).display,hidden:e.hidden,rect:[r.x,r.y,r.width,r.height],dossier:document.getElementById('workspace').className,docWidth:document.documentElement.scrollWidth}}"""),flush=True)
    tap(p,'#atlasMobilePeekMap');p.wait_for_selector('#atlasMobileResumeDossier',state='visible');wait_map(p)
def resume(p):
    tap(p,'#atlasMobileResumeDossier');p.wait_for_selector('.major-story-article',state='visible');p.wait_for_timeout(300)
def reading(p):
    b=p.locator('#dossierBody');b.evaluate('(e)=>e.scrollTop=620');p.wait_for_timeout(120)
    s=b.evaluate('(e)=>e.scrollTop');assert s>0
    return s
def cabot_case(p,session,w,h):
    home(p,w,h,1497);place_map(p,'bristol-sail-1497');drag(p,session)
    original=marker_entry(p,'bristol-sail-1497',CABOT)
    scroll=reading(p)
    peek(p);peekstate=state(p)
    assert same_map(original,peekstate) and peekstate['year']==original['year'],('plain peek lost map',original,peekstate)
    resume(p)
    assert abs(p.locator('#dossierBody').evaluate('(e)=>e.scrollTop')-scroll)<=3,'plain resume lost scroll'
    target=p.locator('[data-story-event="departure-1498"]').first
    target.tap(timeout=10000)
    p.wait_for_selector('[data-mobile-story-map="departure-1498"]',timeout=10000)
    tap(p,'[data-mobile-story-map="departure-1498"]')
    p.wait_for_function("atlasStoryBridge.currentYear()===1498&&atlasStoryBridge.activeFocusId()==='departure-1498'")
    p.wait_for_timeout(1400)
    drag(p,session,60,-30)
    pinch(p,session)
    explored=state(p)
    assert explored['zoom']!=original['zoom'],'exercise a genuinely changed zoom'
    resume(p)
    assert p.evaluate('atlasStoryBridge.currentYear()')==1498
    # A deliberate peek/resume must keep the explored map, but explicit return must restore origin.
    scroll=reading(p);peek(p)
    assert same_map(explored,state(p)),('peek lost deliberately explored map',explored,state(p))
    resume(p);assert abs(p.locator('#dossierBody').evaluate('(e)=>e.scrollTop')-scroll)<=3
    tap(p,'[data-story-return]')
    p.wait_for_function("atlasStoryBridge.selectedEventId()==='bristol-sail-1497'")
    peek(p);after=state(p)
    p.screenshot(path=str(OUT/f'mobile-origin-cabot-{w}x{h}.png'))
    assert after['year']==original['year'] and same_map(original,after),('explicit return lost origin map',original,after)
def older_case(p,session,w,h):
    home(p,w,h,1857);place_map(p,'E19-AWD-1856-ANNEX');drag(p,session,35,8)
    original=marker_entry(p,'E19-AWD-1856-ANNEX',AWADH)
    reading(p);peek(p);resume(p)
    tap(p,'[data-story-return]')
    p.wait_for_function("atlasStoryBridge.selectedEventId()==='E19-AWD-1856-ANNEX'")
    peek(p);after=state(p)
    p.screenshot(path=str(OUT/f'mobile-origin-awadh-{w}x{h}.png'))
    assert after['year']==1857 and same_map(original,after),('prior-year event return lost original map year/viewport',original,after)
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    failures=[]
    for w,h in [(390,844),(320,568),(844,390)]:
        for name,fn in [('cabot',cabot_case),('older',older_case)]:
            ctx=browser.new_context(viewport={'width':w,'height':h},is_mobile=True,has_touch=True,device_scale_factor=2)
            p=ctx.new_page()
            # Keep the CDP session alive: detaching reset the browser touch profile
            # and made pointer:coarse false in the previous landscape simulation.
            session=ctx.new_cdp_session(p)
            session.send('Emulation.setTouchEmulationEnabled',{'enabled':True,'maxTouchPoints':5})
            try:
                fn(p,session,w,h);print(f'PASS ORIGIN {name} {w}x{h}',flush=True)
            except Exception as exc:
                failures.append(f'{name}-{w}x{h}');print(f'FAIL ORIGIN {name} {w}x{h}: {exc}',flush=True);traceback.print_exc()
                p.screenshot(path=str(OUT/f'mobile-origin-failure-{name}-{w}x{h}.png'))
            finally:ctx.close()
    browser.close()
    assert not failures,failures
