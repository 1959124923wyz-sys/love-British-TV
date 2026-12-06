"""Public desktop geography guide: actual entry, pointer/keyboard focus, archives and return."""
import os,json
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException,StaleElementReferenceException
from selenium.webdriver.common.keys import Keys
out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):opts.add_argument(arg)
driver=webdriver.Chrome(options=opts);wait=WebDriverWait(driver,120);js=driver.execute_script
base=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')
topic='E19-T45-PALAWA-WAR-REMOVAL-REMAINS-1803-1878';origin='E19-TAS-1846-WYBALENNA-PETITION'
data=json.loads(Path('data/stories/serial/e19-t45-palawa-war-removal-remains-1803-1878.json').read_text());g='.story-geography-guide'
ids=["E19-RIS-FIRE","E19-TAS-1828-CAPE-GRIM-FEB","E19-TAS-1846-WYBALENNA-PETITION","E19-TAS-1847-PUTALINA-REMOVAL","E19-T45-1842-N-EXECUTION"]
def hit(selector):
    def ready(_):
        try:
            el=driver.find_element(By.CSS_SELECTOR,selector)
            js("arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})",el)
            return el if el.is_enabled() and js("const b=arguments[0],r=b.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!h&&(h===b||b.contains(h))",el) else False
        except (NoSuchElementException,StaleElementReferenceException):return False
    return wait.until(ready)
try:
    driver.get(base+'?year=1846')
    wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])",origin))
    assert 'review19c' not in driver.current_url
    # Actual ordinary event-list entry and dossier's matching story button.
    hit('#eventList [data-eid="'+origin+'"]').click()
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",origin))
    entry=hit('#dossierBody [data-story-open="'+topic+'"]')
    assert entry.get_attribute('data-story-source')==origin
    entry.click()
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,g+' [data-story-index-event]'))==5)
    article=driver.find_element(By.CSS_SELECTOR,'.major-story-article')
    assert not article.find_elements(By.CSS_SELECTOR,'[data-public-preview="true"]')
    assert len(article.find_elements(By.CSS_SELECTOR,'.story-section'))==34
    texts=driver.find_elements(By.CSS_SELECTOR,g+' .story-geography-text')
    assert len(texts)==1 and '黑线' in texts[0].text and not texts[0].find_elements(By.CSS_SELECTOR,'button')
    assert [e.get_attribute('data-story-index-event') for e in driver.find_elements(By.CSS_SELECTOR,g+' [data-story-index-event]')]==ids
    driver.save_screenshot(str(out/'palawa-guide-overview.png'))
    hit('.major-story-article details.story-sources summary').click()
    for s in data['sources'][-4:]:
        link=hit('.major-story-article .source-link[href="'+s['url']+'"]')
        assert link.text.strip() and link.get_attribute('target')=='_blank'
    driver.save_screenshot(str(out/'palawa-guide-sources.png'))
    for i,eid in enumerate(ids):
        sel=g+' [data-story-index-event="'+eid+'"]'
        point=hit(sel);zoom=js("return window.atlasReadViewport().zoom")
        if i==1:point.send_keys(Keys.ENTER)
        else:point.click()
        wait.until(lambda _:js("const e=window.atlasStoryBridge.eventById(arguments[0]);return window.atlasStoryBridge.activeFocusId()===arguments[0]&&window.atlasStoryBridge.currentYear()===e.year",eid))
        wait.until(lambda _:js("const e=window.atlasStoryBridge.eventById(arguments[0]),v=window.atlasReadViewport(),tol=2*360/(256*2**v.zoom);return Math.abs(v.center.lat-e.lat)<=tol&&Math.abs(((v.center.lng-e.lng)%360+540)%360-180)<=tol",eid))
        assert js("return window.atlasReadViewport().zoom")==zoom
        driver.save_screenshot(str(out/('palawa-guide-focus-'+str(i)+'.png')))
        hit(g+' [data-story-open-event="'+eid+'"]').click()
        wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",eid))
        hit('[data-story-back]').click()
        wait.until(lambda _:js("return document.activeElement?.dataset.storyIndexEvent===arguments[0]&&!!document.activeElement.closest('.story-geography-guide')",eid))
        print('PASS guide map/year, archive, return focus',eid,flush=True)
    hit('.major-story-article [data-story-return]').click()
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]&&window.atlasStoryBridge.currentYear()===1846",origin))
    print('PASS Palawa public desktop: 5 point actions, 1 text-only, 4 sources, 5 archive returns, origin 1846',flush=True)
except Exception:
    driver.save_screenshot(str(out/'palawa-guide-failure.png'));raise
finally:driver.quit()
