"""Desktop reading-navigation regression. No historical data or boundaries changed."""
import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

out=Path(__file__).resolve().parents[1]/'browser-smoke-results'
out.mkdir(exist_ok=True)
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):
    opts.add_argument(arg)
driver=webdriver.Chrome(options=opts)
wait=WebDriverWait(driver,180)
js=lambda q,*a:driver.execute_script(q,*a)
origin='E19-IR-1847-QUARTER-ACRE-RULE'
old='E19-IR-1842-SKIBBEREEN-WORKHOUSE-OPENS'
other='E19-IR-1861-LETTERKENNY-RELIEF-APPEALS'
story='E19-T10-IRISH-FAMINE-EVICTIONS-ESTATES'
def year_is(y):
    wait.until(lambda _:js("return window.atlasStoryBridge.currentYear()===arguments[0]",y))
def open_event(id):
    js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",id)
try:
    driver.get(os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')+'?year=1849')
    wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&!!window.atlasStoryBridge?.eventById(arguments[0])&&!!window.HistoryStories?.openStory",other))
    year_is(1849)
    # Explicit older focus must not alter year or appear as a newly invented event.
    js("window.atlasStoryBridge.focusEvent(window.atlasStoryBridge.eventById(arguments[0]))",old)
    wait.until(lambda _:js("return window.atlasDensityAudit?.().eligibleKeys.includes('event:'+arguments[0])",old))
    year_is(1849)
    # A new dossier cancels stale pending pan and playback.
    js("document.getElementById('playBtn').click()")
    assert js("return document.getElementById('playBtn').getAttribute('aria-pressed')")== 'true'
    open_event(origin)
    assert js("return document.getElementById('playBtn').getAttribute('aria-pressed')")== 'false'
    assert js("return window.atlasStoryBridge.activeFocusId()")==None
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'[data-story-open="'+story+'"]'))>0)
    js("window.HistoryStories.openStory(arguments[0],false,arguments[1])",story,origin)
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+other+'"]'))>0)
    assert js("return window.atlasStoryBridge.selectedEventId()")== ''
    el=driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+other+'"]')
    js("arguments[0].scrollIntoView({block:'center'});arguments[0].dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true}))",el)
    year_is(1861)
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'[data-story-back]'))>0)
    driver.find_element(By.CSS_SELECTOR,'[data-story-back]').click()
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'.major-story-article'))>0)
    el=driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-return]')
    js("arguments[0].click()",el)
    year_is(1847)
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",origin))
    assert not driver.find_elements(By.CSS_SELECTOR,'[data-story-back]')
    driver.save_screenshot(str(out/'reading-navigation-return.png'))
    # Real combined guide: click, focus on map, open exact archive, restore article link.
    js("window.HistoryStories.openStory(arguments[0],false,arguments[1])",story,origin)
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'.story-geography-guide [data-story-index-event]'))==5)
    guide_id='E19-IR-1846-SKIBBEREEN-WAGE-MARCH'
    selector='.story-geography-guide [data-story-index-event="'+guide_id+'"]'
    point=driver.find_element(By.CSS_SELECTOR,selector)
    zoom=js("return window.atlasReadViewport().zoom")
    js("arguments[0].scrollIntoView({block:'center'});arguments[0].click()",point)
    year_is(1846)
    wait.until(lambda _:js("return window.atlasStoryBridge.activeFocusId()===arguments[0]",guide_id))
    wait.until(lambda _:js("const e=window.atlasStoryBridge.eventById(arguments[0]),c=window.atlasReadViewport().center;return Math.abs(c.lat-e.lat)<1.4&&Math.abs(c.lng-e.lng)<1.4",guide_id))
    assert js("return window.atlasReadViewport().zoom")==zoom
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'.story-geography-guide [data-story-open-event="'+guide_id+'"]'))==1)
    driver.find_element(By.CSS_SELECTOR,'.story-geography-guide [data-story-open-event="'+guide_id+'"]').click()
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",guide_id))
    driver.find_element(By.CSS_SELECTOR,'[data-story-back]').click()
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,selector))==1)
    wait.until(lambda _:js("return document.activeElement?.dataset.storyIndexEvent===arguments[0]",guide_id))
    driver.save_screenshot(str(out/'reading-geography-combined.png'))
    js("document.querySelector('.major-story-article [data-story-return]').click()")
    year_is(1847)
    # Date input failure restores actual map year.
    js("const el=document.getElementById('jumpYear');el.value='9999';el.dispatchEvent(new Event('change'))")
    year_is(1847)
    assert js("return document.getElementById('jumpYear').value")=='1847'
    # The real Cabot first-frame context must work without inventing a 1496 map.
    driver.get(os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')+'?year=1497')
    wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&!!window.HistoryStories?.openStory"))
    year_is(1497)
    open_event('bristol-sail-1497')
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'[data-story-open="cabot-bristol-atlantic-voyages-1496-1498"]'))>0)
    # The dossier is a transitioning layout. Wait for the actual button to be hit-testable,
    # rather than dispatching a JavaScript click through a covering element.
    selector='[data-story-open="cabot-bristol-atlantic-voyages-1496-1498"]'
    def visible_cabot_button(_):
        button=driver.find_element(By.CSS_SELECTOR,selector)
        js("arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})",button)
        hit=js("const b=arguments[0],r=b.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!h&&(h===b||b.contains(h))",button)
        return button if hit and button.is_enabled() else False
    WebDriverWait(driver,10).until(visible_cabot_button).click()
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'[data-story-event="patent-1496"]'))>0)
    js("document.querySelector('[data-story-event=patent-1496]').click()")
    year_is(1497)
    wait.until(lambda _:js("return window.atlasStoryBridge.activeFocusId()==='patent-1496'"))
    assert js("return !!document.querySelector('.major-story-article')")
    driver.save_screenshot(str(out/'reading-cabot-first-frame.png'))
    print('PASS reading navigation desktop: combined geography, focus restoration, old event focus, exact return, invalid jump, 1496 first frame')
except Exception:
    driver.save_screenshot(str(out/'reading-navigation-failure.png'))
    raise
finally:
    driver.quit()
