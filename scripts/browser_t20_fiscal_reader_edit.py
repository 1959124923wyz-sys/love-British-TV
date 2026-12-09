"""Actual ordinary T20 desktop visitor, all 19 original body anchors, map and back.
Browser JS only observes DOM and scrolls; actual pointer and keyboard activate links."""
import hashlib,json,os,re,time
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
corrected='E19-T20-1869-B69-E03'
new_record=next(e for e in json.loads((root/'data/stories/serial/chronology-1860-1869.json').read_text())['events'] if e['id']==corrected)
def corrected_card():
 selected(corrected)
 w.until(lambda _:js("return document.getElementById('dossierBody').innerText.includes('多数股东登记在英格兰')"))
 body=d.find_element(By.ID,'dossierBody').text
 for phrase in ('多数股东登记在英格兰','研究正文与表1所列比例不一致','Statement No.1原页尚未确核','各公司简单平均并非全体股东或股本加权比例'):
  assert phrase in body,body
 assert '97%' not in body and '86.3%' not in body,body
 assert js("const e=window.atlasStoryBridge.eventById(arguments[0]);return [e.description,e.short_description,e.year,e.lat,e.lng]",corrected)==[new_record[k] for k in ('description','short_description','year','lat','lng')]
try:
 # Open corrected ordinary 1869 map entry directly, not research preview or JS navigation.
 d.get(base+'?year=1869')
 w.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])",corrected))
 assert 'review' not in d.current_url
 hit('#eventList [data-eid="'+corrected+'"]').click()
 corrected_card();shot('1869-corrected-card')
 # The ordinary card's existing locate action must retain the exact London point.
 hit('#dossierBody [data-locate-event="'+corrected+'"]').click()
 w.until(lambda _:js("const v=window.atlasReadViewport(),e=window.atlasStoryBridge.eventById(arguments[0]),tol=2*360/(256*2**v.zoom);return Math.abs(v.center.lat-e.lat)<=tol&&Math.abs(((v.center.lng-e.lng)%360+540)%360-180)<=tol",corrected))
 entry=hit('#dossierBody [data-story-open="'+topic+'"]');assert entry.get_attribute('data-story-source')==corrected
 entry.send_keys(Keys.ENTER);article()
 prose=d.find_element(By.ID,'story-section-T20-4').text
 # Verify the existing actual article wording, not the shorter card's wording.
 for phrase in ('作者稿第5页称平均97%','第34页表1','按公司简单平均约86.3%','股本加权份额'):
  assert phrase in prose,prose
 print('PASS new ordinary card and existing article source disagreement',flush=True)
 # Travel from the same article to a different year, open that event and restore its exact body anchor.
 other='E19-T20-1853-B69-E02'
 hit('.story-body [data-story-event="'+other+'"]').send_keys(Keys.ENTER)
 w.until(lambda _:js("return window.atlasStoryBridge.currentYear()===1853&&window.atlasStoryBridge.activeFocusId()===arguments[0]",other))
 hit('.story-body [data-story-open-event="'+other+'"]').send_keys(Keys.ENTER);selected(other)
 hit('[data-story-back]').send_keys(Keys.ENTER);article()
 w.until(lambda _:js("return document.activeElement?.dataset.storyEvent===arguments[0]",other))
 # Re-open corrected card from its own inline link; exact anchor restoration.
 hit('.story-body [data-story-event="'+corrected+'"]').send_keys(Keys.ENTER)
 w.until(lambda _:js("return window.atlasStoryBridge.currentYear()===1869&&window.atlasStoryBridge.activeFocusId()===arguments[0]",corrected))
 hit('.story-body [data-story-open-event="'+corrected+'"]').send_keys(Keys.ENTER);corrected_card()
 hit('[data-story-back]').send_keys(Keys.ENTER);article()
 w.until(lambda _:js("return document.activeElement?.dataset.storyEvent===arguments[0]",corrected))
 shot('1869-corrected-anchor-return')
 hit('.major-story-article [data-story-return]').send_keys(Keys.ENTER);corrected_card()
 w.until(lambda _:js("return window.atlasStoryBridge.currentYear()===1869&&document.activeElement?.dataset.storyOpen===arguments[0]",topic))
 shot('1869-corrected-origin-return')
 print('PASS ordinary 1869 corrected card, both loaded description fields, London locate, same article cross-year, child archive and exact anchor return, original 1869 card and entry focus',flush=True)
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
 # Original #815 source objects and their order are frozen, not merely counted.
 def blob_sha(raw):
  return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 raw=(root/'.github/qa/editor145-bombay-cotton-evidence.json').read_bytes()
 assert blob_sha(raw)=='3b8679d026ec8674b61750a000664cabc3193512'
 cotton=json.loads(raw)
 original=a['sources'][:31]
 assert len(original)==31
 assert blob_sha((json.dumps(original,ensure_ascii=False,indent=2)+'\n').encode())=='f4b87488d8b475911358856085d941554f0d22d0'
 extra=cotton['article_sources']
 assert [s['id'] for s in extra]==['LR28-COTTON-1865-01-07','LR28-COTTON-1866-01-27','LR28-COTTON-DECCAN','LR28-COTTON-MILLS']
 jute_raw=(root/'.github/qa/editor145-bengal-jute-evidence.json').read_bytes()
 assert blob_sha(jute_raw)=='50cb1394222fede2256b06206c3abedf523b1192'
 jute=json.loads(jute_raw)['article_sources']
 assert [s['id'] for s in jute]==["LR145-JUTE-WC0857","LR145-JUTE-WC0862","LR145-JUTE-WC0853","LR145-JUTE-WC0909","LR145-JUTE-WC0777","LR145-JUTE-TOMLINSON","LR145-JUTE-ALI"]
 assert a['sources']==original+extra+jute
 assert len(links)==31+len(extra)+len(jute)
 assert [x.get_attribute('href') for x in links[:31]]==[s['url'] for s in original]
 assert [x.get_attribute('href') for x in links[31:33]]==[s['url'] for s in extra[:2]]
 assert [x.get_attribute('href') for x in links[33:35]]==[s['url'] for s in extra[2:]]
 assert [x.get_attribute('href') for x in links[35:]]==[s['url'] for s in jute]
 assert [x.get_attribute('href') for x in links]==[s['url'] for s in a['sources']]
 assert all(x.get_attribute('target')=='_blank' for x in links)
 print('PASS 19 body anchors, 19 original sections, exact ordered 31 old sources + 2 Economist + 2 background sources + 7 exact jute sources, all external links, ordinary approved entry',flush=True)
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
