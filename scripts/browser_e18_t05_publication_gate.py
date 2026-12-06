#!/usr/bin/env python3
"""T05 ordinary-reader gate. Never inject approval or enable a preview query."""
import argparse
import json
from pathlib import Path
from urllib.parse import urljoin, urlsplit, parse_qs
from urllib.request import urlopen

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException

P = argparse.ArgumentParser()
P.add_argument('--base-url', default='http://127.0.0.1:8767/')
P.add_argument('--mode', required=True, choices=['blocked', 'published'])
P.add_argument('--environment', choices=['candidate','rollback','production'], default='candidate')
args = P.parse_args()
if args.environment=='production':
    assert urlsplit(args.base_url).hostname=='1959124923wyz-sys.github.io' and args.mode=='published'
else:
    assert urlsplit(args.base_url).hostname in ('127.0.0.1','localhost'), 'candidate/rollback must use isolated local server'
assert not urlsplit(args.base_url).query, 'use ordinary site root without query parameters'
base = args.base_url.rstrip('/') + '/'
topic = 'E18-T05-GARIFUNA-STVINCENT-WAR-DEPORTATION-1763-1797'
roatan = 'E18C-GAR-1797-APR-ROATAN-ARRIVE'
trujillo = 'E18C-GAR-1797-TRUJILLO-REBUILD'
baliceaux = 'E18C-GAR-1796-BALICEAUX-MASS-DETENTION'
guide = '.story-geography-guide'
def load(path):
    with urlopen(urljoin(base, path), timeout=40) as response:
        return json.load(response)
index = load('data/stories/serial/index.json')
entries = [x for x in index['topics'] if x['id'] == topic]
article = load('data/stories/serial/e18-t05-garifuna-forced-exile-1763-1797.json')
if args.mode == 'published':
    assert len(entries) == 1 and entries[0]['status'] == 'published' and entries[0]['publication_review'] == 'approved', 'BLOCKED: no actual editor-approved public index entry'
    assert article['schema'] == 'atlas-major-story-v1', 'BLOCKED: public article contract'
    assert set(entries[0]['event_ids']) == set(article['related_event_ids']) and {roatan, trujillo} <= set(entries[0]['event_ids'])
    assert article['publication_status'] == 'published' and article['publication_review'] == 'approved'
    assert article['publication_approval']=='approved'
    assert len(article['sections'])==26 and len(article['sources'])==28 and len(article['related_event_ids'])==23
else:
    assert not entries and article['publication_status'] == 'research_only' and article['publication_review'] == 'not_submitted'
out = Path('browser-smoke-results')
out.mkdir(exist_ok=True)
opts = Options()
for arg in ('--headless=new', '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--window-size=1780,1020'):
    opts.add_argument(arg)
driver = webdriver.Chrome(options=opts)
wait = WebDriverWait(driver, 150)
js = driver.execute_script
def hit(selector):
    def ready(_):
        try:
            el = driver.find_element(By.CSS_SELECTOR, selector)
            js("arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})", el)
            return el if el.is_enabled() and js("const b=arguments[0],r=b.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!h&&(h===b||b.contains(h))", el) else False
        except (NoSuchElementException, StaleElementReferenceException):
            return False
    return wait.until(ready)
def ordinary():
    assert not any(k.startswith('review') for k in parse_qs(urlsplit(driver.current_url).query)), driver.current_url
try:
    for origin in (roatan, trujillo):
        driver.get(base + '?year=1797')
        ordinary()
        wait.until(lambda _: js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:'1650S-E121'},'event')"))
        assert js("return window.atlasStoryBridge.currentYear()===1797&&window.atlasStoryBridge.activeHasEvent(arguments[0])", origin), origin
        hit('#eventList [data-eid="' + origin + '"]').click()
        wait.until(lambda _: js("return window.atlasStoryBridge.selectedEventId()===arguments[0]", origin))
        selector = '#dossierBody [data-story-open="' + topic + '"]'
        if args.mode == 'blocked':
            assert not js("return window.HistoryStories.isLinkedEvent({id:arguments[0]},'event')", origin)
            assert not driver.find_elements(By.CSS_SELECTOR, selector)
            assert not driver.find_elements(By.CSS_SELECTOR, guide)
            driver.save_screenshot(str(out / ('garifuna-guide-blocked-' + origin + '.png')))
            print('BLOCKED_AS_EXPECTED: ordinary 1797 event active, approved reader entry absent:', origin, flush=True)
            continue
        wait.until(lambda _: js("return window.HistoryStories.isLinkedEvent({id:arguments[0]},'event')", origin))
        entry = hit(selector)
        assert entry.get_attribute('data-story-source') == origin
        entry.click()
        wait.until(lambda _: len(driver.find_elements(By.CSS_SELECTOR, guide + ' [data-story-index-event]')) == 4)
        assert driver.find_element(By.CSS_SELECTOR, '.major-story-article').get_attribute('data-story-id') == topic
        assert len(driver.find_elements(By.CSS_SELECTOR, guide + ' .story-geography-text')) == 1
        assert len(driver.find_elements(By.CSS_SELECTOR,'.major-story-article .story-section'))==26
        assert len(driver.find_elements(By.CSS_SELECTOR,'.major-story-article .story-event-link'))==23
        assert len(driver.find_elements(By.CSS_SELECTOR,selector))==0  # article replaces dossier
        ordinary()
        hit(guide + ' [data-story-index-event="' + baliceaux + '"]').click()
        wait.until(lambda _: js("return window.atlasStoryBridge.activeFocusId()===arguments[0]&&window.atlasStoryBridge.currentYear()===1796", baliceaux))
        hit(guide + ' [data-story-open-event="' + baliceaux + '"]').click()
        wait.until(lambda _: js("return window.atlasStoryBridge.selectedEventId()===arguments[0]", baliceaux))
        hit('[data-story-back]').click()
        hit('.major-story-article [data-story-return]').click()
        wait.until(lambda _: js("return window.atlasStoryBridge.selectedEventId()===arguments[0]&&window.atlasStoryBridge.currentYear()===1797", origin))
        ordinary()
        driver.save_screenshot(str(out / ('garifuna-guide-published-' + origin + '.png')))
        print('PASS ordinary published entry and return:', origin, flush=True)
    print('PUBLICATION_GATE=' + ('BLOCKED_AS_EXPECTED (not a public acceptance pass)' if args.mode == 'blocked' else ('PRODUCTION_ACCEPTANCE_PASS' if args.environment=='production' else 'APPROVED_CANDIDATE_ACCEPTANCE_PASS_NOT_LIVE')), flush=True)
except Exception:
    driver.save_screenshot(str(out / 'garifuna-guide-public-gate-failure.png'))
    raise
finally:
    driver.quit()
