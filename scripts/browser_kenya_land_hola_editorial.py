"""Actual public desktop entry and reciprocal reading links; no preview flags."""
import json
import os
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
base=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/').rstrip('/')+'/'
land='E20-T044-KENYA-LAND-1900-1963'
hola='E20-KEN-HOLA'
shared='E20-KEN-COFFAREA'
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):opts.add_argument(arg)
driver=webdriver.Chrome(options=opts)
wait=WebDriverWait(driver,120)
js=driver.execute_script
out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
def public():
    assert not any(k.startswith('review') for k in parse_qs(urlsplit(driver.current_url).query)),driver.current_url
def hit(selector):
    def ready(_):
        try:
            el=driver.find_element(By.CSS_SELECTOR,selector)
            js("arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})",el)
            return el if el.is_enabled() and js("const b=arguments[0],r=b.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!h&&(h===b||b.contains(h))",el) else False
        except (NoSuchElementException,StaleElementReferenceException):return False
    return wait.until(ready)
def event(year,eid,topics):
    driver.get(base+'?year='+str(year))
    public()
    wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.currentYear()===arguments[0]&&window.atlasStoryBridge?.activeHasEvent(arguments[1])&&window.HistoryStories?.isLinkedEvent({id:arguments[1]},'event')",year,eid))
    hit('#eventList [data-eid="'+eid+'"]').click()
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",eid))
    for topic in topics:
        button=hit('#dossierBody [data-story-open="'+topic+'"]')
        assert button.get_attribute('data-story-source')==eid
def open_article(topic, origin):
    hit('#dossierBody [data-story-open="'+topic+'"]').click()
    article(topic)
def article(topic):
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'.major-story-article[data-story-id="'+topic+'"] .story-section'))==(10 if topic==land else 13))
    public()
    body=driver.find_element(By.CSS_SELECTOR,'.major-story-article')
    ids=[e.get_attribute('data-story-event') for e in body.find_elements(By.CSS_SELECTOR,'.story-section [data-story-event]')]
    assert len(ids)==(21 if topic==land else 68),(topic,len(ids))
    related=hola if topic==land else land
    assert body.find_elements(By.CSS_SELECTOR,'[data-story-open="'+related+'"]')
    assert not body.find_elements(By.CSS_SELECTOR,'[data-public-preview]')
    driver.save_screenshot(str(out/('kenya-editorial-'+topic+'.png')))
def back(eid,year):
    hit('.major-story-article [data-story-return]').click()
    wait.until(lambda _:js("return window.atlasStoryBridge.currentYear()===arguments[0]&&window.atlasStoryBridge.selectedEventId()===arguments[1]",year,eid))
    public()
try:
    # One actual shared event must still offer both published articles.
    event(1951,shared,[land,hola])
    open_article(land,shared)
    assert '10,609' in driver.find_element(By.CSS_SELECTOR,'.major-story-article').text
    # Reciprocal links must navigate and preserve the same source event.
    hit('.major-story-article [data-story-open="'+hola+'"]').click()
    article(hola)
    body=driver.find_element(By.CSS_SELECTOR,'.major-story-article')
    assert '10,609' not in body.text and '3,097' in body.text
    hit('.major-story-article [data-story-open="'+land+'"]').click()
    article(land)
    back(shared,1951)
    # Each independent article also retains a distinct real entry.
    event(1952,'E20-T044-LAND52',[land])
    open_article(land,'E20-T044-LAND52')
    back('E20-T044-LAND52',1952)
    event(1959,'E20-KEN-HO-INQ',[hola])
    open_article(hola,'E20-KEN-HO-INQ')
    back('E20-KEN-HO-INQ',1959)
    print('PASS ordinary desktop: two shared-entry choices, both related directions and two independent origins; original map-event return',flush=True)
except Exception:
    driver.save_screenshot(str(out/'kenya-editorial-failure.png'))
    raise
finally:driver.quit()
