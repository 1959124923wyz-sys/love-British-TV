import os
import json
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'): opts.add_argument(arg)
driver=webdriver.Chrome(options=opts)
wait=WebDriverWait(driver,120)
js=lambda q,*args:driver.execute_script(q,*args)
out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
try:
 for topic,first,year,minimum,items in [
 ('E20-T083-BANABA-PHOSPHATE-1900-1997','E20-T083-ARRIVE45',1945,26,[('E20-T083-DISC00',1900,-0.855,169.539),('E20-T083-ACQUIRE31',1931,-0.855,169.539),('E20-T083-ARRIVE45',1945,-16.50095,-179.9667),('E20-T083-COUNCIL46',1946,-16.50095,-179.9667),('E20-T083-LEASE47',1947,None,None),('E20-T083-ACCT68',1968,None,None),('E20-T083-TAR77',1977,1.3278,172.97696),('E20-T083-UK97',1997,None,None)]),
 ('E20-T084-NAURU-PHOSPHATE-1906-1994','E20-T084-IND68',1968,21,[('E20-T084-AGREE67',1967,-35.283,149.128),('E20-T084-IND68',1968,-0.55085,166.9252),('E20-T084-TRANSFER70',1970,None,None),('E20-T084-ICJ92',1992,52.077,4.299),('E20-T084-PLAN94',1994,-0.55085,166.9252)])]:
  driver.get(os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')+'?year='+str(year))
  wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'"))
  decade=(year//10)*10
  records=json.loads(Path(f'data/stories/serial/chronology-{decade}-{decade+9}.json').read_text(encoding='utf-8'))['events']
  registry=json.loads(Path('data/stories/serial/index.json').read_text(encoding='utf-8'))
  hidden={eid for t in registry['topics'] if t.get('review_entry_required') and not ((t.get('status')=='published' and t.get('publication_review')=='approved') or (t.get('id','').startswith('E20-') and t.get('public_preview') is True and t.get('status')=='editorial_review' and t.get('publication_review')=='not_submitted')) for eid in t.get('review_event_ids',[])}
  sentinel=next(e['id'] for e in records if e['id'] not in hidden and e['id']!=first)
  wait.until(lambda _:js("return window.atlasStoryBridge?.currentYear()===arguments[0]&&window.atlasStoryBridge?.activeHasEvent(arguments[1])&&window.HistoryStories?.isLinkedEvent({id:'E20-T030-MANDATE'},'event')&&typeof window.atlasStoryBridge.activeSpatialHasEvent==='function'",year,sentinel))
  assert js("return !!window.atlasStoryBridge.eventById(arguments[0])",first), 'approved event missing at ordinary entry'
  assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])",first), 'approved geometry missing at ordinary entry'
  # Retain a negative ordinary-entry check for an unrelated, unapproved topic.
  # A review-only article can reuse public events without owning any hidden event IDs.
  pending=next((t for t in registry['topics'] if t.get('review_entry_required') and not ((t.get('status')=='published' and t.get('publication_review')=='approved') or (t.get('id','').startswith('E20-') and t.get('public_preview') is True and t.get('status')=='editorial_review' and t.get('publication_review')=='not_submitted')) and t.get('event_ids')), None)
  if pending is not None:
   assert not driver.find_elements(By.CSS_SELECTOR,'[data-story-open="'+pending['id']+'"]')
   driver.execute_async_script("const done=arguments[arguments.length-1];Promise.resolve(window.HistoryStories.openStory(arguments[0],false,arguments[1])).then(()=>done(true),()=>done(false))",pending['id'],(pending.get('review_event_ids') or pending['event_ids'])[0])
   assert not driver.find_elements(By.CSS_SELECTOR,'.major-story-article'), 'unapproved topic leaked by direct openStory'
  else:
   # When all 20C topics are accessible, a research-only record must still be blocked.
   research=next(t for t in registry['topics'] if t['status']=='research_only' and not t.get('article_file'))
   driver.execute_async_script("const done=arguments[arguments.length-1];Promise.resolve(window.HistoryStories.openStory(arguments[0],false,arguments[1])).then(()=>done(true),()=>done(false))",research['id'],first)
   assert not driver.find_elements(By.CSS_SELECTOR,'.major-story-article'), 'research-only article leaked'
  wait.until(lambda _:js("return window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])",first))
  js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",first)
  wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'[data-story-open="'+topic+'"]'))>0)
  js("window.HistoryStories.openStory(arguments[0],false,arguments[1])",topic,first)
  wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'.major-story-article [data-story-event]'))>=minimum)
  for event,y,lat,lng in items:
   el=driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+event+'"]')
   js("arguments[0].scrollIntoView({block:'center'});arguments[0].click()",el)
   wait.until(lambda _:js("return window.atlasStoryBridge.currentYear()===arguments[0]",y))
   if lat is not None:
    wait.until(lambda _:js("const c=window.atlasReadViewport().center;const d=((c.lng-arguments[1])%360+540)%360-180;return Math.abs(c.lat-arguments[0])<2&&Math.abs(d)<2",lat,lng))
   driver.save_screenshot(str(out/(event+'.png')))
  el=driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+first+'"]')
  js("arguments[0].scrollIntoView({block:'center'});arguments[0].dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true}))",el)
  wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'[data-story-back]'))>0)
  js("document.querySelector('[data-story-back]').click()")
  wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'.major-story-article [data-story-event]'))>=minimum)
 print('PASS T083/T084 desktop chronological navigation and antimeridian-safe map focus')
except Exception:
 driver.save_screenshot(str(out/'20c-t083-t084-failure.png'))
 raise
finally: driver.quit()
