"""Actual ordinary T20 desktop visitor, all 19 original body anchors, map and back.
Browser JS only observes DOM and scrolls; actual pointer and keyboard activate links."""
import json,os,re,time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException,StaleElementReferenceException
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
root=Path(__file__).resolve().parents[1]
reg=json.loads((root/'research/19c/consolidated/T20_VERIFIED_EVENT_GIS_REGISTER.json').read_text())
a=json.loads((root/reg['article_file']).read_text())
topic=reg['story_id'];origin=reg['links'][0]['id'];year=1849
events={e['id']:e for e in reg['events']}
ids=[e['id'] for e in reg['links']]
out=root/'browser-smoke-results';out.mkdir(exist_ok=True)
opts=Options()
for flag in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):opts.add_argument(flag)
d=webdriver.Chrome(options=opts);w=WebDriverWait(d,120);js=d.execute_script
base=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')
def shot(n):d.save_screenshot(str(out/('t20-fiscal-'+n+'.png')))
def hit(selector):
 def ready(_):
  try:
   e=d.find_element(By.CSS_SELECTOR,selector)
   js("arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})",e)
   return e if e.is_enabled() and js("const b=arguments[0],r=b.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!h&&(h===b||b.contains(h))",e) else False
  except (NoSuchElementException,StaleElementReferenceException):return False
 return w.until(ready)
def selected(id):w.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",id))
def article():
 w.until(lambda _:js("return document.querySelector('.major-story-article')?.dataset.storyId===arguments[0]&&document.querySelectorAll('.major-story-article .story-section').length===19",topic))
 assert js("return [...document.querySelectorAll('.major-story-article .story-section')].map(e=>e.id)")==['story-section-'+s['id'] for s in a['sections']]
 assert js("return [...document.querySelectorAll('.major-story-article .story-body [data-story-event]')].map(e=>e.dataset.storyEvent)")==ids
 assert not d.find_elements(By.CSS_SELECTOR,'.major-story-article [data-public-preview=true]')
try:
 d.get(base+'?year='+str(year))
 w.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])",origin))
 print('ENV',d.capabilities.get('browserVersion'),js('return [innerWidth,innerHeight]'),d.current_url,flush=True)
 assert 'review' not in d.current_url
 hit('#eventList [data-eid="'+origin+'"]').click();selected(origin)
 entry=hit('#dossierBody [data-story-open="'+topic+'"]')
 assert entry.get_attribute('data-story-source')==origin
 entry.send_keys(Keys.ENTER);article()
 w.until(lambda _:js("return document.activeElement?.matches('.major-story-header h2')"))
 shot('overview')
 hit('.major-story-article details.story-sources summary').click()
 links=d.find_elements(By.CSS_SELECTOR,'.major-story-article .source-list a.source-link')
 assert len(links)==31
 assert [x.get_attribute('href') for x in links]==[s['url'] for s in a['sources']]
 assert all(x.get_attribute('target')=='_blank' for x in links)
 print('PASS 19 body anchors, 19 original sections, 31 sources, ordinary approved entry',flush=True)
 # Exercise every link by real input; keyboard and pointer alternate.
 # For each mapped entry, confirm center modulo 360 and unchanged zoom.
 # For each unlocated entry, confirm only year changes and a text preview appears.
 mapped=0;unlocated=0
 archive_ids={'E19-T20-1853-B69-E02','E19-T20-1891-B71-E03','E19-T20-1896-B73-E05'}
 for i,eid in enumerate(ids):
  e=events[eid];sel='.major-story-article .story-body [data-story-event="'+eid+'"]'
  el=hit(sel);v=js('return window.atlasReadViewport()')
  if i%2:el.send_keys(Keys.ENTER)
  else:el.click()
  w.until(lambda _:js("return window.atlasStoryBridge.currentYear()===arguments[0]&&window.atlasStoryBridge.activeHasEvent(arguments[1])",e['year'],eid))
  if e['lat'] is None:
   w.until(lambda _:d.find_element(By.CSS_SELECTOR,'.story-event-preview [data-story-open-event="'+eid+'"]').is_displayed())
   now=js('return window.atlasReadViewport()')
   assert now['zoom']==v['zoom']
   unlocated+=1
   if eid=='E19-T20-1875-B20-E01':
    shot('deccan-text-preview')
    hit('.story-event-preview [data-story-open-event="'+eid+'"]').click();selected(eid)
    hit('[data-story-back]').click();article();print('PASS Deccan textual archive/back',flush=True)
   else:hit('.story-event-preview [data-story-preview-close]').click()
  else:
   w.until(lambda _:js("return window.atlasStoryBridge.activeFocusId()===arguments[0]",eid))
   w.until(lambda _:js("const v=window.atlasReadViewport(),tol=2*360/(256*2**v.zoom);return Math.abs(v.center.lat-arguments[0])<=tol&&Math.abs(((v.center.lng-arguments[1])%360+540)%360-180)<=tol",e['lat'],e['lng']))
   assert js('return window.atlasReadViewport().zoom')==v['zoom'];mapped+=1
   if eid in archive_ids:
    shot('focus-'+str(i))
    hit('.major-story-article .story-body [data-story-open-event="'+eid+'"]').send_keys(Keys.ENTER);selected(eid)
    hit('[data-story-back]').send_keys(Keys.ENTER);article()
    w.until(lambda _:js("return document.activeElement?.dataset.storyEvent===arguments[0]",eid))
    print('PASS original body archive and exact focus return',eid,flush=True)
  print('PASS original body event',eid,e['year'],'text-only' if e['lat'] is None else 'map',flush=True)
 assert (mapped,unlocated)==(13,6)
 hit('.major-story-article [data-story-return]').send_keys(Keys.ENTER);selected(origin)
 w.until(lambda _:js("return window.atlasStoryBridge.currentYear()===1849&&document.activeElement?.dataset.storyOpen===arguments[0]",topic))
 shot('origin-return')
 print('PASS all 19 actual anchor activations (13 mapped, 6 textual), exact archive return, original 1849 event and keyboard focus',flush=True)
except Exception:
 shot('failure');raise
finally:d.quit()
