"""Candidate only: actual ordinary desktop entries, exact original rendered anchors,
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
def shot(n):driver.save_screenshot(str(out/('phosphate-'+topic_num+'-'+n+'.png')))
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
 sel='.story-body [data-story-event="'+text_event+'"]'
 point=hit(sel);point.send_keys(Keys.ENTER)
 wait.until(lambda _:js("const e=window.atlasStoryBridge.eventById(arguments[0]);return window.atlasStoryBridge.currentYear()===e.year&&e.lat==null&&e.lng==null",text_event))
 wait.until(lambda _:driver.find_element(By.CSS_SELECTOR,'.story-event-preview').is_displayed())
 shot('unlocated-preview')
 hit('.story-event-preview [data-story-open-event="'+text_event+'"]').click();selected(text_event)
 hit('[data-story-back]').click();article_ready()
 hit('.major-story-article [data-story-return]').click();selected(origin)
 wait.until(lambda _:js("return window.atlasStoryBridge.currentYear()===arguments[0]",year))
 print('PASS text-only event archive and origin return',text_event,origin,year,flush=True)
 shot('origin-return')
except Exception:
 shot('failure');raise
finally:driver.quit()
