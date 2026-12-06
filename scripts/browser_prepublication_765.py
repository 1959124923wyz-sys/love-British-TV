"""Two editorial fixes only; actual desktop Chrome, local candidate, no deployment."""
import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException

out=Path(__file__).resolve().parents[1]/'browser-smoke-results'
out.mkdir(exist_ok=True)
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):
    opts.add_argument(arg)
driver=webdriver.Chrome(options=opts)
wait=WebDriverWait(driver,90)
js=lambda q,*a:driver.execute_script(q,*a)
base=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')
def hit(selector):
    def ready(_):
        try:
            el=driver.find_element(By.CSS_SELECTOR,selector)
            js("arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})",el)
            ok=js("const b=arguments[0],r=b.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!h&&(h===b||b.contains(h))",el)
            return el if ok and el.is_enabled() else False
        except (NoSuchElementException,StaleElementReferenceException):
            return False
    return wait.until(ready)
def open_story(query,origin,story):
    driver.get(base+query)
    wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&!!window.atlasStoryBridge?.eventById(arguments[0])&&!!window.HistoryStories?.openStory",origin))
    js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",origin)
    hit('[data-story-open="'+story+'"]').click()
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'.major-story-article'))==1)
try:
    open_story('?review18c=1&year=1718','E18C-JAM-1718-PURSUIT-LAW','E18-A06-JAMAICA-PUNISHMENT-LAWS-1718-1788')
    hit('.major-story-article details.story-sources summary').click()
    selector='.major-story-article .source-link[href="https://www.history.ac.uk/library/collections/colonial-history-collections"]'
    source=hit(selector)
    assert '英国历史研究所' in source.text and 'Colonial History Collections' in source.text and '馆藏导览' in source.text,source.text
    assert source.get_attribute('target')=='_blank'
    driver.save_screenshot(str(out/'prepublication-765-jamaica-source.png'))
    origin='E19-IR-1847-QUARTER-ACRE-RULE'
    open_story('?year=1847',origin,'E19-T10-IRISH-FAMINE-EVICTIONS-ESTATES')
    event='E19-IR-1846-SKIBBEREEN-WAGE-MARCH'
    selector='.story-geography-guide [data-story-index-event="'+event+'"]'
    point=hit(selector)
    assert point.find_element(By.CSS_SELECTOR,'small').text=='1846年卡赫拉工赈工人到斯基伯林追讨欠薪'
    assert len(driver.find_elements(By.CSS_SELECTOR,'.story-geography-guide [data-story-index-event]'))==5
    assert driver.find_elements(By.CSS_SELECTOR,'.major-story-article [data-story-event="E19-IR-1846-SKIBBEREEN-SOUP-HOUSE"]')
    zoom=js("return window.atlasReadViewport().zoom")
    point.click()
    wait.until(lambda _:js("return window.atlasStoryBridge.activeFocusId()===arguments[0]&&window.atlasStoryBridge.currentYear()===1846",event))
    wait.until(lambda _:js("const e=window.atlasStoryBridge.eventById(arguments[0]),v=window.atlasReadViewport().center;return Math.abs(v.lat-e.lat)<1.4&&Math.abs(v.lng-e.lng)<1.4",event))
    assert js("return window.atlasReadViewport().zoom")==zoom
    driver.save_screenshot(str(out/'prepublication-765-skibbereen.png'))
    hit('.story-geography-guide [data-story-open-event="'+event+'"]').click()
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",event))
    hit('[data-story-back]').click()
    wait.until(lambda _:js("return document.activeElement?.dataset.storyIndexEvent===arguments[0]&&!!document.activeElement.closest('.story-geography-guide')",event))
    assert driver.find_element(By.CSS_SELECTOR,selector+' small').text=='1846年卡赫拉工赈工人到斯基伯林追讨欠薪'
    driver.save_screenshot(str(out/'prepublication-765-return.png'))
    hit('.major-story-article [data-story-return]').click()
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]&&window.atlasStoryBridge.currentYear()===1847",origin))
    print('PASS two fixes: named visible IHR source and unchanged href; exact Skibbereen note, map year/focus, archive, restored guide and original event')
except Exception:
    driver.save_screenshot(str(out/'prepublication-765-failure.png'))
    raise
finally:
    driver.quit()
