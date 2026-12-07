import os
import json
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

# Commit-matched regression: draft events and articles stay private to the
# existing editorial entry point, while public shared events remain visible.
cohort = [["E20-T036-IRAN-OIL-SOVEREIGNTY-AND-FOREIGN-INTERVENTION-1951-1954",1951,"E20-T036-LETTER51",0,[],"先看伊朗议会与首相的立场"],["E20-T041-MALTA-COLONIAL-SELF-GOVERNMENT-AND-LABOUR-1903-1964",1921,"E20-T041-CONST21",0,["E20-EXIT-MALTA"],"英国撤回政治代表权"],["E20-T078-AUSTRALIA-FRONTIER-WAGES-LAND-RIGHTS-1900-1979",1963,"E20-T078-YIR63",0,[],"以家庭记忆理解边疆警务的后果"],["E20-T078-AUSTRALIA-FRONTIER-WAGES-LAND-RIGHTS-1900-1979",1972,"E20-T078-KAL72",0,[],"以家庭记忆理解边疆警务的后果"],["E20-T080-WESTERN-SAMOA-MAU-INDEPENDENCE-1914-1962",1914,"E20-T080-OCC14",0,[],"占领由谁提出，由谁实施"],["E20-T080-WESTERN-SAMOA-MAU-INDEPENDENCE-1914-1962",1920,"E20-T080-CIV20",0,[],"占领由谁提出，由谁实施"],["E20-T080-WESTERN-SAMOA-MAU-INDEPENDENCE-1914-1962",1921,"E20-T080-ACT21",0,[],"占领由谁提出，由谁实施"],["E20-T080-WESTERN-SAMOA-MAU-INDEPENDENCE-1914-1962",1926,"E20-T080-MEET26",0,[],"占领由谁提出，由谁实施"],["E20-T080-WESTERN-SAMOA-MAU-INDEPENDENCE-1914-1962",1928,"E20-T080-REP28",0,[],"占领由谁提出，由谁实施"],["E20-T080-WESTERN-SAMOA-MAU-INDEPENDENCE-1914-1962",1936,"E20-T080-RECOG36",0,[],"占领由谁提出，由谁实施"],["E20-T093-IMPERIAL-WAR-LABOUR-RECRUITMENT-AND-DISCRIMINATION-1914-1945",1943,"E20-T093-I43",0,[],"搬运劳工拥有何种拒绝权"],["E20-T105-BRITISH-EXPORT-CONTROLS-IRAQ-SCOTT-INQUIRY-1970-1999",1992,"E20-T105-REM",0,[],"公开准则和内部行政是两个层级"],["E20-T108-KOSOVO-BRITISH-ROLE-CIVILIAN-RIGHTS-1999",1999,"E20-T108-R",0,[],"把1998年的核查授权放回原文件"],["E20-T109-WWII-EUROPE-AIR-POLICY-CIVILIAN-HARM-1939-1945",1944,"E20-T109-HOUSE",0,[],"战前的规则提案与1939年外交呼吁"],["E20-T109-WWII-EUROPE-AIR-POLICY-CIVILIAN-HARM-1939-1945",1945,"E20-T109-REC",0,[],"战前的规则提案与1939年外交呼吁"]]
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
