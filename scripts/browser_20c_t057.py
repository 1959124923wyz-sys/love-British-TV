import json
import os
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

topic = 'E20-T057-COPPERBELT-MINERAL-RIGHTS-1922-1964'
first = 'E20-T057-STR40'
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
            })('E20-T057-COPPERBELT-MINERAL-RIGHTS-1922-1964');
            '''
        })['identifier']
        driver.get(base+'?year=1940')
        wait.until(lambda _:js(ready))
        assert not js("return !!window.atlasStoryBridge.eventById(arguments[0])", first)
        assert not js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])", first)
        driver.execute_async_script("const done=arguments[arguments.length-1];Promise.resolve(window.HistoryStories.openStory(arguments[0],false,arguments[1])).then(()=>done(true),()=>done(false))", topic, first)
        assert not driver.find_elements(By.CSS_SELECTOR, '.major-story-article')
        driver.get(base+'?year=1964')
        wait.until(lambda _: js(ready) and js("return !!window.atlasStoryBridge.eventById('E20-EXIT-ZAMBIA')"))
        driver.execute_cdp_cmd('Page.removeScriptToEvaluateOnNewDocument', {'identifier': interception})
    driver.get(base+'?year=1940')
    wait.until(lambda _: js(ready))
    assert js("return !!window.atlasStoryBridge.eventById(arguments[0])", first) == published
    assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])", first) == published
    if not published:
        driver.execute_async_script("const done=arguments[arguments.length-1];Promise.resolve(window.HistoryStories.openStory(arguments[0],false,arguments[1])).then(()=>done(true),()=>done(false))", topic, first)
        assert not driver.find_elements(By.CSS_SELECTOR, '.major-story-article')
        driver.get(base+'?review20c=1&year=1940')
    wait.until(lambda _: js("return window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])", first))
    assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])", first)
    js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))", first)
    wait.until(lambda _: driver.find_elements(By.CSS_SELECTOR, '[data-story-open="'+topic+'"]'))
    js('window.HistoryStories.openStory(arguments[0],false,arguments[1])', topic, first)
    for eid,year in [('E20-T057-WOM27',1927),('E20-T057-STR40',1940),('E20-T057-AG50',1950),('E20-T057-JOBS55',1955),('E20-T057-RIGHT64',1964)]:
        el=wait.until(lambda _:driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+eid+'"]'))
        js("arguments[0].scrollIntoView({block:'center'});arguments[0].click()",el)
        wait.until(lambda _:js("return window.atlasStoryBridge.currentYear()===arguments[0]",year))
        if eid == first:
            wait.until(lambda _:js("const c=window.atlasReadViewport().center;return Math.abs(c.lat+12.54982)<2&&Math.abs(((c.lng-28.24071)%360+540)%360-180)<2"))
    el=driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+first+'"]')
    js("arguments[0].scrollIntoView({block:'center'});arguments[0].dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true}))",el)
    wait.until(lambda _:driver.find_elements(By.CSS_SELECTOR,'[data-story-back]'))
    js("document.querySelector('[data-story-back]').click()")
    wait.until(lambda _:driver.find_elements(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+first+'"]'))
    out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
    driver.save_screenshot(str(out/'T057-reader.png'))
    print('PASS T057 desktop: correct public/review entry, five cross-decade links, spatial focus and return')
finally:
    driver.quit()
