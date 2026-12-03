import json
import os
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

topic = 'E20-T055-TOGOLAND-CAMEROONS-MANDATES-1914-1961'
first = 'E20-T055-TIKO61'
idx = json.loads(Path('data/stories/serial/index.json').read_text())
entry = next(t for t in idx['topics'] if t['id'] == topic)
published = entry['status'] == 'published' and entry['publication_review'] == 'approved'
base = os.environ.get('ATLAS_TEST_URL', 'http://127.0.0.1:8765/')
opts = Options()
for arg in ('--headless=new', '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--window-size=1780,1020'):
    opts.add_argument(arg)
driver = webdriver.Chrome(options=opts)
wait = WebDriverWait(driver, 100)
js = driver.execute_script
ready = "return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:'E20-T030-MANDATE'},'event')"
try:
    if published:
        interception = driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
            'source': '''
            ((topic) => {
                const original = window.fetch.bind(window);
                window.fetch = async (input, init) => {
                    const response = await original(input, init);
                    const url = new URL(input instanceof Request ? input.url : input, location.href);
                    if (!response.ok || url.origin !== location.origin || !url.pathname.endsWith('/data/stories/serial/index.json')) return response;
                    const registry = await response.json();
                    const entry = registry.topics.find(item => item.id === topic);
                    entry.status = 'editorial_review';
                    entry.publication_review = 'not_submitted';
                    return new Response(JSON.stringify(registry), {headers:{'Content-Type':'application/json'}});
                };
            })('E20-T055-TOGOLAND-CAMEROONS-MANDATES-1914-1961');
            '''
        })['identifier']
        driver.get(base+'?year=1961')
        wait.until(lambda _:js(ready))
        assert not js("return !!window.atlasStoryBridge.eventById(arguments[0])", first)
        assert not js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])", first)
        driver.execute_async_script("const done=arguments[arguments.length-1];Promise.resolve(window.HistoryStories.openStory(arguments[0],false,arguments[1])).then(()=>done(true),()=>done(false))", topic, first)
        assert not driver.find_elements(By.CSS_SELECTOR, '.major-story-article')
        driver.get(base+'?year=1957')
        wait.until(lambda _: js(ready) and js("return !!window.atlasStoryBridge.eventById('E20-KEN-GHANA')"))
        driver.execute_cdp_cmd('Page.removeScriptToEvaluateOnNewDocument', {'identifier': interception})
    driver.get(base+'?year=1961')
    wait.until(lambda _: js(ready))
    assert js("return !!window.atlasStoryBridge.eventById(arguments[0])", first) == published
    assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])", first) == published
    if not published:
        driver.execute_async_script("const done=arguments[arguments.length-1];Promise.resolve(window.HistoryStories.openStory(arguments[0],false,arguments[1])).then(()=>done(true),()=>done(false))", topic, first)
        assert not driver.find_elements(By.CSS_SELECTOR, '.major-story-article')
        driver.get(base+'?year=1957')
        wait.until(lambda _: js(ready) and js("return !!window.atlasStoryBridge.eventById('E20-KEN-GHANA')"))
        driver.get(base+'?review20c=1&year=1961')
    wait.until(lambda _: js("return window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])", first))
    assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])", first)
    js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))", first)
    wait.until(lambda _: driver.find_elements(By.CSS_SELECTOR, '[data-story-open="'+topic+'"]'))
    dossier=driver.find_element(By.ID, 'dossierBody').get_attribute('textContent')
    assert '蒂科' in dossier and '不是蒂科现场' not in dossier
    js('window.HistoryStories.openStory(arguments[0],false,arguments[1])', topic, first)
    article = wait.until(lambda _: driver.find_element(By.CSS_SELECTOR, '.major-story-article'))
    assert '两场公投、两个终点' in article.get_attribute('textContent')
    assert article.find_elements(By.CSS_SELECTOR, '.story-body [data-story-event="E20-T055-PET56"]')
    for eid,year in [('E20-T055-WAR14',1914),('E20-T055-M22',1922),('E20-T055-OPP46',1946),('E20-T055-PET56',1956),('E20-KEN-GHANA',1957),('E20-T055-FED60',1960),('E20-T055-SOUTH61',1961),('E20-T055-TIKO61',1961)]:
        el=wait.until(lambda _:driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+eid+'"]'))
        js("arguments[0].scrollIntoView({block:'center'});arguments[0].click()",el)
        wait.until(lambda _:js("return window.atlasStoryBridge.currentYear()===arguments[0]",year))
        if eid == 'E20-T055-TIKO61':
            wait.until(lambda _:js("const c=window.atlasReadViewport().center;return Math.abs(c.lat-4.075)<0.45&&Math.abs(((c.lng-9.36005)%360+540)%360-180)<0.45"))
            assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])",eid)
    el=driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+first+'"]')
    js("arguments[0].scrollIntoView({block:'center'});arguments[0].dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true}))",el)
    wait.until(lambda _:driver.find_elements(By.CSS_SELECTOR,'[data-story-back]'))
    js("document.querySelector('[data-story-back]').click()")
    wait.until(lambda _:driver.find_elements(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+first+'"]'))
    out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
    driver.save_screenshot(str(out/'T055-reader.png'))
    print('PASS T055 desktop: correct public/review entry, five tested decades, article links, clean dossiers, spatial focus and return')
finally:
    driver.quit()
