import os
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
        assert page.locator('#atlasPersistentLegend').is_visible()
        assert page.locator('#atlasSemanticColorLegend>[data-map-color-kind]').count()>0
        page.locator('#atlasMobileLegendToggle').tap()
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
    except Exception:
        page.screenshot(path=str(OUT/'mobile-failure.png'));raise
    finally:
        ctx.close();browser.close()
