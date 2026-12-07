import os
import json
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

# Commit-matched regression: draft events and articles stay private to the
# existing editorial entry point, while public shared events remain visible.
cohort = [["E20-T018-HONG-KONG-PUBLIC-ORDER-AND-ADMINISTRATIVE-DETENTION-1956-1968",1967,"E20-T018-PASS67",0,[],"英国的官方陈述与当地案卷"],["E20-T025-BRUNEI-POLITICAL-CRISIS-AND-MALAYSIA-INDONESIA-DIPLOMACY-1959-1966",1965,"E20-T025-B65",0,["E20-EXIT-MALAYSIA"],"保护关系并未取消苏丹机关"],["E20-T026-INDONESIA-POLITICAL-PERSECUTION-BRITISH-RESPONSIBILITY-1965-1998",1966,"E20-T026-BAN66",0,[],"辨英国外交宣传机关，不能以国名代替责任"],["E20-T038-ADEN-COLONIAL-LABOUR-PRESS-EMERGENCY-1939-1967",1939,"E20-T038-PRESS39",0,["E20-EXIT-ADEN"],"港口、炼油和跨地区就业"],["E20-T038-ADEN-COLONIAL-LABOUR-PRESS-EMERGENCY-1939-1967",1956,"E20-T038-STRIKE56",0,["E20-EXIT-ADEN"],"港口、炼油和跨地区就业"],["E20-T038-ADEN-COLONIAL-LABOUR-PRESS-EMERGENCY-1939-1967",1960,"E20-T038-LABOUR60",0,["E20-EXIT-ADEN"],"港口、炼油和跨地区就业"],["E20-T038-ADEN-COLONIAL-LABOUR-PRESS-EMERGENCY-1939-1967",1963,"E20-T038-FED63",0,["E20-EXIT-ADEN"],"港口、炼油和跨地区就业"],["E20-T043-SUDAN-CONDOMINIUM-TAXATION-AND-SOUTHERN-REPRESENTATION-1900-1956",1947,"E20-T043-JUBA",0,[],"联统的法律外观和实际权力"],["E20-T060-SOUTH-AFRICA-MINING-INDENTURE-NATAL-TAX-1900-1910",1904,"E20-T060-JAC04",0,["E20-AMR-UNION"],"战后矿业复工与招募"],["E20-T060-SOUTH-AFRICA-MINING-INDENTURE-NATAL-TAX-1900-1910",1906,"E20-T060-PETLAB06",0,["E20-AMR-UNION"],"战后矿业复工与招募"],["E20-T101-KOREA-WAR-BRITISH-PARTICIPATION-CIVILIAN-RELIEF-1950-1953",1951,"E20-T101-RET",0,[],"安理会三份文件不能当作单一授权"],["E20-T104-BIAFRA-NIGERIA-BRITISH-DIPLOMACY-AND-RELIEF-1967-1970",1970,"E20-T104-END",0,[],"比夫拉声明与当地政治诉求"]]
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
