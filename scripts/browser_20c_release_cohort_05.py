import os
import json
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

# Commit-matched regression: draft events and articles stay private to the
# existing editorial entry point, while public shared events remain visible.
cohort = [["E20-T034-MIDDLE-EAST-WARTIME-PROMISES-AND-MANDATES-1915-1948",1920,"E20-T034-SAN20",0,["E20-T032-BAL","E20-T032-MAND","E20-T032-EFFECT","E20-T030-ADMIT","E20-T033-ACT"],"战时的几条谈判线为何不能合并"],["E20-T037-GULF-PROTECTORATES-OIL-INDEPENDENCE-1900-1971",1916,"E20-T037-Q16",0,["E20-EXIT-KUWAIT","E20-EXIT-BAHRAIN","E20-EXIT-QATAR","E20-EXIT-UAE"],"1900年：保护关系不是统一行政区"],["E20-T037-GULF-PROTECTORATES-OIL-INDEPENDENCE-1900-1971",1935,"E20-T037-Q35",0,["E20-EXIT-KUWAIT","E20-EXIT-BAHRAIN","E20-EXIT-QATAR","E20-EXIT-UAE"],"1900年：保护关系不是统一行政区"],["E20-T046-UGANDA-BUGANDA-LAND-COTTON-POLITICAL-RIGHTS-1900-1962",1949,"E20-T046-STR49",0,["E20-EXIT-UGANDA"],"1900年协议针对布干达王国"],["E20-T075-FALKLANDS-MALVINAS-DISPUTE-AND-CIVIL-LIFE-1965-1994",1982,"E20-T075-CIV",0,[],"联合国识别的是一个争议"],["E20-T076-SOUTH-ATLANTIC-ISLANDS-GOVERNANCE-MOBILITY-1900-1999",1922,"E20-T076-ASC22",0,[],"三座岛屿，三种不同的流动"],["E20-T076-SOUTH-ATLANTIC-ISLANDS-GOVERNANCE-MOBILITY-1900-1999",1961,"E20-T076-EVAC61",0,[],"三座岛屿，三种不同的流动"],["E20-T076-SOUTH-ATLANTIC-ISLANDS-GOVERNANCE-MOBILITY-1900-1999",1963,"E20-T076-RET63",0,[],"三座岛屿，三种不同的流动"],["E20-T076-SOUTH-ATLANTIC-ISLANDS-GOVERNANCE-MOBILITY-1900-1999",1964,"E20-T076-ADMIN64",0,[],"三座岛屿，三种不同的流动"],["E20-T106-EAST-TIMOR-SELF-DETERMINATION-AND-BRITISH-POLICY-1975-1999",1999,"E20-T106-VOT",0,[],"占领、自决主张及英国的投票"],["E20-T107-GULF-WAR-IRAQ-SANCTIONS-CIVILIAN-NEEDS-1990-1999",1996,"E20-T107-MOU",0,[],"科威特主权进入安理会决定"]]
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
