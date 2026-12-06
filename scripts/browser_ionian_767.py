"""Desktop review entry; no change to public visibility."""
import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):opts.add_argument(arg)
driver=webdriver.Chrome(options=opts);wait=WebDriverWait(driver,90);js=driver.execute_script
out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
base=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')
topic='E19-E79-IONIAN-PROTECTORATE-1864';origin='E19-E79-IO-UNION64'
def ready():
    wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&!!window.HistoryStories?.openStory"))
def click(sel):
    el=wait.until(lambda _:next((e for e in driver.find_elements(By.CSS_SELECTOR,sel) if e.is_displayed() and e.is_enabled()),False))
    js("arguments[0].scrollIntoView({block:'center',behavior:'instant'});arguments[0].click()",el);return el
try:
    driver.get(base+'?year=1864');ready()
    assert not js("return window.HistoryStories.isLinkedEvent({id:arguments[0]},'event')",origin)
    driver.get(base+'?review19c=1&review20c=1&year=1864');ready()
    wait.until(lambda _:js("return window.HistoryStories.isLinkedEvent({id:arguments[0]},'event')&&!!window.atlasStoryBridge.eventById(arguments[0])",origin))
    js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",origin)
    entry=wait.until(lambda _:driver.find_element(By.CSS_SELECTOR,'#dossierBody [data-story-open="'+topic+'"]'))
    assert entry.get_attribute('data-story-source')==origin
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",origin))
    click('#dossierBody [data-story-open="'+topic+'"]')
    article=wait.until(lambda _:driver.find_element(By.CSS_SELECTOR,'.major-story-article'))
    assert '6月2日' in article.get_attribute('textContent')
    assert not article.find_elements(By.CSS_SELECTOR,'[data-public-preview="true"]')
    guide=article.find_element(By.CSS_SELECTOR,'.story-geography-guide')
    assert len(guide.find_elements(By.CSS_SELECTOR,'.story-geography-text'))==2
    assert not guide.find_elements(By.CSS_SELECTOR,'button')
    driver.save_screenshot(str(out/'ionian-767-guide.png'))
    click('.major-story-article details.story-sources summary')
    links=article.find_elements(By.CSS_SELECTOR,'.source-link')
    assert any('1815年11月5日巴黎条约' in e.text and '1816-02-02' in e.get_attribute('href') for e in links)
    assert all(e.text.strip() for e in links)
    driver.save_screenshot(str(out/'ionian-767-sources.png'))
    click('.major-story-article [data-story-return]')
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",origin))
    print('PASS Ionian review desktop, public gate, text-only guide, source label, return')
except Exception:
    driver.save_screenshot(str(out/'ionian-767-failure.png'))
    print('Diagnostic dossier:',js("return document.getElementById('dossierBody')?.innerText?.slice(0,1000)"))
    print('Diagnostic selected:',js("return window.atlasStoryBridge?.selectedEventId?.()"))
    raise
finally:driver.quit()
