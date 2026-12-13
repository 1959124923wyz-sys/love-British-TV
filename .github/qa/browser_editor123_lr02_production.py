#!/usr/bin/env python3
"""Real HTTP desktop mouse / desktop touch; no response interception."""
import json,os,sys
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
from editor149_lr02_period_expectations import verify_live,verify_public_row,expected_visible
from playwright.sync_api import sync_playwright
E=json.loads(Path('.github/qa/editor123-lr02-fixed-evidence.json').read_text(encoding='utf-8'))
R=E['route']; S=R['story_links'][0]['story_id']; P=R['segments'][0]
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
TOUCH=os.environ.get('ATLAS_DEVICE')=='touch'
PIXEL="""([a,b])=>{const h=document.querySelector('#map [data-route-id="LR02"]'),rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom();if(!h||!h.getScreenCTM())return null;const x=m.project(a,z),y=m.project(b,z);for(const f of [.5,.4,.6,.3,.7,.2,.8]){const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y);if(xx<=rect.left+8||xx>=rect.right-8||yy<=rect.top+8||yy>=rect.bottom-8||document.elementFromPoint(xx,yy)!==h)continue;const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;if(h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse())))return {x:xx,y:yy};}return null;}"""
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    ctx=browser.new_context(viewport={'width':1780,'height':1020},has_touch=TOUCH,is_mobile=False)
    p=ctx.new_page();p.set_default_timeout(30000)
    def load(y,q='',base='http://127.0.0.1:8765/'):
        p.goto(base+'?year='+str(y)+q,wait_until='domcontentloaded',timeout=90000)
        p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=90000)
    def click(s):
        l=p.locator(s).first
        l.tap() if TOUCH else l.click()
    def point(q):
        p.touchscreen.tap(q['x'],q['y']) if TOUCH else p.mouse.click(q['x'],q['y'])
    def selected(y,r='LR02'):
        p.wait_for_function("([y,r])=>atlasStoryBridge.currentYear()===y&&atlasStoryBridge.selectedEventId()===r",arg=[y,r])
    def story():
        p.locator(f'.major-story-article[data-story-id="{S}"]').wait_for(state='visible')
        p.wait_for_function("""()=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-finance')?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}""")
        t=p.locator('#story-section-finance').inner_text()
        assert all(x in t for x in E['paragraphs'])
        assert '11,000箱' in t
        assert p.locator('#story-section-finance [data-long-route-jump="LR01"]').count()==1
        assert p.locator('#story-section-finance [data-long-route-jump="LR02"]').count()==1
    def roundtrip(y):
        click(f'[data-long-route-id="LR02"][data-long-route-story="{S}"][data-long-route-section="finance"]')
        story();click('.major-story-header [data-story-return]');selected(y)
    def view(a,b):
        if p.locator('#resetDossier').is_visible():click('#resetDossier')
        p.evaluate("""([a,b])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds([a,b]),{maxZoom:9,padding:[120,120],animate:false});}""",[a,b])
        p.wait_for_timeout(250)
    def hit(i,y):
        a,b=P[i:i+2];view(a,b)
        p.wait_for_function("()=>!!document.querySelector('#map [data-route-id=\"LR02\"]')")
        q=None
        for _ in range(60):
            p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
            one=p.evaluate(PIXEL,[a,b]);p.wait_for_timeout(100);two=p.evaluate(PIXEL,[a,b])
            if one and one==two:q=two;break
        assert q,('no topmost physical pixel',i,y)
        point(q);selected(y);roundtrip(y)
    try:
        load(1837,'&route=LR02',base='http://127.0.0.1:8766/')
        old=p.evaluate('atlasStoryBridge.publicRouteAuditCatalog()')
        assert not any(x['route']['id']=='LR02' for x in old)
        assert not p.locator('#map [data-route-id="LR02"]').count()
        load(1837)
        cat=p.evaluate('atlasStoryBridge.publicRouteAuditCatalog()')
        lr38=json.loads(Path('.github/qa/editor128-lr38-fixed-evidence.json').read_text(encoding='utf-8'))['registry'][0]
        extra=[x for x in cat if x['route']['id']=='LR38']
        added={'LR02'}
        if extra:
            assert not any(x['route']['id']=='LR38' for x in old)
            assert extra==[{'year':1763,'mode':'rolling4','route':lr38['route']}]
            live=ctx.request.get('http://127.0.0.1:8765/data/long-running-routes.json').json()
            assert [x for x in live['sources'] if x['id'] in {q['id'] for q in lr38['sources']}]==lr38['sources']
            added.add('LR38')
        import hashlib
        raw=Path('.github/qa/editor129-lisbon-evidence.json').read_bytes()
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='089d144f9ac7ad59b3cd34e2493936cc56e767e7'
        lisbon=json.loads(raw)['registry'][0]
        extra=[x for x in cat if x['route']['id']=='LR38-LISBON']
        if extra:
            assert not any(x['route']['id']=='LR38-LISBON' for x in old)
            assert extra==[{'year':1793,'mode':'rolling4','route':lisbon['route']}]
            live=ctx.request.get('http://127.0.0.1:8765/data/long-running-routes.json').json()
            assert [x for x in live['sources'] if x['id'] in {q['id'] for q in lisbon['sources']}]==lisbon['sources']
            added.add('LR38-LISBON')
        raw=Path('.github/qa/editor131-mauritius-evidence.json').read_bytes()
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='308bc8951f5677019ec46752695f6be8e7a2bd44'
        mu=json.loads(raw); mid=mu['route']['id']
        extra=[x for x in cat if x['route']['id']==mid]
        if extra:
            assert not any(x['route']['id']==mid for x in old)
            assert extra==[{'year':1834,'mode':'rolling4','route':mu['route']}]
            live=ctx.request.get('http://127.0.0.1:8765/data/long-running-routes.json').json()
            assert [x for x in live['sources'] if x['id'] in {q['id'] for q in mu['sources']}]==mu['sources']
            added.add(mid)
        raw=Path('.github/qa/editor132-bombay-evidence.json').read_bytes()
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='711f033a4f82f9f3248b1a2a90a1f9cf626c6834'
        bom=json.loads(raw); bid=bom['route']['id']
        extra=[x for x in cat if x['route']['id']==bid]
        if extra:
            assert not any(x['route']['id']==bid for x in old)
            assert extra==[{'year':1834,'mode':'rolling4','route':bom['route']}]
            live=ctx.request.get('http://127.0.0.1:8765/data/long-running-routes.json').json()
            assert [x for x in live['sources'] if x['id'] in {q['id'] for q in bom['sources']}]==bom['sources']
            added.add(bid)
        raw=Path('.github/qa/editor134-madras-evidence.json').read_bytes()
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='9398bc728fa6cbc46a3aae48d0d19901f758a96d'
        mad=json.loads(raw); mid=mad['route']['id']
        extra=[x for x in cat if x['route']['id']==mid]
        if extra:
            assert not any(x['route']['id']==mid for x in old)
            assert extra==[{'year':1844,'mode':'rolling4','route':mad['route']}]
            live=ctx.request.get('http://127.0.0.1:8765/data/long-running-routes.json').json()
            assert [x for x in live['sources'] if x['id'] in {q['id'] for q in mad['sources']}]==mad['sources']
            added.add(mid)
        from rio_browser_expectations import checked_public_rows
        added.update(checked_public_rows(cat,ctx.request.get('http://127.0.0.1:8765/data/long-running-routes.json').json()))
        assert old==[x for x in cat if x['route']['id'] not in added]
        assert sum(x['route']['id']=='LR02' for x in cat)==1
        live=verify_live()
        assert ctx.request.get('http://127.0.0.1:8765/data/long-running-routes.json').json()==live
        approved=next(r for r in live['routes'] if r['id']=='LR02')
        verify_public_row(cat)
        assert approved['valid_years']==R['valid_years']==[1837,1838]
        assert p.evaluate("matchMedia('(pointer:coarse)').matches")==TOUCH
        for y in range(1830,1841):
            load(y)
            for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
                click('#'+mode)
                for attr,n in [('data-route-id',1),('data-route-visual-id',1),('data-long-route-endpoint',2)]:
                    assert p.locator(f'#map [{attr}="LR02"]').count()==n*int(expected_visible(approved,y)),(y,mode,attr)
        for y in (1837,1838):
            load(y)
            for i in sorted({0,(len(P)-2)//2,len(P)-2}):hit(i,y)
            for i in (0,1):
                a,b=P[:2] if i==0 else P[-2:];view(a,b)
                l=p.locator(f'#map [data-long-route-endpoint="LR02"][data-endpoint-index="{i}"]')
                l.wait_for(state='visible')
                q=l.evaluate("""e=>{const b=e.getBoundingClientRect();for(const f of [.5,.3,.7])for(const g of [.5,.3,.7]){const x=b.x+b.width*f,y=b.y+b.height*g;if(document.elementFromPoint(x,y)===e)return {x,y};}return null;}""")
                assert q,(y,i,'endpoint occluded');point(q);selected(y);roundtrip(y)
            load(y,'&route=LR02');selected(y)
            p.reload(wait_until='domcontentloaded');selected(y)
            p.screenshot(path=str(OUT/f'editor123-{y}-{TOUCH}-map.png'))
        load(1839,'&story='+S+'&event=E19-OP-1839-CALCUTTA-AUCTIONS')
        story();click('#story-section-finance [data-long-route-jump="LR02"]');selected(1838)
        click('[data-story-back]');story()
        click('#story-section-finance [data-long-route-jump="LR01"]');selected(1832,'LR01')
        click('[data-story-back]');story()
        p.screenshot(path=str(OUT/f'editor123-{TOUCH}-finance.png'))
        load(1839,'&route=LR02');assert p.evaluate("atlasStoryBridge.selectedEventId()!=='LR02'")
        print('PASS LR02 real desktop',TOUCH,flush=True)
    except Exception:
        p.screenshot(path=str(OUT/f'editor123-{TOUCH}-failure.png'))
        raise
    finally:
        ctx.close();browser.close()
