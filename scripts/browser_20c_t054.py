import json
import os
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

topic = 'E20-T054-GAMBIA-GROUNDNUT-TAX-LABOUR-1900-1965'
first = 'E20-T054-STR29'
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
            })('E20-T054-GAMBIA-GROUNDNUT-TAX-LABOUR-1900-1965');
            '''
        })['identifier']
        driver.get(base+'?year=1929')
        wait.until(lambda _:js(ready))
        assert not js("return !!window.atlasStoryBridge.eventById(arguments[0])", first)
        assert not js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])", first)
        driver.execute_async_script("const done=arguments[arguments.length-1];Promise.resolve(window.HistoryStories.openStory(arguments[0],false,arguments[1])).then(()=>done(true),()=>done(false))", topic, first)
        assert not driver.find_elements(By.CSS_SELECTOR, '.major-story-article')
        driver.get(base+'?year=1965')
        wait.until(lambda _: js(ready) and js("return !!window.atlasStoryBridge.eventById('E20-EXIT-GAMBIA')"))
        driver.execute_cdp_cmd('Page.removeScriptToEvaluateOnNewDocument', {'identifier': interception})
    mode = '' if published else 'review20c=1&'
    for eid,year,fact,note in [
        ('E20-T054-TRADE00',1900,'农产品贸易','各设施具体建造日期待原卷核查'),
        ('E20-T054-TAX14',1914,'外来农民人头税','具体各法令年份待核')
    ]:
        driver.get(base+f'?{mode}year={year}')
        wait.until(lambda _: js(ready) and js("return !!window.atlasStoryBridge.eventById(arguments[0])", eid))
        js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",eid)
        wait.until(lambda _: js("return document.getElementById('dossierBody').textContent.includes(arguments[0])",fact))
        assert not js("return document.getElementById('dossierBody').textContent.includes(arguments[0])",note)
    driver.get(base+'?year=1929')
    wait.until(lambda _: js(ready))
    assert js("return !!window.atlasStoryBridge.eventById(arguments[0])", first) == published
    assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])", first) == published
    if not published:
        driver.execute_async_script("const done=arguments[arguments.length-1];Promise.resolve(window.HistoryStories.openStory(arguments[0],false,arguments[1])).then(()=>done(true),()=>done(false))", topic, first)
        assert not driver.find_elements(By.CSS_SELECTOR, '.major-story-article')
        driver.get(base+'?year=1965')
        wait.until(lambda _: js(ready) and js("return !!window.atlasStoryBridge.eventById('E20-EXIT-GAMBIA')"))
        driver.get(base+'?review20c=1&year=1929')
    wait.until(lambda _: js("return window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])", first))
    assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])", first)
    js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))", first)
    wait.until(lambda _: driver.find_elements(By.CSS_SELECTOR, '[data-story-open="'+topic+'"]'))
    js('window.HistoryStories.openStory(arguments[0],false,arguments[1])', topic, first)
    article = wait.until(lambda _: driver.find_element(By.CSS_SELECTOR, '.major-story-article'))
    assert '农户也争取决定交易办法' in article.get_attribute('textContent')
    assert article.find_elements(By.CSS_SELECTOR, '.story-body [data-story-event="E20-T054-COOP31"]')
    for eid,year in [('E20-T054-STR29',1929),('E20-T054-TAX14',1914),('E20-T054-TRADE00',1900),('E20-T054-COOP31',1931),('E20-T054-UNION35',1935),('E20-T054-DEV49',1949),('E20-T054-MIG58',1958),('E20-T054-PRICE61',1961),('E20-EXIT-GAMBIA',1965)]:
        el=wait.until(lambda _:driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+eid+'"]'))
        js("arguments[0].scrollIntoView({block:'center'});arguments[0].click()",el)
        wait.until(lambda _:js("return window.atlasStoryBridge.currentYear()===arguments[0]",year))
        if eid in ('E20-T054-STR29','E20-T054-UNION35','E20-T054-DEV49'):
            wait.until(lambda _:js("const c=window.atlasReadViewport().center;return Math.abs(c.lat-13.45274)<0.45&&Math.abs(((c.lng+16.57803)%360+540)%360-180)<0.45"))
            assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])",eid)
    el=driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+first+'"]')
    js("arguments[0].scrollIntoView({block:'center'});arguments[0].dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true}))",el)
    wait.until(lambda _:driver.find_elements(By.CSS_SELECTOR,'[data-story-back]'))
    js("document.querySelector('[data-story-back]').click()")
    wait.until(lambda _:driver.find_elements(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+first+'"]'))
    out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
    driver.save_screenshot(str(out/'T054-reader.png'))
    print('PASS T054 desktop: correct public/review entry, seven tested decades, article links, clean dossiers, spatial focus and return')
finally:
    driver.quit()
