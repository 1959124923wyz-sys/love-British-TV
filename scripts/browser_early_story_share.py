"""Independent desktop visitor tests; run against a checkout served by http.server."""
import os
import sys
import time
from pathlib import Path
from urllib.parse import urlencode, urlparse, parse_qs
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

BASE=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/').rstrip('/')+'/'
OUT=Path(__file__).resolve().parents[1]/'browser-smoke-results'
OUT.mkdir(exist_ok=True)
CASES=[
    (1497,'cabot-bristol-atlantic-voyages-1496-1498','bristol-sail-1497'),
    (1568,'hawkins-lovell-atlantic-enslavement-1562-1569','1560S-E021'),
    (1847,'E19-T10-IRISH-FAMINE-EVICTIONS-ESTATES','E19-IR-1847-QUARTER-ACRE-RULE'),
    (1959,'E20-KEN-HOLA','E20-KEN-LAW59'),
    (1999,'E20-T089-PACIFIC-NUCLEAR-COMMUNITIES-1957-1999','E20-T089-ACT'),
]
def browser():
    opts=Options()
    for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):
        opts.add_argument(arg)
    return webdriver.Chrome(options=opts)
def js(d,code,*args): return d.execute_script(code,*args)
def ready(d,y):
    WebDriverWait(d,180).until(lambda _:js(d,"return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.currentYear()===arguments[0]",y))
def click(d,selector):
    def hit(_):
        nodes=d.find_elements(By.CSS_SELECTOR,selector)
        if not nodes:return False
        b=nodes[0]
        js(d,"arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})",b)
        return b if b.is_displayed() and b.is_enabled() and js(d,"const b=arguments[0],r=b.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!h&&(h===b||b.contains(h))",b) else False
    WebDriverWait(d,30).until(hit).click()
def article(d,y,s):
    WebDriverWait(d,180).until(lambda _:js(d,"return document.querySelector('.major-story-article')?.dataset.storyId===arguments[0]&&!!document.querySelector('[data-story-share]')&&window.atlasStoryBridge.currentYear()===arguments[1]",s,y))
    assert d.find_element(By.CSS_SELECTOR,'[data-story-share]').is_displayed()
def expected(y,s,e):return BASE+'?'+urlencode({'year':y,'story':s,'event':e})
def same_link(actual,y,s,e):
    assert parse_qs(urlparse(actual).query)=={'year':[str(y)],'story':[s],'event':[e]},actual
    assert urlparse(actual).path==urlparse(BASE).path
def verify_return(d,y,s,e):
    click(d,'.major-story-header [data-story-return]')
    WebDriverWait(d,30).until(lambda _:js(d,"return window.atlasStoryBridge.selectedEventId()===arguments[0]&&!document.querySelector('.major-story-article')",e))
    assert js(d,"return window.atlasStoryBridge.currentYear()")==y
    assert parse_qs(urlparse(d.current_url).query)=={'year':[str(y)]}
    click(d,'[data-story-open="'+s+'"]')
    article(d,y,s)


def reading_position(d):
    return js(d,"""
        const body=document.getElementById('dossierBody'), top=body.getBoundingClientRect().top+body.clientTop;
        const section=[...body.querySelectorAll('.major-story-article .story-section')].find(s=>{
            const r=s.getBoundingClientRect();return r.top<=top+2&&r.bottom>top+2;
        });
        return {scroll:body.scrollTop,section:section?.id||null,offset:section?top-section.getBoundingClientRect().top:0};
    """)
def scroll_to_section(d,section_id):
    js(d,"""
        const body=document.getElementById('dossierBody'), section=document.getElementById(arguments[0]);
        body.scrollTop+=section.getBoundingClientRect().top-body.getBoundingClientRect().top-body.clientTop+32;
    """,section_id)
    WebDriverWait(d,10).until(lambda _:reading_position(d)['section']==section_id)
    return reading_position(d)

RESUME_KEY='atlas.reader.reload.v1'
def assert_top(d):
    time.sleep(.4)
    assert reading_position(d)['scroll']<=2,reading_position(d)

def resume_case(y,s,e,section_id):
    d=browser()
    try:
        link=expected(y,s,e)
        d.get(link);ready(d,y);article(d,y,s)
        assert_top(d)
        if y==1847:
            # Reuse the existing nested chronology state when present.
            nested=js(d,"""
                const n=document.querySelector('.story-chronology');
                n.open=true;const list=n.querySelector('.story-chronology-scroll');
                list.scrollTop=140;return list.scrollTop;
            """)
            assert nested>0
        before=scroll_to_section(d,section_id)
        assert before['scroll']>200
        assert js(d,"return sessionStorage.getItem(arguments[0])===null",RESUME_KEY)
        d.save_screenshot(str(OUT/f'early-share-resume-{y}-before.png'))
        d.refresh();ready(d,y);article(d,y,s)
        WebDriverWait(d,10).until(lambda _:reading_position(d)['section']==section_id)
        time.sleep(.5)
        after=reading_position(d)
        same_link(d.current_url,y,s,e)
        assert after['section']==before['section'],(before,after)
        assert abs(after['offset']-before['offset'])<=10,(before,after)
        assert js(d,"return sessionStorage.getItem(arguments[0])===null",RESUME_KEY)
        if y==1847:
            assert js(d,"return document.querySelector('.story-chronology').open")
            assert abs(js(d,"return document.querySelector('.story-chronology-scroll').scrollTop")-nested)<=2
        d.save_screenshot(str(OUT/f'early-share-resume-{y}-after.png'))
        print(f'PASS resume {y}: before={before}, after={after}',flush=True)
        # Repeat after a desktop resize, with the same anchor rather than stale pixels.
        d.set_window_size(1440,900)
        time.sleep(.4)
        before=scroll_to_section(d,section_id)
        d.refresh();ready(d,y);article(d,y,s)
        WebDriverWait(d,10).until(lambda _:reading_position(d)['section']==section_id)
        time.sleep(.4)
        assert abs(reading_position(d)['offset']-before['offset'])<=10
        same_link(d.current_url,y,s,e)
        # Even with a cloned sessionStorage snapshot, opener-created new tabs are
        # ordinary navigations, not reloads. Simulate the snapshot only for this
        # isolation fixture; both actual reload checks above used native pagehide.
        js(d,"window.dispatchEvent(new PageTransitionEvent('pagehide'))")
        assert js(d,"return sessionStorage.getItem(arguments[0])!==null",RESUME_KEY)
        original=d.current_window_handle
        js(d,"window.open(arguments[0],'_blank')",link)
        WebDriverWait(d,15).until(lambda _:len(d.window_handles)==2)
        d.switch_to.window(next(h for h in d.window_handles if h!=original))
        ready(d,y);article(d,y,s);assert_top(d)
        assert js(d,"return sessionStorage.getItem(arguments[0])===null",RESUME_KEY)
        d.close();d.switch_to.window(original)
        # Leaving via the normal reader action and opening the same article anew
        # must not revive a previous scroll position.
        verify_return(d,y,s,e);assert_top(d)
        d.refresh();ready(d,y);article(d,y,s);assert_top(d)
        print(f'PASS isolation {y}: repeat reload, cloned new tab, return/reopen at top',flush=True)
    except Exception:
        d.save_screenshot(str(OUT/f'early-share-resume-{y}-failure.png'));raise
    finally:d.quit()
    # New profile visiting the identical share link never receives the snapshot.
    d=browser()
    try:
        d.get(link);ready(d,y);article(d,y,s);assert_top(d)
        same_link(d.current_url,y,s,e)
        print(f'PASS fresh visitor {y}: article opens at top',flush=True)
    finally:d.quit()

resume_case(1568,CASES[1][1],CASES[1][2],'story-section-capture')
resume_case(1847,CASES[2][1],CASES[2][2],'story-section-t10-06')

# Storage denial is an optional capability failure, not a reader failure.
d=browser()
try:
    d.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument',{'source':"""
        Object.defineProperty(window,'sessionStorage',{get(){throw new DOMException('blocked','SecurityError')}});
    """})
    y,s,e=CASES[2]
    d.get(expected(y,s,e));ready(d,y);article(d,y,s)
    scroll_to_section(d,'story-section-t10-06')
    d.refresh();ready(d,y);article(d,y,s);assert_top(d)
    verify_return(d,y,s,e)
    print('PASS storage denial: share, refresh and return remain usable',flush=True)
finally:d.quit()

# Visible does not imply published. In particular, the 18C Cape predecessor
# remains a research preview even in the default anonymous reader.
EXCLUDED=[
    (1795,'E18-T25-CAPE-INVASION-KHOEKHOE-XHOSA-1795-1799','E18C-CAP-1795-SIMONS-BAY-BRITISH-FLEET','data/stories/serial/e18-t25-cape-invasion-khoekhoe-xhosa-1795-1799.json','18c-preview','review18c'),
    (1892,'E19-BENIN-PALACE-LOOTING','E19-BEN-1892-TREATY','data/stories/serial/e19-benin-palace-looting-1890-1899.json','19c-review','review19c'),
    (1903,'E20-T065-SEYCHELLES-PLANTATIONS-LABOUR-EXILE-1900-1976','E20-T065-CROWN03','data/stories/serial/e20-t065-seychelles-plantations-labour-exile-1900-1976.json','20c-public-draft','review20c'),
]
def no_share(y,s,e,article_file,label,flag=None):
    """Verify direct rejection before any interaction, then the visible article itself."""
    d=browser()
    try:
        d.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument',{'source':'performance.setResourceTimingBufferSize(10000);'})
        suffix='&'+flag+'=1' if flag else ''
        d.get(expected(y,s,e)+suffix);ready(d,y)
        WebDriverWait(d,180).until(lambda _:js(d,"""
            const bridge=window.atlasStoryBridge, reader=window.HistoryStories;
            const record=bridge?.eventById(arguments[0]);
            return !!record&&!!reader?.eventLinkMarkup(record,'event').includes(arguments[1])&&
                performance.getEntriesByType('resource').some(r=>r.name.includes('/data/stories/serial/preview-18c-index.json')&&r.responseEnd>0);
            """,e,s))
        until=time.monotonic()+5
        while time.monotonic()<until:
            assert js(d,"return !document.querySelector('.major-story-article,[data-story-share]')"), 'unexpected direct story restoration'
            assert not js(d,"return performance.getEntriesByType('resource').some(r=>new URL(r.name).pathname.endsWith(arguments[0]))",'/'+article_file), 'unexpected article fetch'
            assert js(d,"return window.atlasStoryBridge.currentYear()")==y
            time.sleep(.1)
        d.get(BASE+'?year='+str(y)+suffix);ready(d,y)
        js(d,"window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",e)
        click(d,'[data-story-open="'+s+'"]')
        WebDriverWait(d,180).until(lambda _:js(d,"return document.querySelector('.major-story-article')?.dataset.storyId===arguments[0]",s))
        assert not d.find_elements(By.CSS_SELECTOR,'[data-story-share]')
        assert 'story' not in parse_qs(urlparse(d.current_url).query)
        assert 'event' not in parse_qs(urlparse(d.current_url).query)
        d.save_screenshot(str(OUT/f'early-share-{label}.png'))
        print(f'PASS {label}: visible article remains readable but cannot be shared/restored',flush=True)
    except Exception:
        d.save_screenshot(str(OUT/f'early-share-{label}-failure.png'));raise
    finally:d.quit()

if '--baseline' in sys.argv:
    no_share(*EXCLUDED[0][:-1])
    no_share(*CASES[2],'data/stories/serial/e19-t10-irish-famine-evictions-estates-1842-1861.json','baseline-1847')
    no_share(*CASES[3],'data/stories/serial/e20-hola-kenya-1950-1959.json','baseline-1959')
    sys.exit(0)

for i,(y,s,e) in enumerate(CASES):
    d=browser()
    try:
        d.get(BASE+'?year='+str(y));ready(d,y)
        js(d,"window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",e)
        click(d,'[data-story-open="'+s+'"]');article(d,y,s)
        same_link(d.current_url,y,s,e)
        if i%2==0:
            # Grant the local test origin clipboard permissions and read actual clipboard.
            p=urlparse(BASE)
            d.execute_cdp_cmd('Browser.grantPermissions',{'origin':p.scheme+'://'+p.netloc,'permissions':['clipboardReadWrite','clipboardSanitizedWrite']})
        else:
            # Deliberate clipboard denial: the selectable fallback must be visible.
            js(d,"Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:()=>Promise.reject(new Error('test denial'))}})")
        click(d,'[data-story-share]')
        WebDriverWait(d,20).until(lambda _:js(d,"return !document.querySelector('[data-story-share-status]').hidden"))
        if i%2==0:
            assert '已复制' in d.find_element(By.CSS_SELECTOR,'[data-story-share-status]').text
            link=d.execute_async_script("const done=arguments[0];navigator.clipboard.readText().then(done,e=>done(String(e)))")
        else:
            fallback=d.find_element(By.CSS_SELECTOR,'[data-story-share-url]')
            assert fallback.is_displayed()
            link=fallback.get_attribute('value')
            assert js(d,"const n=document.querySelector('[data-story-share-url]');return n.selectionStart===0&&n.selectionEnd===n.value.length")
        same_link(link,y,s,e)
        d.save_screenshot(str(OUT/f'early-share-{y}-copy.png'))
    except Exception:
        d.save_screenshot(str(OUT/f'early-share-{y}-copy-failure.png'));raise
    finally:d.quit()
    # Separate fresh WebDriver profile, no prior app state; open the actual copied URL.
    d=browser()
    try:
        d.get(link);ready(d,y);article(d,y,s)
        d.refresh();ready(d,y);article(d,y,s)
        same_link(d.current_url,y,s,e)
        verify_return(d,y,s,e)
        d.save_screenshot(str(OUT/f'early-share-{y}-restored.png'))
        print(f'PASS {y}: copy/direct fresh browser, refresh and exact origin return',flush=True)
    except Exception:
        d.save_screenshot(str(OUT/f'early-share-{y}-restore-failure.png'));raise
    finally:d.quit()

d=browser()
try:
    # Existing published 17C story: fresh deep link, refresh and exact return.
    y,s,e=1606,'E6-T05','1600S-E018'
    d.get(expected(y,s,e));ready(d,y);article(d,y,s)
    same_link(d.current_url,y,s,e)
    d.refresh();ready(d,y);article(d,y,s)
    same_link(d.current_url,y,s,e);verify_return(d,y,s,e)
    d.save_screenshot(str(OUT/'early-share-1606-restored.png'))
    print('PASS 1606: direct open, refresh and exact origin return',flush=True)
except Exception:
    d.save_screenshot(str(OUT/'early-share-1606-restore-failure.png'));raise
finally:d.quit()

def rejected_link(y,s,e,control_event,control_story,article_file,label):
    """Do not interact with the page before verifying rejection; doing so cancels restoration."""
    d=browser()
    try:
        d.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument',{'source':'performance.setResourceTimingBufferSize(10000);'})
        d.get(expected(y,s,e));ready(d,y)
        # Wait for the real event/story registry and last optional manifest request,
        # without clicking an event or invalidating the pending restoration.
        WebDriverWait(d,180).until(lambda _:js(d,"""
            const bridge=window.atlasStoryBridge, reader=window.HistoryStories;
            const record=bridge?.eventById(arguments[0]);
            return !!record&&!!reader?.eventLinkMarkup(record,'event').includes(arguments[1])&&
                performance.getEntriesByType('resource').some(r=>r.name.includes('/data/stories/serial/preview-18c-index.json')&&r.responseEnd>0);
            """,control_event,control_story))
        # A wrong link used to start an article fetch. Assert both no request and
        # no article/dossier takeover during a quiet post-initialization interval.
        until=time.monotonic()+5
        while time.monotonic()<until:
            assert js(d,"return !document.querySelector('.major-story-article,[data-story-share]')"), 'invalid link rendered an article'
            assert not js(d,"return performance.getEntriesByType('resource').some(r=>new URL(r.name).pathname.endsWith(arguments[0]))",'/'+article_file), 'invalid link fetched an article'
            assert js(d,"return window.atlasStoryBridge.currentYear()")==y
            time.sleep(.1)
        d.save_screenshot(str(OUT/f'early-share-{label}-rejected.png'))
        # A visitor can still open the actual related story after rejection.
        js(d,"window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",control_event)
        click(d,'[data-story-open="'+control_story+'"]')
        article(d,y,control_story)
        print(f'PASS {label}: rejected without interaction; valid entry remains usable',flush=True)
    except Exception:
        d.save_screenshot(str(OUT/f'early-share-{label}-failure.png'));raise
    finally:d.quit()

# The origin really exists, predates 1568, and belongs ONLY to the Cabot story.
# Its year is valid, so a future-date guard cannot mask the membership bug.
rejected_link(1568,CASES[1][1],CASES[0][2],CASES[1][2],CASES[1][1],
              'data/stories/hawkins-lovell-atlantic-enslavement-1562-1569.json','mismatched-origin')
# Preserve the distinct future-event guard using a genuinely associated pair.
rejected_link(1497,CASES[1][1],CASES[1][2],CASES[0][2],CASES[0][1],
              'data/stories/hawkins-lovell-atlantic-enslavement-1562-1569.json','future-origin')

# A genuinely multi-linked event must open each associated article, not just
# the first registry entry. Check refresh, exact return and both entry buttons.
for i,s in enumerate(('munster-desmond-1579-1586','munster-plantation-land-grants-and-aftermath-1584-1589')):
    d=browser()
    try:
        y,e=1586,'1580S-E029'
        d.get(expected(y,s,e));ready(d,y);article(d,y,s)
        same_link(d.current_url,y,s,e)
        d.refresh();ready(d,y);article(d,y,s)
        click(d,'.major-story-header [data-story-return]')
        WebDriverWait(d,30).until(lambda _:js(d,"return window.atlasStoryBridge.selectedEventId()===arguments[0]&&!document.querySelector('.major-story-article')",e))
        assert js(d,"return window.atlasStoryBridge.currentYear()")==y
        assert parse_qs(urlparse(d.current_url).query)=={'year':[str(y)]}
        assert all(d.find_elements(By.CSS_SELECTOR,'[data-story-open="'+related+'"]') for related in
                   ('munster-desmond-1579-1586','munster-plantation-land-grants-and-aftermath-1584-1589'))
        click(d,'[data-story-open="'+s+'"]');article(d,y,s)
        d.save_screenshot(str(OUT/f'early-share-1586-multi-{i}.png'))
        print(f'PASS shared event {e}: {s}',flush=True)
    except Exception:
        d.save_screenshot(str(OUT/f'early-share-1586-multi-{i}-failure.png'));raise
    finally:d.quit()


# Default visitor and explicit review mode must both reject unapproved sharing.
for case in EXCLUDED:
    no_share(*case[:-1])
    no_share(*case[:-2],case[-2]+'-review-flag',case[-1])
