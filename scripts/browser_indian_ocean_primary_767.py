"""Actual desktop visitor path, unchanged source-linked historical coordinates."""
import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.common.keys import Keys

out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):opts.add_argument(arg)
driver=webdriver.Chrome(options=opts);wait=WebDriverWait(driver,120);js=driver.execute_script
base=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')
g='.story-geography-guide'
def hit(selector):
    def ready(_):
        try:
            el=driver.find_element(By.CSS_SELECTOR,selector)
            js("arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})",el)
            return el if el.is_enabled() and js("const b=arguments[0],r=b.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!h&&(h===b||b.contains(h))",el) else False
        except (NoSuchElementException,StaleElementReferenceException):
            return False
    return wait.until(ready)
cases=[
 ('T064','E20-T064-MAURITIUS-SUGAR-LAND-INDENTURE-1900-1968','E20-T064-DEPOT00',1900,['E20-T064-DEPOT00'],3,'对外事务、防务与内部安全','IO26-MU-UN68',False),
 ('T065','E20-T065-SEYCHELLES-PLANTATIONS-LABOUR-EXILE-1900-1976','E20-T065-CIN08',1908,['E20-T065-CIN08'],2,'6月29日','IO26-SE-ISLANDS76',True),
 ('T066','E20-T066-CHAGOS-FORCED-DISPLACEMENT-1964-1998','E20-T066-REMOVE71',1971,['E20-T066-REMOVE71','E20-T066-SALOMON71','E20-T066-LAST73','E20-T066-MAHE71','E20-T066-RESIST73'],1,'1976年6月28日','IO26-SE-ISLANDS76',False)]
import json
idx=json.loads(Path('data/stories/serial/index.json').read_text())
try:
    for tag,topic,origin,year,ids,text_count,phrase,source_id,preview in cases:
        driver.get(base+'?year='+str(year))
        wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])",origin))
        js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",origin)
        hit('[data-story-open="'+topic+'"]').click()
        wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,g+' [data-story-index-event]'))==len(ids))
        article=driver.find_element(By.CSS_SELECTOR,'.major-story-article')
        assert phrase in article.get_attribute('textContent'),tag
        entry=next(t for t in idx['topics'] if t['id']==topic)
        assert (entry['status'],entry['publication_review'],entry.get('public_preview',False)) == (('editorial_review','not_submitted',True) if preview else ('published','approved',False)),tag
        assert article.get_attribute('data-story-id')==topic,tag
        assert not article.find_elements(By.CSS_SELECTOR,'[data-public-preview="true"]'),tag
        assert '史料独立复核尚未完成' not in article.text and '公开初稿' not in article.text,tag
        if preview:
            assert not article.find_elements(By.CSS_SELECTOR,'[data-story-share]'),tag
            assert 'story=' not in driver.current_url,tag
        else:
            assert hit('.major-story-article [data-story-share]').is_displayed(),tag
            assert 'story='+topic in driver.current_url and 'event='+origin in driver.current_url,tag
        print('PASS '+tag+' registry permission, actual entry and share control; legacy badge absent',flush=True)
        texts=driver.find_elements(By.CSS_SELECTOR,g+' .story-geography-text')
        assert len(texts)==text_count and all(not x.find_elements(By.CSS_SELECTOR,'button') for x in texts),tag
        data=json.loads(Path(next(x['article_file'] for x in idx['topics'] if x['id']==topic)).read_text())
        src=next(s for s in data['sources'] if s['id']==source_id)
        hit('.major-story-article details.story-sources summary').click()
        link=hit('.major-story-article .source-link[href="'+src['url']+'"]')
        assert link.text.strip() and link.get_attribute('target')=='_blank'
        driver.save_screenshot(str(out/('io767-'+tag+'-source.png')))
        for i,eid in enumerate(ids):
            sel=g+' [data-story-index-event="'+eid+'"]'
            point=hit(sel); zoom=js("return window.atlasReadViewport().zoom")
            if i==1:point.send_keys(Keys.ENTER)
            else:point.click()
            wait.until(lambda _:js("const e=window.atlasStoryBridge.eventById(arguments[0]);return window.atlasStoryBridge.activeFocusId()===arguments[0]&&window.atlasStoryBridge.currentYear()===e.year",eid))
            wait.until(lambda _:js("const e=window.atlasStoryBridge.eventById(arguments[0]),v=window.atlasReadViewport(),tol=2*360/(256*2**v.zoom);return Math.abs(v.center.lat-e.lat)<=tol&&Math.abs(((v.center.lng-e.lng)%360+540)%360-180)<=tol",eid))
            assert js("return window.atlasReadViewport().zoom")==zoom
            driver.save_screenshot(str(out/('io767-'+tag+'-focus-'+str(i)+'.png')))
            hit(g+' [data-story-open-event="'+eid+'"]').click()
            wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",eid))
            hit('[data-story-back]').click()
            wait.until(lambda _:js("return document.activeElement?.dataset.storyIndexEvent===arguments[0]&&!!document.activeElement.closest('.story-geography-guide')",eid))
        hit('.major-story-article [data-story-return]').click()
        wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]&&window.atlasStoryBridge.currentYear()===arguments[1]",origin,year))
        print('PASS '+tag+' public guide, source, exact map year/focus, archive and return; preview permission preserved',flush=True)
    # Exercise a fresh ordinary URL for an approved article and a forged preview share.
    # Both pages load the real registry and original event data; no mocked responses.
    for tag,topic,origin,year,_,_,_,_,preview in cases:
        driver.get(base+'?year='+str(year)+'&story='+topic+'&event='+origin)
        wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])",origin))
        if preview:
            driver.execute_async_script("const done=arguments[arguments.length-1];requestAnimationFrame(()=>requestAnimationFrame(()=>done(true)))")
            assert not driver.find_elements(By.CSS_SELECTOR,'.major-story-article'),'preview share URL must not auto-open '+tag
            js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",origin)
            hit('[data-story-open="'+topic+'"]').click()
            wait.until(lambda _:js("return document.querySelector('.major-story-article')?.dataset.storyId===arguments[0]",topic))
            assert not driver.find_elements(By.CSS_SELECTOR,'.major-story-article [data-story-share]')
        else:
            wait.until(lambda _:js("return document.querySelector('.major-story-article')?.dataset.storyId===arguments[0]",topic))
            assert hit('.major-story-article [data-story-share]').is_displayed()
        driver.save_screenshot(str(out/('io767-'+tag+'-share-permission.png')))
        print('PASS '+tag+' ordinary share URL '+('denied; explicit public preview entry works' if preview else 'restores approved article'),flush=True)
    # A genuine review-only topic must not become an ordinary entry.
    restricted='E19-E79-IONIAN-PROTECTORATE-1864'
    restricted_event='E19-E79-IO-NEG64'
    entry=next(t for t in idx['topics'] if t['id']==restricted)
    assert (entry['status'],entry['publication_review'],entry.get('public_preview',False),entry.get('review_entry_required'))==('editorial_review','not_submitted',False,True)
    driver.get(base+'?year=1864')
    wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:'E20-T065-CIN08'},'event')"))
    assert not js("return window.HistoryStories.isLinkedEvent({id:arguments[0]},'event')",restricted_event)
    driver.execute_async_script("const done=arguments[arguments.length-1];Promise.resolve(window.HistoryStories.openStory(arguments[0],false,arguments[1])).then(()=>done(true),()=>done(false))",restricted,restricted_event)
    assert not driver.find_elements(By.CSS_SELECTOR,'.major-story-article')
    assert not driver.find_elements(By.CSS_SELECTOR,'[data-story-open="'+restricted+'"]')
    print('PASS review-only Ionian ordinary entry and direct open denied',flush=True)
except Exception:
    driver.save_screenshot(str(out/'io767-failure.png'));raise
finally:driver.quit()
