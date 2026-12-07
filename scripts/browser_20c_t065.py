import json
import os
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

topic = 'E20-T065-SEYCHELLES-PLANTATIONS-LABOUR-EXILE-1900-1976'
first = 'E20-T065-CIN08'
idx = json.loads(Path('data/stories/serial/index.json').read_text())
entry = next(t for t in idx['topics'] if t['id'] == topic)
published = (entry['status'] == 'published' and entry['publication_review'] == 'approved') or (entry.get('public_preview') is True and entry['status'] == 'editorial_review' and entry['publication_review'] == 'not_submitted')
base = os.environ.get('ATLAS_TEST_URL', 'http://127.0.0.1:8765/')
opts = Options()
for arg in ('--headless=new', '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--window-size=1780,1020'):
    opts.add_argument(arg)
driver = webdriver.Chrome(options=opts)
wait = WebDriverWait(driver, 100)
js = driver.execute_script
ready = "return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:'E20-T030-MANDATE'},'event')"
try:
    driver.get(base+'?year=1908')
    wait.until(lambda _: js(ready))
    assert js("return !!window.atlasStoryBridge.eventById(arguments[0])", first) == published
    assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])", first) == published
    if not published:
        driver.execute_async_script("const done=arguments[arguments.length-1];Promise.resolve(window.HistoryStories.openStory(arguments[0],false,arguments[1])).then(()=>done(true),()=>done(false))", topic, first)
        assert not driver.find_elements(By.CSS_SELECTOR, '.major-story-article')
        driver.get(base+'?year=1976')
        wait.until(lambda _: js(ready) and js("return !!window.atlasStoryBridge.eventById('E20-EXIT-SEYCHELLES')"))
        driver.get(base+'?review20c=1&year=1908')
    wait.until(lambda _: js("return window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])", first))
    assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])", first)
    js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))", first)
    wait.until(lambda _: driver.find_elements(By.CSS_SELECTOR, '[data-story-open="'+topic+'"]'))
    dossier=driver.find_element(By.ID, 'dossierBody').get_attribute('textContent')
    assert '马埃岛' in dossier and '缺逐地契约' not in dossier
    button=wait.until(lambda _:driver.find_element(By.CSS_SELECTOR,'[data-story-open="'+topic+'"]'))
    js("arguments[0].scrollIntoView({block:'center'})",button)
    button.click()
    article = wait.until(lambda _: driver.find_element(By.CSS_SELECTOR, '.major-story-article'))
    assert '男女、工作时数与住房改变法定工资' in article.get_attribute('textContent')
    assert article.get_attribute('data-story-id')==topic
    assert not article.find_elements(By.CSS_SELECTOR,'[data-public-preview="true"]')
    assert '史料独立复核尚未完成' not in article.text and '公开初稿' not in article.text
    if entry.get('public_preview') is True:
        assert (entry['status'],entry['publication_review'])==('editorial_review','not_submitted')
        assert 'review20c=1' not in driver.current_url
        assert not article.find_elements(By.CSS_SELECTOR,'[data-story-share]')
        assert 'story=' not in driver.current_url
    elif entry['status']=='published' and entry['publication_review']=='approved':
        assert article.find_element(By.CSS_SELECTOR,'[data-story-share]').is_displayed()
    else:
        assert 'review20c=1' in driver.current_url
        assert not article.find_elements(By.CSS_SELECTOR,'[data-story-share]')
    print('PASS T065 registry permission, real entry and share restriction; legacy badge absent',flush=True)
    assert article.find_elements(By.CSS_SELECTOR, '.story-body [data-story-event="E20-T065-WAGETABLE56"]')
    for eid,year in [('E20-T051-YAA01',1901),('E20-T027-EXILE2',1922),('E20-T032-EXILE',1937),('E20-T065-WAGE47',1947),('E20-T065-WAGETABLE56',1956),('E20-T040-REL57',1957),('E20-T065-PARTY64',1964),('E20-EXIT-SEYCHELLES',1976),('E20-T065-CIN08',1908)]:
        el=wait.until(lambda _:driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+eid+'"]'))
        js("arguments[0].scrollIntoView({block:'center'});arguments[0].click()",el)
        wait.until(lambda _:js("return window.atlasStoryBridge.currentYear()===arguments[0]",year))
        if eid == 'E20-T065-CIN08':
            wait.until(lambda _:js("const c=window.atlasReadViewport().center;return Math.abs(c.lat+4.67643)<0.45&&Math.abs(((c.lng-55.47426)%360+540)%360-180)<0.45"))
            assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])",eid)
    el=driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+first+'"]')
    js("arguments[0].scrollIntoView({block:'center'});arguments[0].dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true}))",el)
    wait.until(lambda _:driver.find_elements(By.CSS_SELECTOR,'[data-story-back]'))
    js("document.querySelector('[data-story-back]').click()")
    wait.until(lambda _:driver.find_elements(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+first+'"]'))
    out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
    driver.save_screenshot(str(out/'T065-reader.png'))
    print('PASS T065 desktop: correct public/review entry, seven tested decades, article links, clean dossiers, spatial focus and return')
finally:
    driver.quit()
