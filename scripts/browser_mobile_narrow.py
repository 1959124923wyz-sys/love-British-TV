import os
import traceback
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE=os.environ.get("ATLAS_TEST_URL","http://127.0.0.1:8765/")
OUT=Path("browser-smoke-results");OUT.mkdir(exist_ok=True)
def wait_ready(page):
    page.goto(BASE+"?review18c=1&year=1497",wait_until="domcontentloaded",timeout=90000)
    page.wait_for_function("document.getElementById('workspace')?.dataset.atlasReady==='true'&&!!window.atlasStoryBridge?.eventById('bristol-sail-1497')",timeout=240000)
    page.wait_for_function("!!window.HistoryStories&&document.getElementById('atlasMobileLegendToggle')",timeout=30000)
    page.wait_for_timeout(600)
def geom(page):
    return page.evaluate("""() => {
      const r=s=>{const e=document.querySelector(s),b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,b:b.bottom,r:b.right}};
      return {map:r('#map'),time:r('.time-panel'),site:r('.site'),head:r('.masthead'),width:innerWidth,height:innerHeight,scroll:document.documentElement.scrollWidth}
    }""")
def assert_layout(page,minimum=90):
    g=geom(page)
    assert g['scroll']<=g['width']+1,g
    assert g['site']['b']<=g['height']+2,g
    assert g['map']['h']>=minimum,g
    assert g['map']['b']<=g['time']['y']+2,g
    assert g['time']['b']<=g['site']['b']+2,g
    assert page.locator('#atlasMobileLegendToggle').is_visible()
    assert not page.locator('#atlasPersistentLegend').is_visible()
    assert page.locator('#prevYear').bounding_box()['height']>=44
    assert page.locator('#jumpYear').evaluate("(e)=>parseFloat(getComputedStyle(e).fontSize)")>=16
    assert page.locator('.chapter-segment small').first.is_visible() or page.locator('.time-panel').evaluate("(e)=>e.classList.contains('atlas-mobile-timeline-collapsed')")
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    ctx=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2)
    page=ctx.new_page()
    try:
        wait_ready(page);assert_layout(page,200)
        page.screenshot(path=str(OUT/'mobile-map-390.png'))
        page.locator('#atlasMobileLegendToggle').tap()
        page.wait_for_selector('#sidebar:not([aria-hidden=true]) #atlasPersistentLegend',state='visible')
        assert page.locator('#atlasPersistentLegend').evaluate("(e)=>e.previousElementSibling.classList.contains('chapter-facts')&&!e.closest('.map-stage')")
        assert page.locator('#atlasSemanticColorLegend>[data-map-color-kind]').count()==5
        assert page.locator('#atlasPersistentLegend').evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
        assert page.locator('#atlasPersistentLegend').evaluate("(e)=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight}")
        page.screenshot(path=str(OUT/'mobile-sidebar-legend-390.png'))
        page.locator('#mobileEventsToggle').tap()
        page.wait_for_function("document.getElementById('workspace').classList.contains('sidebar-collapsed')")
        page.wait_for_timeout(400)
        assert not page.locator('#atlasPersistentLegend').is_visible()
        g=geom(page)
        page.locator('#atlasMobileTimelineToggle').tap();page.wait_for_timeout(500)
        assert geom(page)['map']['h']>g['map']['h']+35
        assert page.locator('#jumpYear').is_visible()
        page.locator('#atlasMobileTimelineToggle').tap();page.wait_for_timeout(400)
        page.locator('#mobileEventsToggle').tap()
        page.wait_for_selector('#sidebar:not([aria-hidden=true])',state='visible')
        assert page.locator('#sidebar').bounding_box()['width']>=389
        assert page.locator('.map-stage').evaluate('(e)=>e.inert')
        page.locator('[data-eid="bristol-sail-1497"]').tap()
        page.wait_for_selector('#dossier:not([aria-hidden=true]) [data-locate-event="bristol-sail-1497"]')
        page.wait_for_selector('[data-story-open="cabot-bristol-atlantic-voyages-1496-1498"]',timeout=40000)
        assert page.locator('#dossier').bounding_box()['width']>=389
        page.locator('[data-story-open="cabot-bristol-atlantic-voyages-1496-1498"]').first.tap()
        page.wait_for_selector('.major-story-article',timeout=40000)
        article=page.locator('.major-story-article')
        assert article.evaluate("(e)=>e.scrollWidth<=e.clientWidth+2")
        assert page.locator('.story-section p').first.evaluate("(e)=>parseFloat(getComputedStyle(e).fontSize)")>=16
        page.locator('#dossierBody').evaluate("(e)=>e.scrollTop=400")
        scroll=page.locator('#dossierBody').evaluate("(e)=>e.scrollTop");assert scroll>0
        page.screenshot(path=str(OUT/'mobile-story-390.png'))
        page.locator('#atlasMobilePeekMap').tap()
        page.wait_for_selector('#atlasMobileResumeDossier',state='visible')
        assert not page.locator('#dossier').is_visible()
        page.locator('#atlasMobileResumeDossier').tap()
        page.wait_for_selector('.major-story-article',state='visible');page.wait_for_timeout(300)
        assert abs(page.locator('#dossierBody').evaluate("(e)=>e.scrollTop")-scroll)<=3
        anchor=page.locator('[data-story-event="return-1497"]').first
        anchor.scroll_into_view_if_needed();anchor.tap()
        page.wait_for_selector('[data-mobile-story-map="return-1497"]',timeout=10000)
        page.locator('[data-mobile-story-map="return-1497"]').tap()
        page.wait_for_selector('#atlasMobileResumeDossier',state='visible')
        page.wait_for_function("window.atlasStoryBridge.activeFocusId()==='return-1497'")
        assert page.evaluate("window.atlasStoryBridge.currentYear()")==1497
        page.locator('#atlasMobileResumeDossier').tap()
        page.wait_for_selector('.major-story-article',state='visible')
        page.locator('#resetDossier').tap();page.wait_for_timeout(300)
        assert not page.locator('#atlasMobileResumeDossier').is_visible()
        for w,h in [(320,568),(360,640),(430,932),(667,375),(844,390)]:
            page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(650)
            assert_layout(page,80)
            page.screenshot(path=str(OUT/f'mobile-map-{w}x{h}.png'))
        page.set_viewport_size({'width':1440,'height':900});page.wait_for_timeout(600)
        assert not page.locator('#atlasMobileLegendToggle').is_visible()
        assert page.locator('#atlasPersistentLegend').is_visible()
        assert not page.locator('.map-stage').evaluate('(e)=>e.inert')
        print('PASS real browser: six mobile viewport sizes, timeline, legend, story/map return, desktop isolation')

        # Second-pass acceptance: use actual taps in the full application, not fixture DOMs.
        # Cases are independent; log every result before failing the job.
        failures=[]
        page.set_default_timeout(10000)
        def check(name, fn):
            try:
                fn()
                print('ACCEPT PASS '+name, flush=True)
            except Exception as exc:
                failures.append(name)
                print('ACCEPT FAIL '+name+': '+str(exc)[:900], flush=True)
                traceback.print_exc()
                page.screenshot(path=str(OUT/('mobile-failure-'+name+'.png')))
        def mobile_home(w,h,year=1497):
            page.set_viewport_size({'width':w,'height':h})
            page.goto(BASE+('?review18c=1&review19c=1&year=' if year>=1800 else '?review18c=1&year=')+str(year),wait_until='domcontentloaded',timeout=90000)
            page.wait_for_function("document.getElementById('workspace')?.dataset.atlasReady==='true'&&!!window.HistoryStories&&!!document.getElementById('atlasMobileLegendToggle')",timeout=240000)
            page.wait_for_function("(y)=>window.atlasStoryBridge.currentYear()===y",arg=year)
            page.wait_for_timeout(350)
        def open_cabot():
            page.locator('#mobileEventsToggle').tap(timeout=5000)
            page.locator('[data-eid="bristol-sail-1497"]').tap(timeout=5000)
            page.locator('[data-story-open="cabot-bristol-atlantic-voyages-1496-1498"]').first.tap(timeout=10000)
            page.wait_for_selector('.major-story-article',timeout=15000)
        def visible_hit(selector):
            loc=page.locator(selector)
            assert loc.is_visible(),selector
            assert loc.evaluate("""e=>{const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2;return x>=0&&y>=0&&x<innerWidth&&y<innerHeight&&e.contains(document.elementFromPoint(x,y))}"""),selector
        def full_read(w,h):
            mobile_home(w,h);assert_layout(page,80)
            visible_hit('#mobileEventsToggle')
            open_cabot()
            assert page.locator('.major-story-article').evaluate("(e)=>e.scrollWidth<=e.clientWidth+2")
            assert page.locator('.map-stage').evaluate('(e)=>e.inert')
            page.locator('#dossierBody').evaluate('(e)=>e.scrollTop=600')
            scroll=page.locator('#dossierBody').evaluate('(e)=>e.scrollTop')
            assert scroll>0
            page.screenshot(path=str(OUT/f'mobile-story-{w}x{h}.png'))
            page.locator('#atlasMobilePeekMap').tap(timeout=5000)
            page.wait_for_selector('#atlasMobileResumeDossier',state='visible')
            print(f'PATH {w}x{h}: story peek/resume available',flush=True)
            visible_hit('#atlasMobileResumeDossier')
            page.locator('#atlasMobileResumeDossier').tap(timeout=5000)
            page.wait_for_selector('.major-story-article',state='visible')
            page.wait_for_timeout(250)
            assert abs(page.locator('#dossierBody').evaluate('(e)=>e.scrollTop')-scroll)<=3
            page.locator('[data-story-event="departure-1498"]').first.tap(timeout=5000)
            page.wait_for_selector('[data-mobile-story-map="departure-1498"]',timeout=5000)
            page.locator('[data-mobile-story-map="departure-1498"]').tap(timeout=5000)
            page.wait_for_function("window.atlasStoryBridge.currentYear()===1498&&window.atlasStoryBridge.activeFocusId()==='departure-1498'",timeout=5000)
            page.locator('#atlasMobileResumeDossier').tap(timeout=5000)
            page.wait_for_selector('.major-story-article',state='visible')
            print(f'PATH {w}x{h}: cross-year map and article resume complete',flush=True)
            page.locator('[data-story-return]').first.tap(timeout=5000)
            page.wait_for_function("window.atlasStoryBridge.currentYear()===1497&&window.atlasStoryBridge.selectedEventId()==='bristol-sail-1497'",timeout=5000)
            print(f'PATH {w}x{h}: original archive restored',flush=True)
            page.locator('[data-locate-event="bristol-sail-1497"]').tap(timeout=5000)
            page.wait_for_selector('#atlasMobileResumeDossier',state='visible')
            page.locator('#atlasMobileResumeDossier').tap(timeout=5000)
            page.wait_for_selector('[data-locate-event="bristol-sail-1497"]',state='visible')
            print(f'PATH {w}x{h}: archive-map-archive round trip complete',flush=True)
        for w,h in [(320,568),(360,640),(390,844),(430,932),(667,375),(844,390)]:
            check(f'read-{w}x{h}',lambda w=w,h=h:full_read(w,h))
        def parked_resize():
            mobile_home(390,844);open_cabot()
            page.locator('#dossierBody').evaluate('(e)=>e.scrollTop=400')
            original_scroll=page.locator('#dossierBody').evaluate('(e)=>e.scrollTop')
            assert original_scroll>0,'test needs a scrolled article'
            page.locator('#atlasMobilePeekMap').tap(timeout=5000)
            page.wait_for_selector('#atlasMobileResumeDossier',state='visible')
            page.set_viewport_size({'width':1440,'height':900});page.wait_for_timeout(500)
            page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(500)
            assert page.locator('.major-story-article').is_visible(), 'parked article not restored after crossing desktop breakpoint'
            after=page.locator('#dossierBody').evaluate('(e)=>e.scrollTop')
            assert abs(after-original_scroll)<=3, f'original reading scroll not restored: {original_scroll} -> {after}'
        check('parked-resize',parked_resize)
        def no_coordinate():
            # A genuine location-free record, verified from the existing Mysore chronology.
            mobile_home(390,844,1781)
            page.locator('#mobileEventsToggle').tap(timeout=5000)
            page.locator('[data-eid="E18C-MYS-1781-POLLILUR-COMPANY-VICTORY"]').tap(timeout=5000)
            page.locator('[data-story-open="E18-T17-MYSORE-WARS-PARTITION-1767-1799"]').first.tap(timeout=10000)
            page.wait_for_selector('.major-story-article',timeout=15000)
            eid='E18C-MYS-1784-MANGALORE-TREATY'
            target=page.locator('[data-story-event="'+eid+'"]').first
            item=page.evaluate('(id)=>window.atlasStoryBridge.eventById(id)',eid)
            assert item and item.get('lat') is None and item.get('lng') is None,'fixture must be an existing non-locatable event'
            target.tap(timeout=5000)
            page.wait_for_selector('.story-event-preview',timeout=5000)
            assert page.evaluate('window.atlasStoryBridge.currentYear()')==1784
            assert page.locator('[data-mobile-story-map="'+eid+'"]').count()==0
            visible_hit('[data-story-preview-close]')
            page.locator('[data-story-preview-close]').tap(timeout=5000)
            assert page.locator('.story-event-preview').count()==0
            assert page.locator('.major-story-article').is_visible()
            target.tap(timeout=5000)
            page.wait_for_selector('.story-event-preview',timeout=5000)
            page.locator('.story-preview-open').tap(timeout=5000)
            loc=page.locator('[data-locate-event="'+eid+'"]')
            loc.wait_for(state='visible',timeout=5000)
            assert loc.is_disabled(),'location-free event must not enable map action'
            page.locator('[data-story-back]').tap(timeout=5000)
            page.wait_for_selector('.major-story-article',state='visible')
        check('unlocated-preview',no_coordinate)
        def year_controls():
            mobile_home(320,568)
            assert page.locator('#prevYear').is_disabled(),'first year previous control must be disabled'  # 1497 is the first year; intentionally not a hit target.
            for sel in ['#nextYear','#jumpYear','#playBtn']:
                visible_hit(sel)
            page.locator('#nextYear').tap(timeout=5000)
            page.wait_for_function('window.atlasStoryBridge.currentYear()===1498',timeout=5000)
            visible_hit('#prevYear')
            page.locator('#prevYear').tap(timeout=5000)
            page.wait_for_function('window.atlasStoryBridge.currentYear()===1497',timeout=5000)
            print('PATH year: next and previous taps complete',flush=True)
            page.locator('#jumpYear').fill('1668')
            page.locator('#jumpYear').press('Enter')
            page.wait_for_function('window.atlasStoryBridge.currentYear()===1668',timeout=5000)
            page.locator('#mobileEventsToggle').tap(timeout=5000)
            search=page.locator('#seventeenthEventSearch')
            search.wait_for(state='visible',timeout=5000)
            page.wait_for_function("!document.getElementById('sidebar').inert",timeout=5000)
            search.tap(timeout=5000)
            search.fill('孟买')
            assert search.input_value()=='孟买','search input did not accept text'
            page.wait_for_function("document.getElementById('seventeenthSearchStatus').textContent.includes('找到')",timeout=5000)
            assert page.locator('#seventeenthSearchStatus').is_visible(),'search results status not visible'
            print('SEARCH '+page.locator('#seventeenthSearchStatus').inner_text(),flush=True)
            page.locator('#clearSeventeenthEventSearch').tap(timeout=5000)
            assert search.input_value()=='','search was not cleared'
            print('PATH year: direct jump and search/clear complete',flush=True)
            page.locator('#mobileEventsToggle').tap(timeout=5000)
            page.wait_for_function("!document.querySelector('.map-stage').inert",timeout=5000)
            for layer in ['#mapLayerEvents','#mapLayerTerritory']:
                original=page.locator(layer).is_checked()
                page.locator('label[for="'+layer[1:]+'"]').tap(timeout=5000)
                assert page.locator(layer).is_checked()!=original,layer+' failed to toggle'
                page.locator('label[for="'+layer[1:]+'"]').tap(timeout=5000)
                assert page.locator(layer).is_checked()==original,layer+' failed to restore'
        check('year-search-layers',year_controls)

        def map_gestures():
            mobile_home(390,844)
            before=page.evaluate('window.atlasReadViewport()')
            bounds=page.locator('#map').bounding_box()
            assert bounds and bounds['height']>160
            x=int(bounds['x']+bounds['width']*.65)
            y=int(bounds['y']+bounds['height']*.60)
            session=ctx.new_cdp_session(page)
            def touch(typ,points):
                session.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':a,'y':b,'id':i} for i,(a,b) in enumerate(points)]})
            try:
                touch('touchStart',[(x,y)])
                for dx in [-12,-24,-36,-48,-60,-72]:
                    touch('touchMove',[(x+dx,y)]);page.wait_for_timeout(25)
                touch('touchEnd',[])
                page.wait_for_function("(v)=>{const a=window.atlasReadViewport();return Math.abs(a.center.lng-v.center.lng)>0.1||Math.abs(a.center.lat-v.center.lat)>0.1}",arg=before,timeout=5000)
                page.wait_for_timeout(700)
                after=page.evaluate('window.atlasReadViewport()')
                assert after['zoom']==before['zoom'],'single touch drag changed zoom'
                touch('touchStart',[(x-20,y),(x+20,y)])
                for d in [25,35,45,55,65]:
                    touch('touchMove',[(x-d,y),(x+d,y)]);page.wait_for_timeout(35)
                touch('touchEnd',[])
                page.wait_for_function("(z)=>window.atlasReadViewport().zoom>z",arg=after['zoom'],timeout=5000)
                assert page.evaluate('window.atlasStoryBridge.currentYear()')==1497,'map gesture changed historical year'
            finally:
                session.detach()
        check('touch-pan-pinch',map_gestures)
        def archive_sources():
            mobile_home(390,844,1856)
            page.locator('#mobileEventsToggle').tap(timeout=5000)
            page.locator('[data-eid="E19-AWD-1856-ANNEX"]').tap(timeout=5000)
            details=page.locator('#dossierBody .source-details').first
            details.locator('summary').tap(timeout=5000)
            assert details.evaluate('(e)=>e.open'),'source details did not expand'
            page.evaluate("window.__mobileQAArchiveRoot=document.getElementById('dossierBody').firstElementChild")
            page.locator('[data-locate-event="E19-AWD-1856-ANNEX"]').tap(timeout=5000)
            page.wait_for_selector('#atlasMobileResumeDossier',state='visible')
            page.locator('#atlasMobileResumeDossier').tap(timeout=5000)
            page.wait_for_selector('#dossierBody .source-details',state='visible')
            assert details.evaluate('(e)=>e.open'),'expanded event sources were lost during archive-map-archive return'
            assert page.evaluate("window.__mobileQAArchiveRoot===document.getElementById('dossierBody').firstElementChild"),'archive was reconstructed instead of preserved'
        check('archive-source-disclosure',archive_sources)
        if failures:
            raise AssertionError('Second-pass failed cases: '+', '.join(failures))
        print('PASS second-pass full narrow touch-browser acceptance',flush=True)

    except Exception:
        page.screenshot(path=str(OUT/'mobile-failure.png'));raise
    finally:
        ctx.close();browser.close()
