"""Desktop Chrome regression: public T05 guide, actual click/keyboard, exact event and return."""
import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

out=Path(__file__).resolve().parents[1]/'browser-smoke-results'
out.mkdir(exist_ok=True)
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):
    opts.add_argument(arg)
driver=webdriver.Chrome(options=opts)
wait=WebDriverWait(driver,180)
js=lambda q,*a:driver.execute_script(q,*a)
story='E19-T05-MORANT-BAY-MARTIAL-LAW-CROWN-COLONY'
origin='E19-T05-1865-OCT07-COURT-PROTEST'
ids=['E19-T05-1865-OCT10-PETITION','E19-T05-1865-OCT17-GORDON-SURRENDER','E19-T05-1865-OCT21-GORDON-TRIAL']
guide='.story-geography-guide'
def hit(selector):
    def ready(_):
        el=driver.find_element(By.CSS_SELECTOR,selector)
        js("arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})",el)
        ok=js("const b=arguments[0],r=b.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!h&&(h===b||b.contains(h))",el)
        return el if ok and el.is_enabled() else False
    return WebDriverWait(driver,20).until(ready)
def story_ready(_):
    return len(driver.find_elements(By.CSS_SELECTOR,guide+' [data-story-index-event]'))==3
try:
    driver.get(os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')+'?year=1865')
    wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&!!window.atlasStoryBridge?.eventById(arguments[0])&&!!window.HistoryStories?.openStory",origin))
    js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",origin)
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'[data-story-open="'+story+'"]'))>0)
    hit('[data-story-open="'+story+'"]').click()
    wait.until(story_ready)
    assert len(driver.find_elements(By.CSS_SELECTOR,'.major-story-article [data-story-event]'))==23
    text=driver.find_elements(By.CSS_SELECTOR,guide+' .story-geography-text')
    assert len(text)==1 and '萨里郡' in text[0].text
    assert not text[0].find_elements(By.CSS_SELECTOR,'button')
    driver.save_screenshot(str(out/'morant-bay-guide.png'))
    for i,event in enumerate(ids):
        selector=guide+' [data-story-index-event="'+event+'"]'
        zoom=js("return window.atlasReadViewport().zoom")
        el=hit(selector)
        if i==1:
            el.send_keys(Keys.ENTER)
        else:
            el.click()
        wait.until(lambda _:js("return window.atlasStoryBridge.activeFocusId()===arguments[0]&&window.atlasStoryBridge.currentYear()===1865",event))
        # Scale-dependent rounding tolerance for Leaflet's viewport at current zoom.
        wait.until(lambda _:js("const e=window.atlasStoryBridge.eventById(arguments[0]),v=window.atlasReadViewport(),tol=2*360/(256*2**v.zoom);return Math.abs(v.center.lat-e.lat)<=tol&&Math.abs(v.center.lng-e.lng)<=tol",event))
        assert js("return window.atlasReadViewport().zoom")==zoom
        action=guide+' [data-story-open-event="'+event+'"]'
        wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,action))==1)
        driver.save_screenshot(str(out/('morant-bay-focus-'+str(i)+'.png')))
        hit(action).click()
        wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",event))
        wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'[data-story-back]'))>0)
        hit('[data-story-back]').click()
        wait.until(story_ready)
        wait.until(lambda _:js("return document.activeElement?.dataset.storyIndexEvent===arguments[0]&&!!document.activeElement.closest('.story-geography-guide')",event))
        driver.save_screenshot(str(out/('morant-bay-return-'+str(i)+'.png')))
    hit('.major-story-article [data-story-return]').click()
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]&&window.atlasStoryBridge.currentYear()===1865",origin))
    assert not driver.find_elements(By.CSS_SELECTOR,'[data-story-back]')
    driver.save_screenshot(str(out/'morant-bay-origin.png'))
    print('PASS desktop T05: 3 guide locations, keyboard, exact map event, archive, restored guide focus, original event return; text-only Surrey')
except Exception:
    driver.save_screenshot(str(out/'morant-bay-failure.png'))
    raise
finally:
    driver.quit()
