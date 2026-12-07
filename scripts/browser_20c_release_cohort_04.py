import os
import json
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

# Commit-matched regression: draft events and articles stay private to the
# existing editorial entry point, while public shared events remain visible.
cohort = [["E20-T022-SARAWAK-NORTH-BORNEO-CHARTERED-RULE-AND-CESSION-1900-1963",1946,"E20-T022-SIB46",0,["E20-MAL-LAB","E20-EXIT-MALAYSIA"],"岛屿相邻，统治机构不同"],["E20-T035-IRAN-OIL-CONCESSIONS-AND-REVENUES-1901-1954",1912,"E20-T035-ABA12",0,[],"特许规定的是经营权，而非领土让与"],["E20-T048-ZANZIBAR-CLOVE-DOCKS-PROTECTORATE-1900-1964",1948,"E20-T048-STR48",0,[],"保护关系：苏丹仍在，英国驻地官主持立法"],["E20-T062-SOUTHERN-RHODESIA-LAND-1900-1980",1956,"E20-T062-SANY56",0,["E20-EXIT-FEDERATION","E20-EXIT-ZIMBABWE"],"公司治下的庄园与佃农"],["E20-T063-SOUTHERN-AFRICA-HIGH-COMMISSION-LAND-LABOUR-1900-1968",1964,"E20-T063-NGW64",0,["E20-EXIT-BOTSWANA","E20-EXIT-LESOTHO","E20-EXIT-SWAZILAND"],"斯威士兰：从公司特许到土地分割"],["E20-T072-BAHAMAS-BERMUDA-LABOUR-AND-CIVIC-RIGHTS-1942-1999",1942,"E20-T072-PETITION",0,["E20-EXIT-BAHAMAS"],"同属英帝国，制度并不同步"],["E20-T072-BAHAMAS-BERMUDA-LABOUR-AND-CIVIC-RIGHTS-1942-1999",1944,"E20-T072-FRAN",0,["E20-EXIT-BAHAMAS"],"同属英帝国，制度并不同步"],["E20-T073-CANADA-TREATY-LAND-RESIDENTIAL-SCHOOLS-1900-1996",1930,"E20-T073-SHUB30",0,[],"第八号条约：补签怎样改变覆盖对象"],["E20-T073-CANADA-TREATY-LAND-RESIDENTIAL-SCHOOLS-1900-1996",1970,"E20-T073-BLUE70",0,[],"第八号条约：补签怎样改变覆盖对象"],["E20-T098-COLLECTIONS-PROVENANCE-AND-RESTITUTION-1900-1999",1950,"E20-T098-LAGOS",0,[],"按单件藏品追索，而不是计算掠夺总数"]]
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
