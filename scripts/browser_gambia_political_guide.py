"""Public desktop geography guide: actual entry, pointer/keyboard focus, archives and return."""
import os,json,hashlib,re
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException,StaleElementReferenceException
from selenium.webdriver.common.keys import Keys
out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):opts.add_argument(arg)
driver=webdriver.Chrome(options=opts);wait=WebDriverWait(driver,120);js=driver.execute_script
base=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')
topic='E20-T054-GAMBIA-GROUNDNUT-TAX-LABOUR-1900-1965';origin='E20-T054-UNION29'
data=json.loads(Path('data/stories/serial/e20-t054-gambia-groundnut-tax-labour-1900-1965.json').read_text());g='.story-geography-guide'
ids=["E20-T054-UNION29","E20-T054-DEV49"]
def hit(selector):
    def ready(_):
        try:
            el=driver.find_element(By.CSS_SELECTOR,selector)
            js("arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})",el)
            return el if el.is_enabled() and js("const b=arguments[0],r=b.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!h&&(h===b||b.contains(h))",el) else False
        except (NoSuchElementException,StaleElementReferenceException):return False
    return wait.until(ready)
try:
    driver.get(base+'?year=1929')
    wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])",origin))
    assert 'review20c' not in driver.current_url
    # Actual ordinary event-list entry and dossier's matching story button.
    hit('#eventList [data-eid="'+origin+'"]').click()
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",origin))
    entry=hit('#dossierBody [data-story-open="'+topic+'"]')
    assert entry.get_attribute('data-story-source')==origin
    entry.click()
    wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,g+' [data-story-index-event]'))==2)
    article=driver.find_element(By.CSS_SELECTOR,'.major-story-article')
    assert not article.find_elements(By.CSS_SELECTOR,'[data-public-preview="true"]')
    assert len(article.find_elements(By.CSS_SELECTOR,'.story-section'))==12
    # Same real 1929 list/dossier entry, verify the revised reader prose before original politics checks.
    raw=Path('.github/qa/editor133-gambia-prose.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='b242d0e04c68cbe3d4848acf3832e416599940af'
    prose=json.loads(raw)
    normalize=lambda text:re.sub(r'\s+','',text)
    assert normalize(prose['lead']['after']) in normalize(article.get_attribute('textContent'))
    for q in prose['sections']:
        sec=driver.find_element(By.ID,'story-section-'+q['id'])
        rows=js(r"""return (paragraphs=>paragraphs.map(p=>{const buttons=[...p.querySelectorAll('button[data-story-event]')].map(b=>{const label=b.title,id=b.dataset.storyEvent,ev=window.atlasStoryBridge.eventById(id),critical=/\d[\d,.]*\s*(?:名|人|艘|吨|镑|英镑|英里|亩|英亩|%|％)/.test(label),short=ev&&label.length>22&&!critical?(window.HistoryHeadlines?.eventTitle?.(ev)||ev.name||''):label;return {id,label,visible:b.textContent,expected:short};});const clone=p.cloneNode(true);for(const b of clone.querySelectorAll('button[data-story-event]'))b.replaceWith(document.createTextNode(b.title));return {text:clone.textContent,buttons};}))(Array.from(arguments[0].querySelectorAll(':scope > p')))""",sec)
        assert len(rows)==len(q['after']['paragraphs'])
        for row,text in zip(rows,q['after']['paragraphs']):
            expected=re.sub(r'\[\[[^|]+\|([^\]]+)\]\]',r'\1',text)
            assert row['text']==expected,(q['id'],expected,row)
            assert [(b['id'],b['label']) for b in row['buttons']]==re.findall(r'\[\[([^|]+)\|([^\]]+)\]\]',text)
            assert all(b['visible'] and b['visible']==b['expected'] for b in row['buttons']),row
    print('PASS revised Gambia lead and two sections through original 1929 public entry',flush=True)
    texts=driver.find_elements(By.CSS_SELECTOR,g+' .story-geography-text')
    assert len(texts)==2 and any('保护国' in t.text for t in texts) and all(not t.find_elements(By.CSS_SELECTOR,'button') for t in texts)
    assert [e.get_attribute('data-story-index-event') for e in driver.find_elements(By.CSS_SELECTOR,g+' [data-story-index-event]')]==ids
    driver.save_screenshot(str(out/'gambia-political-guide-overview.png'))
    hit('.major-story-article details.story-sources summary').click()
    fixture_raw=Path('.github/qa/editor136-gambia-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(fixture_raw)).encode()+b'\0'+fixture_raw).hexdigest()=='6917b295f240e2cb6ac9b9d2b0e9fb22d7a823e3'
    fixture=json.loads(fixture_raw)
    additions=fixture['article_sources'];new_ids={s['id'] for s in additions}
    assert len(additions)==len(new_ids)==7
    assert [s for s in data['sources'] if s['id'] in new_ids]==additions
    old_sources=[s for s in data['sources'] if s['id'] not in new_ids]
    assert len(old_sources)==20
    political_sources=old_sources[-7:]
    assert [s['id'] for s in political_sources]==['E20-T054-POL-ASSEMBLY','E20-T054-POL-PPP','E20-T054-POL-CONF61','E20-T054-POL-REG63','E20-T054-POL-AUT63','E20-T054-POL-IND64','E20-T054-POL-DISPUTE63']
    urls=[s['url'] for s in political_sources]
    actual=[e.get_dom_attribute('href') for e in driver.find_elements(By.CSS_SELECTOR,'.major-story-article details.story-sources .source-link')]
    assert [u for u in actual if u in urls]==urls
    for s in political_sources:
        link=hit('.major-story-article .source-link[href="'+s['url']+'"]')
        assert link.text.strip() and link.get_attribute('target')=='_blank'
    driver.save_screenshot(str(out/'gambia-political-guide-sources.png'))
    for i,eid in enumerate(ids):
        sel=g+' [data-story-index-event="'+eid+'"]'
        point=hit(sel);zoom=js("return window.atlasReadViewport().zoom")
        if i==1:point.send_keys(Keys.ENTER)
        else:point.click()
        wait.until(lambda _:js("const e=window.atlasStoryBridge.eventById(arguments[0]);return window.atlasStoryBridge.activeFocusId()===arguments[0]&&window.atlasStoryBridge.currentYear()===e.year",eid))
        wait.until(lambda _:js("const e=window.atlasStoryBridge.eventById(arguments[0]),v=window.atlasReadViewport(),tol=2*360/(256*2**v.zoom);return Math.abs(v.center.lat-e.lat)<=tol&&Math.abs(((v.center.lng-e.lng)%360+540)%360-180)<=tol",eid))
        assert js("return window.atlasReadViewport().zoom")==zoom
        driver.save_screenshot(str(out/('gambia-political-guide-focus-'+str(i)+'.png')))
        hit(g+' [data-story-open-event="'+eid+'"]').click()
        wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",eid))
        hit('[data-story-back]').click()
        wait.until(lambda _:js("return document.activeElement?.dataset.storyIndexEvent===arguments[0]&&!!document.activeElement.closest('.story-geography-guide')",eid))
        print('PASS guide map/year, archive, return focus',eid,flush=True)
    hit('.major-story-article [data-story-return]').click()
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]&&window.atlasStoryBridge.currentYear()===1929",origin))
    print('PASS Gambia public desktop: 2 point actions, 2 text-only, 7 sources, 2 archive returns, origin 1929',flush=True)
except Exception:
    driver.save_screenshot(str(out/'gambia-political-guide-failure.png'));raise
finally:driver.quit()
