"""Paired desktop entries: exact original rendered anchors,
source links, guide cross-year map focus and archive return. JS observes only."""
import os,sys,json,time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException,StaleElementReferenceException
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
import re
topic_num=sys.argv[1]
mode=os.environ.get('ATLAS_PHOSPHATE_MODE','candidate')
assert mode in ('baseline','candidate')
files={'083':'e20-t083-banaba-phosphate-1900-1997','084':'e20-t084-nauru-phosphate-1906-1994'}
data=json.loads(Path('data/stories/serial/'+files[topic_num]+'.json').read_text())
topic=data['id'];g='.story-geography-guide'
origin,year,geo,text_event=(
 ('E20-T083-ARRIVE45',1945,['E20-T083-DISC00','E20-T083-ARRIVE45','E20-T083-TAR77'],'E20-T083-SET81') if topic_num=='083' else
 ('E20-T084-IND68',1968,['E20-T084-IND68','E20-T084-AGREE67','E20-T084-ICJ92'],'E20-T084-SET93'))
expected_links=re.findall(r'\[\[([A-Za-z0-9-]+)\|[^\]]+\]\]',''.join(p for s in data['sections'] for p in s['paragraphs']))
out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):opts.add_argument(arg)
driver=webdriver.Chrome(options=opts);wait=WebDriverWait(driver,120);js=driver.execute_script
base=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')
def shot(n):driver.save_screenshot(str(out/('phosphate-'+topic_num+'-'+mode+'-'+n+'.png')))
def hit(selector):
 def ready(_):
  try:
   el=driver.find_element(By.CSS_SELECTOR,selector)
   js("arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})",el)
   return el if el.is_enabled() and js("const b=arguments[0],r=b.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!h&&(h===b||b.contains(h))",el) else False
  except (NoSuchElementException,StaleElementReferenceException):return False
 return wait.until(ready)
def article_ready():
 wait.until(lambda _:js("return document.querySelector('.major-story-article')?.dataset.storyId===arguments[0]&&document.querySelectorAll('.story-geography-place').length===3",topic))
def selected(eid):
 wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",eid))
try:
 driver.get(base+'?year='+str(year))
 wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])",origin))
 print('ENV',driver.capabilities.get('browserVersion'),js('return [innerWidth,innerHeight]'),driver.current_url,flush=True)
 assert 'review' not in driver.current_url
 hit('#eventList [data-eid="'+origin+'"]').click();selected(origin)
 entry=hit('#dossierBody [data-story-open="'+topic+'"]')
 assert entry.get_attribute('data-story-source')==origin;entry.click();article_ready()
 if mode=='candidate':
  fixture=json.loads(Path('.github/qa/editor138-phosphate-reader-round2-evidence.json').read_text(encoding='utf8'))
  t=next(t for t in fixture['articles'] if t['id']==topic)
  for v in t['edits']:
   if v['field']=='lead':
    assert data['lead']==v['after']
    el=driver.find_element(By.CSS_SELECTOR,'.major-story-article')
   else:
    s=next(s for s in data['sections'] if s['id']==v['section_id'])
    assert s['paragraphs'][v['index']]==v['after']
    el=driver.find_element(By.ID,'story-section-'+v['section_id'])
   expected=re.sub(r'\[\[[^|]+\|([^\]]+)\]\]',r'\1',v['after'])
   assert expected in el.get_attribute('textContent'),(topic,v['field'],v.get('section_id'))
  print('PASS exact revised prose via original event entrance',topic,origin,flush=True)
 assert not driver.find_elements(By.CSS_SELECTOR,'.major-story-article [data-public-preview="true"]')
 assert js("return [...document.querySelectorAll('.story-section')].map(e=>e.id)")==['story-section-'+s['id'] for s in data['sections']]
 assert js("return [...document.querySelectorAll('.story-body [data-story-event]')].map(e=>e.dataset.storyEvent)")==expected_links
 assert js("return [...document.querySelectorAll('.story-geography-place')].map(e=>e.dataset.storyIndexEvent)")==geo
 assert len(driver.find_elements(By.CSS_SELECTOR,g+' .story-geography-text'))==len(data['geography_guide']['places'])-3
 assert not driver.find_elements(By.CSS_SELECTOR,g+' .story-geography-text button')
 assert driver.find_element(By.CSS_SELECTOR,g).is_displayed()
 shot('overview')
 # Complete source list, including original and new archives.
 hit('.major-story-article details.story-sources summary').click()
 source_links=driver.find_elements(By.CSS_SELECTOR,'.major-story-article .source-list a.source-link')
 assert len(source_links)==len(data['sources'])
 assert [e.get_attribute('href') for e in source_links]==[s['url'] for s in data['sources']]
 assert all(e.get_attribute('target')=='_blank' for e in source_links)
 print('PASS original rendered anchors',len(expected_links),'stable sections',len(data['sections']),'source links',len(source_links),flush=True)
 for i,eid in enumerate(geo):
  sel=g+' [data-story-index-event="'+eid+'"]'
  point=hit(sel);zoom=js('return window.atlasReadViewport().zoom')
  if i==1:point.send_keys(Keys.ENTER)
  else:point.click()
  wait.until(lambda _:js("const e=window.atlasStoryBridge.eventById(arguments[0]);return window.atlasStoryBridge.activeFocusId()===arguments[0]&&window.atlasStoryBridge.currentYear()===e.year",eid))
  wait.until(lambda _:js("const e=window.atlasStoryBridge.eventById(arguments[0]),v=window.atlasReadViewport(),tol=2*360/(256*2**v.zoom);return Math.abs(v.center.lat-e.lat)<=tol&&Math.abs(((v.center.lng-e.lng)%360+540)%360-180)<=tol",eid))
  assert js('return window.atlasReadViewport().zoom')==zoom
  print('PASS guide coordinate',eid,js('return {year:window.atlasStoryBridge.currentYear(),view:window.atlasReadViewport()}'),flush=True)
  shot('focus-'+str(i))
  hit(g+' [data-story-open-event="'+eid+'"]').click();selected(eid)
  hit('[data-story-back]').click();article_ready()
  wait.until(lambda _:js("return document.activeElement?.dataset.storyIndexEvent===arguments[0]&&!!document.activeElement.closest('.story-geography-guide')",eid))
  print('PASS archive back to guide anchor',eid,flush=True)
 # A non-geocoded event remains a valid body entry, with a textual preview and archive.
 # Observe native scroll/preview mutations to distinguish an absent card from a card
 # dismissed by a late scroll notification. No injected click/focus or data.
 js("""window.phosphateTrace=[];
 const root=document.getElementById('dossierBody');
 root.addEventListener('scroll',()=>window.phosphateTrace.push({type:'scroll',top:root.scrollTop,year:atlasStoryBridge.currentYear(),card:!!document.querySelector('.story-event-preview')}));
 new MutationObserver(records=>{for(const m of records)for(const [kind,nodes] of [['add',m.addedNodes],['remove',m.removedNodes]])for(const n of nodes)if(n.nodeType===1&&n.matches('.story-event-preview'))window.phosphateTrace.push({type:kind,top:root.scrollTop,year:atlasStoryBridge.currentYear()});}).observe(document.body,{childList:true});""")
 def stable_anchor(selector):
  point=hit(selector)
  # Settle the real scroll induced by the previous archive return and scrollIntoView.
  last=None;count=0
  def settled(_):
   nonlocal last,count
   state=js("const r=arguments[0].getBoundingClientRect(),d=document.getElementById('dossierBody');return [d.scrollTop,r.x,r.y,r.width,r.height]",point)
   count=count+1 if state==last else 0;last=state
   return count>=3
  wait.until(settled)
  return point
 def focus_state():
  return js("const e=document.activeElement;return {tag:e?.tagName,id:e?.id,event:e?.dataset.storyEvent,open:e?.dataset.storyOpenEvent,back:e?.hasAttribute('data-story-back'),header:!!e?.closest('.major-story-header')}")
 sel='.story-body [data-story-event="'+text_event+'"]'
 # Keyboard and mouse independently open the actual preview and archive, then return.
 for interaction in ('keyboard','mouse'):
  point=stable_anchor(sel)
  if interaction=='keyboard':point.send_keys(Keys.ENTER)
  else:point.click()
  wait.until(lambda _:js("const e=window.atlasStoryBridge.eventById(arguments[0]);return window.atlasStoryBridge.currentYear()===e.year&&e.lat==null&&e.lng==null&&window.atlasStoryBridge.activeHasEvent(arguments[0])",text_event))
  popup=hit('.story-event-preview [data-story-open-event="'+text_event+'"]')
  card=driver.find_element(By.CSS_SELECTOR,'.story-event-preview')
  assert card.is_displayed() and card.get_attribute('role')=='dialog'
  assert card.find_element(By.CSS_SELECTOR,'h3').text.strip()
  assert card.find_element(By.CSS_SELECTOR,'p').text.strip()
  assert js("return document.querySelector('.major-story-article')?.dataset.storyId===arguments[0]",topic)
  print('PREVIEW',mode,interaction,text_event,focus_state(),js('return window.phosphateTrace'),flush=True)
  shot('unlocated-preview-'+interaction)
  if interaction=='keyboard':
   if mode=='candidate':
    assert js("return document.activeElement===arguments[0]",popup),'keyboard focus must enter preview'
    ActionChains(driver).send_keys(Keys.ENTER).perform()
   else:popup.send_keys(Keys.ENTER)
  else:popup.click()
  selected(text_event)
  assert not driver.find_elements(By.CSS_SELECTOR,'.story-event-preview')
  assert not driver.find_elements(By.CSS_SELECTOR,'.major-story-article')
  dossier=driver.find_element(By.ID,'dossierBody')
  assert dossier.find_element(By.CSS_SELECTOR,'h2').text.strip()
  assert dossier.find_elements(By.CSS_SELECTOR,'.source-details')
  back=hit('[data-story-back]')
  if interaction=='keyboard':
   assert js("return document.activeElement===arguments[0]",back),'archive return focus'
   ActionChains(driver).send_keys(Keys.ENTER).perform()
  else:back.click()
  article_ready()
  if mode=='candidate':
   wait.until(lambda _:js("return document.activeElement?.dataset.storyEvent===arguments[0]&&!!document.activeElement.closest('.story-body')",text_event))
  else:
   print('BASELINE RETURN FOCUS',interaction,focus_state(),flush=True)
  assert driver.find_element(By.CSS_SELECTOR,sel).is_displayed()
  print('PASS',mode,interaction,'text preview, source archive and article return',text_event,focus_state(),flush=True)
  shot('unlocated-return-'+interaction)
 hit('.major-story-article [data-story-return]').click();selected(origin)
 wait.until(lambda _:js("return window.atlasStoryBridge.currentYear()===arguments[0]",year))
 print('PASS text-only event archive and origin return',text_event,origin,year,flush=True)
 shot('origin-return')
except Exception:
 try:print('FAIL TRACE',mode,topic_num,js('return window.phosphateTrace||[]'),flush=True)
 except Exception:pass
 shot('failure');raise
finally:driver.quit()
