import os
import json
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

# Commit-matched regression: draft events and articles stay private to the
# existing editorial entry point, while public shared events remain visible.
cohort = [["E20-T081-FIJI-GIRMIT-SUGAR-LABOUR-1900-1920",1903,"E20-T081-MILL03",0,[],"劳力需求由企业提出，强制规则由政府制定"],["E20-T087-GILBERT-ELLICE-RELOCATION-PHOSPHATE-INDEPENDENCE-1916-1979",1963,"E20-T087-WAG64",0,[],"合并行政不等于合并了人民的选择"],["E20-T096-COLONIAL-WAR-FINANCE-AND-STERLING-RESERVES-1939-1968",1967,"E20-T096-DEVAL67",0,["E20-MAL-POOL","E20-KEN-RES59"],"英属印度以卢比支付战时开支"],["E20-T017-HONG-KONG-LAND-RESIDENCE-AND-LABOUR-1900-1997",1904,"E20-T017-PEAK04",0,["E20-EXIT-HKRETURN"],"新界丈量与集体批契"],["E20-T079-AOTEAROA-MAORI-LAND-RIGHTS-1900-1979",1977,"E20-T079-BAST77",0,[],"土地行政议会与毛利代表权"],["E20-T082-FIJI-SUGAR-LAND-TRUST-REPRESENTATION-1920-1970",1970,"E20-EXIT-FIJI",1,["E20-EXIT-FIJI"],"工人解约后，糖厂与蔗农如何联系"],["E20-T097-BRITAIN-COLONIAL-MIGRATION-NATIONALITY-ENTRY-1948-1999",1948,"E20-T097-ARR48",0,[],"一趟航程与更广泛的战后迁移"]]
registry = {t['id']: t for t in json.loads(Path('data/stories/serial/index.json').read_text(encoding='utf-8'))['topics']}
base = os.environ.get('ATLAS_TEST_URL', 'http://127.0.0.1:8765/')
opts = Options()
for arg in ('--headless=new', '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--window-size=1780,1020'):
    opts.add_argument(arg)
driver = webdriver.Chrome(options=opts)
wait = WebDriverWait(driver, 90)
js = driver.execute_script
ready = "return document.getElementById('workspace')?.dataset.atlasReady==='true' && window.HistoryStories?.isLinkedEvent({id:'E20-T030-MANDATE'},'event')"
has_event = "return !!window.atlasStoryBridge?.eventById(arguments[0])"
has_point = "return window.atlasStoryBridge?.activeSpatialHasEvent(arguments[0])===true"
article_text = "return document.querySelector('.major-story-article')?.textContent || ''"
try:
    for topic, year, focus, is_reused, reused, heading in cohort:
        driver.get(base + '?year=' + str(year))
        wait.until(lambda _: js(ready))
        entry = registry[topic]
        public_preview = entry.get('public_preview') is True and entry['status'] == 'editorial_review' and entry['publication_review'] == 'not_submitted'
        eligible = public_preview or (entry['status'] == 'published' and entry['publication_review'] == 'approved')
        assert js(has_event, focus) == (eligible or bool(is_reused)), (topic, 'ordinary event gate')
        if eligible:
            wait.until(lambda _: js(has_point, focus))
        elif not is_reused:
            assert not js(has_point, focus), (topic, 'ordinary map gate')
        driver.execute_async_script("const done=arguments[arguments.length-1];Promise.resolve(window.HistoryStories.openStory(arguments[0],false,arguments[1])).then(()=>done(true),()=>done(false));", topic, focus)
        if eligible:
            wait.until(lambda _: heading in js(article_text))
            if public_preview:
                assert js("return !document.querySelector('[data-public-preview=true]')?.getClientRects().length"), (topic, 'public editorial status must stay private')
                assert '公开初稿' not in js(article_text) and '史料独立复核尚未完成' not in js(article_text), topic
        else:
            assert heading not in js(article_text), (topic, 'ordinary article gate')
        driver.get(base + '?review20c=1&year=' + str(year))
        wait.until(lambda _: js("return window.atlasStoryBridge?.activeHasEvent(arguments[0]) && window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')", focus))
        wait.until(lambda _: js(has_point, focus))
        js("window.HistoryStories.openStory(arguments[0],false,arguments[1])", topic, focus)
        wait.until(lambda _: heading in js(article_text))
        print('PASS desktop preview and ordinary gate', topic, flush=True)
except Exception:
    print('Desktop state', topic, driver.current_url, js("return [window.atlasStoryBridge?.currentYear(), !!window.atlasStoryBridge?.eventById(arguments[0]), window.HistoryStories?.isLinkedEvent({id:arguments[0]}, 'event')]", focus), flush=True)
    Path('browser-smoke-results').mkdir(exist_ok=True)
    driver.save_screenshot('browser-smoke-results/cohort-review-failure.png')
    raise
finally:
    driver.quit()
