"""Independent desktop visitor tests; run against a checkout served by http.server."""
import os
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
]
def browser():
    opts=Options()
    for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020','--incognito'):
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

for i,(y,s,e) in enumerate(CASES):
    d=browser()
    try:
        d.get(BASE+'?year='+str(y));ready(d,y)
        js(d,"window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",e)
        click(d,'[data-story-open="'+s+'"]');article(d,y,s)
        same_link(d.current_url,y,s,e)
        if i==0:
            # Grant the local test origin clipboard permissions and read actual clipboard.
            p=urlparse(BASE)
            d.execute_cdp_cmd('Browser.grantPermissions',{'origin':p.scheme+'://'+p.netloc,'permissions':['clipboardReadWrite','clipboardSanitizedWrite']})
        else:
            # Deliberate clipboard denial: the selectable fallback must be visible.
            js(d,"Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:()=>Promise.reject(new Error('test denial'))}})")
        click(d,'[data-story-share]')
        WebDriverWait(d,20).until(lambda _:js(d,"return !document.querySelector('[data-story-share-status]').hidden"))
        if i==0:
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
    # Separate incognito browser, no prior app state; open the actual copied URL.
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
    # Existing published 17C story; no regional whitelist in implementation.
    y,s,e=1606,'E6-T05','1600S-E018'
    d.get(expected(y,s,e));ready(d,y);article(d,y,s);verify_return(d,y,s,e)
    d.get(expected(1497,CASES[0][1],'1560S-E021'));ready(d,1497)
    # Manifest and restore are asynchronous: wait for actual public entry on a valid event.
    js(d,"window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById('bristol-sail-1497'))")
    WebDriverWait(d,30).until(lambda _:d.find_elements(By.CSS_SELECTOR,'[data-story-open="'+CASES[0][1]+'"]'))
    assert not d.find_elements(By.CSS_SELECTOR,'.major-story-article')
    print('PASS 17C public link and invalid future-origin fallback',flush=True)
finally:d.quit()
